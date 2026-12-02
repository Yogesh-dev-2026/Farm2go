# Farm2Go

Farm-to-customer marketplace built with Flask and SQLite. Farmers list fresh produce, customers browse, add to cart and place orders.

## Features
- Farmer and customer registration and login (role based)
- Farmers add and delete products, with a stock dashboard
- Customers search produce, add to cart and checkout
- Order history and automatic stock update
- Responsive UI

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
Open http://127.0.0.1:5000

Test logins after seeding: farmer@test.com / 1234 and customer@test.com / 1234
