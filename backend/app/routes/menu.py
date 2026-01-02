from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import MenuItem, Restaurant
from app.schemas import MenuCreate
from app.dependencies import get_current_user

router = APIRouter(prefix="/menu", tags=["Menu"])


# 🔹 Add menu item (ONLY restaurant owner)
@router.post("/")
def add_menu_item(
    data: MenuCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "restaurant":
        raise HTTPException(status_code=403, detail="Only restaurant owners can add menu")

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == data.restaurant_id,
        Restaurant.owner_id == current_user["user_id"]
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=403,
            detail="You do not own this restaurant"
        )

    item = MenuItem(
        name=data.name,
        price=data.price,
        category=data.category,
        restaurant_id=data.restaurant_id
    )

    db.add(item)
    db.commit()
    db.refresh(item)
    return item


# 🔹 Get menu by restaurant (PUBLIC)
@router.get("/restaurant/{restaurant_id}")
def get_menu_by_restaurant(
    restaurant_id: int,
    db: Session = Depends(get_db)
):
    return db.query(MenuItem).filter(
        MenuItem.restaurant_id == restaurant_id,
        MenuItem.is_available == True
    ).all()


# 🔹 Get menu item by ID
@router.get("/{menu_id}")
def get_menu_item(menu_id: int, db: Session = Depends(get_db)):
    item = db.query(MenuItem).filter(MenuItem.id == menu_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return item


# 🔹 Update menu item (ONLY OWNER)
@router.put("/{menu_id}")
def update_menu_item(
    menu_id: int,
    data: MenuCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "restaurant":
        raise HTTPException(status_code=403, detail="Only restaurant owners allowed")

    item = db.query(MenuItem).filter(MenuItem.id == menu_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == item.restaurant_id,
        Restaurant.owner_id == current_user["user_id"]
    ).first()

    if not restaurant:
        raise HTTPException(status_code=403, detail="Not authorized")

    item.name = data.name
    item.price = data.price
    item.category = data.category

    db.commit()
    return {"message": "Menu item updated successfully"}


# 🔹 Delete menu item (ONLY OWNER)
@router.delete("/{menu_id}")
def delete_menu_item(
    menu_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "restaurant":
        raise HTTPException(status_code=403, detail="Only restaurant owners allowed")

    item = db.query(MenuItem).filter(MenuItem.id == menu_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == item.restaurant_id,
        Restaurant.owner_id == current_user["user_id"]
    ).first()

    if not restaurant:
        raise HTTPException(status_code=403, detail="Not authorized")

    db.delete(item)
    db.commit()
    return {"message": "Menu item deleted successfully"}
