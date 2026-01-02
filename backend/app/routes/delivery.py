from datetime import datetime
import random

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Delivery, Order, User
from app.dependencies import get_current_user

router = APIRouter(prefix="/delivery", tags=["Delivery"])


# 🔹 Assign delivery (ADMIN)
@router.post("/assign/{order_id}")
def assign_delivery(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Only admin can assign delivery")

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # pick any delivery partner
    partner = db.query(User).filter(User.role == "delivery").first()
    if not partner:
        raise HTTPException(status_code=404, detail="No delivery partners available")

    # simple distance & ETA logic
    distance_km = round(random.uniform(2, 8), 1)
    estimated_minutes = int(distance_km * 4)

    delivery = Delivery(
        order_id=order.id,
        partner_id=partner.id,
        distance_km=distance_km,
        status="ON_THE_WAY",
        picked_at=datetime.utcnow()
    )

    order.status = "ON_THE_WAY"
    order.estimated_minutes = estimated_minutes

    db.add(delivery)
    db.commit()

    return {
        "message": "Order picked up 🚴‍♂️",
        "delivery_partner": partner.name,
        "distance_km": distance_km,
        "estimated_time_minutes": estimated_minutes
    }


# 🔹 Mark delivered (DELIVERY PARTNER)
@router.post("/deliver/{order_id}")
def mark_delivered(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "delivery":
        raise HTTPException(status_code=403, detail="Only delivery partners allowed")

    delivery = db.query(Delivery).filter(
        Delivery.order_id == order_id,
        Delivery.partner_id == current_user["user_id"]
    ).first()

    if not delivery:
        raise HTTPException(status_code=404, detail="Delivery not found")

    delivery.delivered_at = datetime.utcnow()
    delivery.status = "DELIVERED"

    order = db.query(Order).filter(Order.id == order_id).first()
    order.status = "DELIVERED"

    db.commit()

    return {
        "message": "Order delivered successfully 🎉",
        "delivered_at": delivery.delivered_at
    }
