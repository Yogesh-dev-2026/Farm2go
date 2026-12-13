# Farm2Go

Farm-to-customer marketplace built with Flask and SQLite. Farmers list fresh produce, customers browse, add to cart and place orders.

## Features
- Farmer and customer registration and login (role based)
- Farmers add and delete products, with a stock dashboard
- Customers search produce, add to cart and checkout
- Order history and automatic stock update
- Responsive UI

## Screenshots

Click any screenshot to view it in full size.

### 1. Home Page
[![Farm2Go Home](screenshots/home.png)](screenshots/home.png)

### 2. Customer Login
[![Customer Login](screenshots/customer-login.png)](screenshots/customer-login.png)

### 3. Farmer Login
[![Farmer Login](screenshots/farmer-login.png)](screenshots/farmer-login.png)

### 4. Products Page

| Products 1 | Products 2 |
|---|---|
| [![Products 1](screenshots/products-1.png)](screenshots/products-1.png) | [![Products 2](screenshots/products-2.png)](screenshots/products-2.png) |

### 5. More Products
[![Products 3](screenshots/products-3.png)](screenshots/products-3.png)

### 6. Customer Shopping Cart
[![Shopping Cart](screenshots/cart.png)](screenshots/cart.png)

### 7. Farmer Products Management
[![Farmer Products](screenshots/farmer-products.png)](screenshots/farmer-products.png)

## Admin panel

### Admin login
![Admin login](screenshots/admin/admin-login.png)

### Dashboard
![Admin dashboard](screenshots/admin/admin-dashboard.png)

### Manage users
![Manage users](screenshots/admin/admin-users.png)


## AI-Powered Shopping Assistant

Farm2Go includes an AI-powered shopping assistant that helps customers:

- Get answers to product-related questions.
- Find the cheapest available products.
- Receive relevant responses to shopping queries.
- Handle unsupported or unrelated questions appropriately.

### Chat button on the home page
![Chatbot on the home page](screenshots/chatbot/homepage.png)

### Cheapest products
![Cheapest products](screenshots/chatbot/cheapest.png)

### AI answer
![AI answer](screenshots/chatbot/ai-answer.png)

### Stays on topic
![Refusal](screenshots/chatbot/refusal.png)
## Tech stack
Python, Flask, SQLite, Jinja2, HTML, CSS

## Run locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python seed.py      # optional sample data
python app.py
```
Open the application in your browser:

http://127.0.0.1:5001

