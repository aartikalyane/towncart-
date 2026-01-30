# TownCart - Hyperlocal Marketplace

A web-based hyperlocal marketplace that supports small shopkeepers by allowing domain-based product discovery, owner-controlled bargaining, price locking, and follow-based notifications.

## Features

### For Customers (Users)
- **Domain-based Browsing**: Discover shops by category (Grocery, Clothing, Electronics, etc.)
- **Smart Bargaining**: Negotiate prices within shopkeeper-defined ranges
- **Price Locking**: Lock agreed prices for a limited time
- **Follow Shops**: Get notifications from favorite shops
- **Flexible Delivery**: Choose between pickup or delivery

### For Shopkeepers
- **Easy Shop Setup**: Create shop with one business domain
- **Product Management**: Add products with bargaining settings
- **Custom Bargaining Rules**: Set price ranges and max attempts
- **Order Management**: Track and manage customer orders
- **Notification System**: Send offers to followers

## Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: Vite + Vanilla JavaScript + Tailwind CSS
- **Database**: MongoDB
- **Authentication**: JWT (Flask-JWT-Extended)
- **Real-time**: Flask-SocketIO

## Project Structure

```
towncart/
├── backend/
│   ├── app/
│   │   ├── __init__.py          # Flask app factory
│   │   ├── config.py            # Configuration
│   │   ├── models/              # Database models
│   │   ├── routes/              # API endpoints
│   │   ├── services/            # Business logic
│   │   └── utils/               # Helper functions
│   ├── uploads/                 # Product images
│   ├── run.py                   # Entry point
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── css/style.css        # Tailwind styles
│   │   └── js/                  # JavaScript modules
│   ├── pages/                   # HTML pages
│   ├── public/                  # Static assets
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
└── README.md
```

## Installation

### Prerequisites
- Python 3.9+
- Node.js 18+
- MongoDB

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
```

3. Activate the virtual environment:
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Configure environment variables (create `.env` file):
```env
MONGO_URI=mongodb://localhost:27017/towncart
JWT_SECRET_KEY=your-secret-key-here
FLASK_ENV=development
FLASK_DEBUG=True
```

6. Start the backend server:
```bash
python run.py
```

The API will be available at `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/auth/register | Register user/shopkeeper |
| POST | /api/auth/login | Login |
| GET | /api/auth/me | Get current user |

### Shops
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/shops/domains | Get all domains |
| GET | /api/shops/domain/:domain | Get shops by domain |
| POST | /api/shops | Create shop |
| GET | /api/shops/:id | Get shop details |
| POST | /api/shops/:id/follow | Follow shop |
| DELETE | /api/shops/:id/follow | Unfollow shop |

### Products
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/products/shop/:shopId | Get shop products |
| GET | /api/products/:id | Get product details |
| POST | /api/products | Create product |
| PUT | /api/products/:id | Update product |
| DELETE | /api/products/:id | Delete product |

### Bargaining
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/bargain/status/:productId | Get bargain status |
| POST | /api/bargain/attempt | Submit bargain offer |
| POST | /api/bargain/lock | Lock price |
| POST | /api/bargain/unlock/:productId | Release lock |
| GET | /api/bargain/my-locks | Get user's locks |

### Orders
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/orders | Create order |
| GET | /api/orders | Get orders |
| PATCH | /api/orders/:id | Update order status |

### Notifications
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/notifications | Send notification |
| GET | /api/notifications | Get notifications |
| POST | /api/notifications/:id/read | Mark as read |
| POST | /api/notifications/read-all | Mark all as read |

## Bargaining Flow

1. User views a product and sees the original price
2. User can:
   - **Accept Price**: Lock at original price
   - **Bargain**: Enter a price within limited attempts
   - **Discount**: Available only after bargaining fails

3. Bargaining Logic:
   - User enters a price
   - If price is within shopkeeper's range → Success, can lock
   - If price is rejected → Attempt decremented
   - If all attempts exhausted → Discount becomes available

4. Price Lock:
   - Locks the agreed price for 30 minutes
   - Prevents other users from bargaining
   - User must complete order before expiry

## Database Schema

### User
- name, email, password_hash
- role (user/shopkeeper)
- followed_shops

### Shop
- owner_id, shop_name, domain
- address, phone, followers

### Product
- shop_id, name, image
- original_price, bargain_min, bargain_max
- max_attempts, discount_percent

### PriceLock
- product_id, user_id
- locked_price, lock_type
- expires_at, is_active

### Order
- user_id, shop_id, product_id
- final_price, delivery_type, status

### Notification
- shop_id, type, message
- recipients, read_by

## License

This project is created for educational purposes.

---

Built with ❤️ for local businesses
