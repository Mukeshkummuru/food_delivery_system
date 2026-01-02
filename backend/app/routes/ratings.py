from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Rating, Order
from app.schemas import RatingCreate
from app.dependencies import get_current_user

router = APIRouter(tags=["Ratings"])


@router.post("/rating")
def add_rating(
    data: RatingCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    # 🔐 Only users can rate
    if current_user["role"] != "user":
        raise HTTPException(status_code=403, detail="Only users can rate")

    # 📦 Validate order
    order = db.query(Order).filter(Order.id == data.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # 👤 Ensure order belongs to user
    if order.user_id != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="Not your order")

    # 🚚 Ensure order delivered
    if order.status != "DELIVERED":
        raise HTTPException(status_code=400, detail="Order not delivered yet")

    # 🚫 Prevent duplicate rating
    existing = db.query(Rating).filter(Rating.order_id == data.order_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Order already rated")

    rating = Rating(
        order_id=data.order_id,
        restaurant_id=data.restaurant_id,
        rating=data.rating,
        comment=data.comment
    )

    db.add(rating)
    db.commit()

    return {"message": "Rating added successfully"}
