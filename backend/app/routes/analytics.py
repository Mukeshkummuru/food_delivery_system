from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models import Delivery, Order, Restaurant, Rating

router = APIRouter(prefix="/analytics", tags=["Analytics"])


# =========================
# AVG DELIVERY TIME
# =========================
from sqlalchemy import text

@router.get("/analytics/avg-delivery-time")
def avg_delivery_time(db: Session = Depends(get_db)):
    result = db.execute(
        text("""
            SELECT AVG(TIMESTAMPDIFF(MINUTE, picked_at, delivered_at)) AS avg_minutes
            FROM deliveries
            WHERE picked_at IS NOT NULL
              AND delivered_at IS NOT NULL
        """)
    ).fetchone()

    avg_minutes = result[0] if result and result[0] else 0

    return {
        "avg_delivery_time_minutes": round(avg_minutes, 2)
    }

# =========================
# PEAK ORDER HOURS
# =========================
@router.get("/peak-hours")
def peak_order_hours(db: Session = Depends(get_db)):
    results = (
        db.query(
            func.hour(Order.created_at).label("hour"),
            func.count(Order.id).label("total_orders")
        )
        .group_by(func.hour(Order.created_at))
        .order_by(func.hour(Order.created_at))   # 👈 correct for charts
        .all()
    )

    return [
        {"hour": hour, "total_orders": total}
        for hour, total in results
    ]


# =========================
# TOP RESTAURANTS
# =========================
@router.get("/top-restaurants")
def top_restaurants(db: Session = Depends(get_db)):
    results = (
        db.query(
            Restaurant.name,
            func.coalesce(func.avg(Rating.rating), 0).label("avg_rating"),
            func.count(Order.id).label("total_orders")
        )
        .outerjoin(Rating, Rating.restaurant_id == Restaurant.id)
        .outerjoin(Order, Order.restaurant_id == Restaurant.id)
        .group_by(Restaurant.id)
        .order_by(func.avg(Rating.rating).desc())
        .all()
    )

    return [
        {
            "restaurant": name,
            "avg_rating": round(avg_rating, 2),
            "total_orders": total_orders
        }
        for name, avg_rating, total_orders in results
    ]
