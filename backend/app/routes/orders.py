from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Order, OrderItem, MenuItem, Restaurant
from app.schemas import OrderCreate
from app.dependencies import get_current_user

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/")
def place_order(
    data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # 🔐 Only users can order
    if current_user["role"] != "user":
        raise HTTPException(status_code=403, detail="Only users can place orders")

    # ❌ Empty cart check
    if not data.items:
        raise HTTPException(status_code=400, detail="Order must contain items")

    # 🏪 Validate restaurant
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == data.restaurant_id,
        Restaurant.is_open == True
    ).first()

    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not available")

    total_amount = 0

    try:
        # 🧾 Create order
        order = Order(
            user_id=current_user["user_id"],
            restaurant_id=data.restaurant_id,
            status="CREATED"
        )
        db.add(order)
        db.commit()
        db.refresh(order)

        # 🍽 Add items
        for item in data.items:
            menu = db.query(MenuItem).filter(
                MenuItem.id == item.menu_id,
                MenuItem.restaurant_id == data.restaurant_id,
                MenuItem.is_available == True
            ).first()

            if not menu:
                raise HTTPException(
                    status_code=400,
                    detail=f"Menu item {item.menu_id} not available"
                )

            item_total = menu.price * item.quantity
            total_amount += item_total

            order_item = OrderItem(
                order_id=order.id,
                menu_id=menu.id,
                quantity=item.quantity,
                price=menu.price
            )
            db.add(order_item)

        order.total_amount = total_amount
        db.commit()

        return {
            "message": "Order placed successfully",
            "order_id": order.id,
            "total_amount": total_amount
        }

    except:
        db.rollback()
        raise
from app.models import Delivery, User

@router.get("/{order_id}/status")
def order_status(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    delivery = db.query(Delivery).filter(
        Delivery.order_id == order_id
    ).first()

    response = {
        "order_id": order.id,
        "status": order.status,
        "estimated_minutes": order.estimated_minutes
    }

    if delivery:
        partner = db.query(User).filter(
            User.id == delivery.partner_id
        ).first()

        response.update({
            "delivery_partner": partner.name if partner else None,
            "distance_km": delivery.distance_km
        })

    return response
