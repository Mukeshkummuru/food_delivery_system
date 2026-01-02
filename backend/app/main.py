from fastapi import FastAPI
from app.database import Base, engine
from app.routes import auth, restaurants, menu, orders, delivery, ratings, analytics
from app.routes import cart
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi.responses import JSONResponse
from app.limiter import limiter




Base.metadata.create_all(bind=engine)

app = FastAPI(title="Food Delivery System")
app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    lambda request, exc: JSONResponse(
        status_code=429,
        content={"detail": "Too many requests, try again later"}
    )
)


app.include_router(auth.router)
app.include_router(restaurants.router)
app.include_router(menu.router)
app.include_router(orders.router)
app.include_router(delivery.router)
app.include_router(ratings.router)
app.include_router(analytics.router)
app.include_router(cart.router)