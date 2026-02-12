# Inventory & Customer Management System

A production-ready desktop application for small businesses to manage products (inventory), customers, and orders with authentication and analytics.

## Features
- User authentication with bcrypt password hashing, login lockout, and reset codes
- Product inventory management (CRUD, search, filtering, sorting)
- Customer management (CRUD, validation, purchase recency filter)
- Order management with stock checks and transactional inventory updates
- Analytics dashboard with top products/customers, frequency, and segmentation
- SQLite persistence with auto-migrations and seed data
- Modern Tkinter UI with reusable table widgets, modals, and toast messages

## Tech Stack
- Python 3.11
- Tkinter (UI)
- SQLite (database)
- bcrypt (password hashing)
- pytest (tests)

## How to Run
```bash
cd inventory_customer_app
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python main.py
```

## How to Run Tests
```bash
pytest
```

## Screenshots
- Dashboard: (placeholder)
- Products: (placeholder)
- Customers: (placeholder)
- Orders: (placeholder)
- Analytics: (placeholder)

## Data Model
Tables:
- users
- products
- customers
- orders
- order_items
- login_attempts
- password_resets

See `app/database/schema.py` for definitions.

## Future Improvements
- CSV import/export
- Role-based permissions
- Advanced reporting exports (PDF/Excel)
- Barcode scanner integration
- Cloud sync
