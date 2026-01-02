from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Restaurant
from app.schemas import RestaurantCreate
from app.dependencies import get_current_user


router = APIRouter(prefix="/restaurants", tags=["Restaurants"])


# 🔹 Create restaurant
@router.post("/")
def create_restaurant(
    data: RestaurantCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "restaurant":
        raise HTTPException(status_code=403, detail="Only restaurant owners allowed")

    restaurant = Restaurant(
        name=data.name,
        description=data.description,
        address=data.address,
        phone=data.phone,
        owner_id=current_user["user_id"]
    )

    db.add(restaurant)
    db.commit()
    db.refresh(restaurant)
    return restaurant



# 🔹 Get all restaurants
@router.get("/")
def get_all_restaurants(db: Session = Depends(get_db)):
    return db.query(Restaurant).all()


# 🔹 Get restaurant by ID
@router.get("/{restaurant_id}")
def get_restaurant(restaurant_id: int, db: Session = Depends(get_db)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant


# 🔹 Update restaurant
@router.put("/{restaurant_id}")
def update_restaurant(
    restaurant_id: int,
    data: RestaurantCreate,
    db: Session = Depends(get_db)
):
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    restaurant.name = data.name
    db.commit()
    return {"message": "Restaurant updated"}


# 🔹 Delete restaurant
@router.delete("/{restaurant_id}")
def delete_restaurant(restaurant_id: int, db: Session = Depends(get_db)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    db.delete(restaurant)
    db.commit()
    return {"message": "Restaurant deleted"}
