# Cafeteria Management System

A small web application for managing a cafeteria, built with Flask. Customers can browse the menu, add items to a cart, and place orders. Admin users can manage products and keep track of incoming orders.

## Features

- Account registration and login, with hashed passwords.
- Product listings with prices, categories, and images.
- Shopping cart and checkout.
- Order history and individual order details.
- Admin tools for adding, editing, and deleting products.
- Order management, including status updates.
- SQLite database for storing application data.

## Built with

- Python and Flask
- Flask-SQLAlchemy and SQLite
- Flask-Login for user sessions
- Flask-WTF and WTForms for forms and input validation
- Flask-Migrate for database migration support
- HTML, CSS, and Jinja2

## Requirements

- Python 3.10 or later
- `pip`

## Setup and run

Run these commands from the project directory. The examples below use Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install Flask Flask-SQLAlchemy Flask-Migrate Flask-Login Flask-WTF email-validator
```

Create the database tables the first time you run the app:

```powershell
python -c "from app import app, db; app.app_context().push(); db.create_all()"
```

Start the application:

```powershell
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. The home page requires a login, so create an account at `/register` first.

## Using the application

1. Register an account and log in.
2. Add products to your cart from the products page, then review the cart and submit your order.
3. Visit **My Orders** to see past orders and open an order for its details.
4. Admin users can manage products and orders from the admin pages.

The catalog is empty when the database is first created. Add products through the admin product page. For a product image, enter the name of an image file in `static/images`, such as `burger.jpg`.

## Project structure

```text
.
├── app.py              # Flask setup, database models, and routes
├── forms.py            # Registration and login forms
├── templates/          # Jinja2 page templates
├── static/
│   ├── css/            # Stylesheets
│   └── images/         # Product images
├── migrations/         # Flask-Migrate configuration
└── instance/           # Local database
```

## Notes

- The app uses SQLite. The database file is stored locally in the `instance` directory.
- The current configuration runs with `debug=True` and a placeholder session secret. Before deploying publicly, set a secure `SECRET_KEY` and turn off debug mode.
- The registration form currently lets users choose the admin role. Disable that option or otherwise restrict admin account creation before making the app available to the public.
