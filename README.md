# Food Delivery Backend

A comprehensive FastAPI-based backend system for a food delivery platform, featuring user authentication, restaurant management, order processing, delivery tracking, and analytics.

## Features

### Authentication & Authorization
- User registration and login with JWT tokens
- Role-based access control (user, restaurant, delivery, admin)
- Refresh token mechanism
- Rate limiting on auth endpoints

### User Management
- User profiles with roles
- Restaurant owner management
- Delivery partner management

### Restaurant Management
- Restaurant CRUD operations
- Menu item management (add, update, delete)
- Restaurant availability status
- Location support (latitude/longitude)

### Order System
- Cart functionality (add items, view cart, checkout)
- Order placement with validation
- Order status tracking (CREATED → CONFIRMED → PREPARING → PICKED_UP → ON_THE_WAY → DELIVERED)
- Order history and details

### Delivery System
- Delivery assignment by admins
- Delivery partner tracking
- ETA calculation based on distance
- Delivery status updates

### Rating System
- Post-delivery order ratings
- Restaurant rating aggregation
- Comment support

### Analytics Engine
- Average delivery time calculation
- Peak order hours analysis
- Top-rated restaurants ranking
- Data visualization with matplotlib
- Automated analytics runner

## Tech Stack

- **Framework**: FastAPI
- **Database**: MySQL with SQLAlchemy ORM
- **Authentication**: JWT (JSON Web Tokens)
- **Password Hashing**: bcrypt
- **Rate Limiting**: slowapi
- **Data Analysis**: pandas, matplotlib, seaborn
- **Containerization**: Docker
- **ASGI Server**: Uvicorn

## Installation

### Prerequisites
- Python 3.11+
- MySQL server
- Docker (optional)

### Local Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd food_delivery_project/backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows
   # or
   source venv/bin/activate     # On macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up MySQL database**
   - Create a MySQL database named `fooddb`
   - Update database credentials in `app/database.py` if needed
   - Default connection: `mysql+pymysql://fooduser:foodpass123@localhost:3306/fooddb`

5. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`

### Docker Setup

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

## API Endpoints

### Authentication
- `POST /register` - User registration
- `POST /login` - User login
- `POST /refresh` - Refresh access token

### Users
- `GET /users/me` - Get current user profile
- `GET /users/` - Get all users (admin)
- `GET /users/{user_id}` - Get user by ID
- `DELETE /users/{user_id}` - Delete user

### Restaurants
- `POST /restaurants/` - Create restaurant (restaurant owner)
- `GET /restaurants/` - Get all restaurants
- `GET /restaurants/{restaurant_id}` - Get restaurant by ID
- `PUT /restaurants/{restaurant_id}` - Update restaurant
- `DELETE /restaurants/{restaurant_id}` - Delete restaurant

### Menu
- `POST /menu/` - Add menu item (restaurant owner)
- `GET /menu/restaurant/{restaurant_id}` - Get menu by restaurant
- `GET /menu/{menu_id}` - Get menu item by ID
- `PUT /menu/{menu_id}` - Update menu item (owner)
- `DELETE /menu/{menu_id}` - Delete menu item (owner)

### Cart
- `POST /cart/add` - Add item to cart
- `GET /cart/` - View cart
- `POST /cart/checkout` - Checkout cart (place order)

### Orders
- `POST /orders/` - Place order
- `GET /orders/{order_id}/status` - Get order status

### Delivery
- `POST /delivery/assign/{order_id}` - Assign delivery (admin)
- `POST /delivery/deliver/{order_id}` - Mark order delivered (delivery partner)

### Ratings
- `POST /rating` - Add rating to order

### Analytics
- `GET /analytics/avg-delivery-time` - Average delivery time
- `GET /analytics/peak-hours` - Peak order hours
- `GET /analytics/top-restaurants` - Top-rated restaurants

## Database Schema

### Users
- id (Primary Key)
- name
- email (Unique)
- password (Hashed)
- role (user/restaurant/delivery/admin)
- phone
- address

### Restaurants
- id (Primary Key)
- name
- description
- address
- phone
- latitude
- longitude
- is_open (Boolean)
- rating (Float)
- owner_id (Foreign Key to Users)
- created_at (DateTime)

### Menu Items
- id (Primary Key)
- name
- price (Float)
- category
- is_available (Boolean)
- restaurant_id (Foreign Key to Restaurants)

### Orders
- id (Primary Key)
- user_id (Foreign Key to Users)
- restaurant_id (Foreign Key to Restaurants)
- status (String)
- total_amount (Float)
- estimated_minutes (Integer)
- created_at (DateTime)

### Order Items
- id (Primary Key)
- order_id (Foreign Key to Orders)
- menu_id (Foreign Key to Menu Items)
- quantity (Integer)
- price (Float)

### Deliveries
- id (Primary Key)
- order_id (Foreign Key to Orders)
- partner_id (Foreign Key to Users)
- distance_km (Float)
- status (String)
- picked_at (DateTime)
- delivered_at (DateTime)

### Ratings
- id (Primary Key)
- order_id (Integer)
- restaurant_id (Integer)
- rating (Integer)
- comment (String)

### Carts
- id (Primary Key)
- user_id (Integer)
- restaurant_id (Integer)
- created_at (DateTime)

### Cart Items
- id (Primary Key)
- cart_id (Foreign Key to Carts)
- menu_id (Foreign Key to Menu Items)
- quantity (Integer)

## Analytics Engine

The analytics engine provides insights into platform performance:

### Automated Analytics
Run the analytics runner to generate reports and charts:
```bash
python -m app.analytics_engine.analytics_runner
```

### Generated Outputs
- `analytics_output/peak_hours.png` - Bar chart of orders by hour
- `analytics_output/top_restaurants.png` - Bar chart of top-rated restaurants
- `analytics_output/avg_delivery_trend.png` - Line chart of delivery time trends

### Database Tables
Analytics data is stored in:
- `analytics_summary` - Summary metrics
- `peak_hours` - Hourly order data
- `top_restaurants` - Restaurant ratings data

## Security Features

- JWT-based authentication with access and refresh tokens
- Password hashing with bcrypt
- Role-based authorization
- Rate limiting on sensitive endpoints
- Input validation with Pydantic
- SQL injection prevention with SQLAlchemy

## Development

### Project Structure
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database configuration
│   ├── auth.py              # Authentication utilities
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── dependencies.py      # FastAPI dependencies
│   ├── limiter.py           # Rate limiting configuration
│   ├── routes/              # API route handlers
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── restaurants.py
│   │   ├── menu.py
│   │   ├── orders.py
│   │   ├── delivery.py
│   │   ├── ratings.py
│   │   ├── cart.py
│   │   └── analytics.py
│   ├── analytics_engine/    # Data analysis components
│   │   ├── analytics_runner.py
│   │   ├── charts.py
│   │   └── db_store.py
│   └── utils/               # Utility functions
│       ├── security.py
│       └── time_utils.py
├── requirements.txt         # Python dependencies
├── Dockerfile               # Docker configuration
└── docker-compose.yml       # Docker Compose setup
```

### Running Tests
```bash
# Add test commands here when implemented
```

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## License

This project is licensed under the MIT License.</content>
<parameter name="filePath">d:\food_delivery_project\backend\README.md