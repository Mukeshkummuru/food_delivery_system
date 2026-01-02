from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: str          # user / restaurant / delivery / admin
    phone: str
    address: str
class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: str          # user / restaurant / delivery / admin
    phone: str
    address: str
class RestaurantCreate(BaseModel):
    name: str
    description: str
    address: str
    phone: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
class MenuCreate(BaseModel):
    name: str
    price: float
    category: str
    restaurant_id: int
class CartItemCreate(BaseModel):
    menu_id: int
    quantity: int
class CartItemResponse(BaseModel):
    menu_id: int
    quantity: int
    price: float
class CartResponse(BaseModel):
    cart_id: int
    restaurant_id: int
    items: List[CartItemResponse]
class OrderItemCreate(BaseModel):
    menu_id: int
    quantity: int
class OrderCreate(BaseModel):
    restaurant_id: int
    items: List[OrderItemCreate]
class OrderResponse(BaseModel):
    order_id: int
    status: str
    estimated_minutes: Optional[int]
    created_at: datetime
class DeliveryAssignResponse(BaseModel):
    order_id: int
    delivery_partner: str
    distance_km: float
    estimated_minutes: int
    status: str
class DeliveryStatusResponse(BaseModel):
    order_id: int
    status: str
    message: str
class RatingCreate(BaseModel):
    order_id: int
    restaurant_id: int
    rating: int
    comment: Optional[str] = None
