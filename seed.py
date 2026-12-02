from werkzeug.security import generate_password_hash
from db import get_db, init_db

init_db()
con = get_db()

if con.execute("SELECT COUNT(*) c FROM products").fetchone()["c"]:
    print("Sample data already exists. Nothing added.")
else:
    pw = generate_password_hash("1234")

    # (name, email, products)  product = (name, price, qty, unit, description)
    farmers = [
        ("Murugan", "murugan@test.com", [
            ("Country Tomatoes", 40, 25, "kg", "Fresh red tomatoes, picked this morning."),
            ("Fresh Cow Milk", 60, 18, "litre", "Pure morning batch, delivered chilled."),
            ("Carrots", 50, 20, "kg", "Crunchy and sweet."),
        ]),
        ("Lakshmi", "lakshmi@test.com", [
            ("Farm Eggs", 90, 3, "dozen", "Free-range, collected today."),
            ("Green Chilli", 70, 15, "kg", "Hot and fresh from the field."),
            ("Corn", 25, 40, "piece", "Sweet corn, just harvested."),
        ]),
        ("Selvam", "selvam@test.com", [
            ("Nendran Bananas", 55, 30, "dozen", "Naturally ripened, no chemicals."),
            ("Tender Coconut", 35, 12, "piece", "Sweet water, straight from the grove."),
            ("Mangoes", 120, 15, "kg", "Sweet Banganapalli mangoes."),
        ]),
        ("Kavitha", "kavitha@test.com", [
            ("Sambar Onions", 30, 60, "kg", "Small, sweet and full of flavour."),
            ("Potatoes", 35, 50, "kg", "Fresh farm potatoes."),
            ("Brinjal", 45, 22, "kg", "Tender purple brinjal."),
        ]),
        ("Rajan", "rajan@test.com", [
            ("Ponni Rice", 65, 100, "kg", "Fresh milled, unpolished rice."),
            ("Groundnut", 110, 35, "kg", "Farm fresh peanuts."),
            ("Fresh Buttermilk", 20, 4, "litre", "Homemade, made this morning."),
        ]),
    ]

    for name, email, products in farmers:
        con.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                    (name, email, pw, "farmer"))
        fid = con.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()["id"]
        for p in products:
            con.execute("INSERT INTO products(farmer_id,name,price,qty,unit,description) VALUES(?,?,?,?,?,?)",
                        (fid, *p))

    con.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                ("Ravi", "customer@test.com", pw, "customer"))

    con.commit()
    print("Sample data added: 5 farmers, 15 products, 1 customer.")
