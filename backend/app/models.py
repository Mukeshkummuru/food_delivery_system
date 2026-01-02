from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from datetime import datetime
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    email = Column(String(100), unique=True)
    password = Column(String(255))
    role = Column(String(20))   # user / restaurant / delivery / admin
    phone = Column(String(20))
    address = Column(String(255))


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(String(255))
    address = Column(String(255))
    phone = Column(String(20))

    latitude = Column(Float, nullable=True)     # ✅ ENABLE
    longitude = Column(Float, nullable=True)    # ✅ ENABLE

    is_open = Column(Boolean, default=True)
    rating = Column(Float, default=0.0)
    owner_id = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    price = Column(Float)
    category = Column(String(20))
    is_available = Column(Boolean, default=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"))


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"))

    status = Column(
        String(20),
        default="CREATED"
        # CREATED → CONFIRMED → PREPARING → PICKED_UP → ON_THE_WAY → DELIVERED
    )
    total_amount = Column(Float, default=0.0)
    estimated_minutes = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class Delivery(Base):
    __tablename__ = "deliveries"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    partner_id = Column(Integer, ForeignKey("users.id"))

    distance_km = Column(Float)   # ✅ REQUIRED for ETA
    status = Column(
        String(20),
        default="ASSIGNED"
        # ASSIGNED → PICKED_UP → ON_THE_WAY → DELIVERED
    )

    picked_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    menu_id = Column(Integer, ForeignKey("menu_items.id"))
    quantity = Column(Integer)
    price = Column(Float)


class Cart(Base):
    __tablename__ = "carts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    restaurant_id = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True)
    cart_id = Column(Integer, ForeignKey("carts.id"))
    menu_id = Column(Integer, ForeignKey("menu_items.id"))
    quantity = Column(Integer)
class Rating(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer)
    restaurant_id = Column(Integer)
    rating = Column(Integer)
    comment = Column(String(255))
