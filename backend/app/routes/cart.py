from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.schemas import CartItemCreate

from app.models import (
    Cart,
    CartItem,
    MenuItem,
    Order,
    OrderItem
)

router = APIRouter(prefix="/cart", tags=["Cart"])


# ============================
# ADD ITEM TO CART
# ============================
@router.post("/add")
def add_to_cart(
    item: CartItemCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "user":
        raise HTTPException(status_code=403, detail="Only users can use cart")

    menu = db.query(MenuItem).filter(MenuItem.id == item.menu_id).first()
    if not menu:
        raise HTTPException(status_code=404, detail="Menu item not found")

    # Fetch existing cart
    cart = db.query(Cart).filter(
        Cart.user_id == current_user["user_id"]
    ).first()

    # If cart exists, ensure same restaurant
    if cart and cart.restaurant_id != menu.restaurant_id:
        raise HTTPException(
            status_code=400,
            detail="You can only add items from one restaurant per order"
        )

    # Create cart if not exists
    if not cart:
        cart = Cart(
            user_id=current_user["user_id"],
            restaurant_id=menu.restaurant_id
        )
        db.add(cart)
        db.commit()
        db.refresh(cart)

    # Check if item already in cart
    cart_item = db.query(CartItem).filter(
        CartItem.cart_id == cart.id,
        CartItem.menu_id == item.menu_id
    ).first()

    if cart_item:
        cart_item.quantity += item.quantity
    else:
        db.add(
            CartItem(
                cart_id=cart.id,
                menu_id=item.menu_id,
                quantity=item.quantity
            )
        )

    db.commit()
    return {"message": "Item added to cart successfully"}


# ============================
# VIEW CART
# ============================
@router.get("/")
def view_cart(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == current_user["user_id"]
    ).first()

    if not cart:
        return {"cart": [], "total_items": 0}

    items = (
        db.query(CartItem, MenuItem)
        .join(MenuItem, CartItem.menu_id == MenuItem.id)
        .filter(CartItem.cart_id == cart.id)
        .all()
    )

    response_items = []
    total_amount = 0

    for cart_item, menu in items:
        subtotal = menu.price * cart_item.quantity
        total_amount += subtotal

        response_items.append({
            "menu_id": menu.id,
            "name": menu.name,
            "price": menu.price,
            "quantity": cart_item.quantity,
            "subtotal": subtotal
        })

    return {
        "cart_id": cart.id,
        "restaurant_id": cart.restaurant_id,
        "items": response_items,
        "total_amount": total_amount
    }


# ============================
# CHECKOUT CART
# ============================
@router.post("/checkout")
def checkout_cart(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == current_user["user_id"]
    ).first()

    if not cart:
        raise HTTPException(status_code=400, detail="Cart is empty")

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    # Create Order
    order = Order(
        user_id=current_user["user_id"],
        restaurant_id=cart.restaurant_id,
        status="PLACED"
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    total_amount = 0

    for item in cart_items:
        menu = db.query(MenuItem).filter(MenuItem.id == item.menu_id).first()

        subtotal = menu.price * item.quantity
        total_amount += subtotal

        db.add(
            OrderItem(
                order_id=order.id,
                menu_id=menu.id,
                quantity=item.quantity,
                price=menu.price
            )
        )

    order.total_amount = total_amount

    # Clear cart
    db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
    db.query(Cart).filter(Cart.id == cart.id).delete()

    db.commit()

    return {
        "message": "Order placed successfully",
        "order_id": order.id,
        "total_amount": total_amount
    }
