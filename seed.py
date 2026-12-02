from werkzeug.security import generate_password_hash
from db import get_db, init_db

init_db()
con = get_db()

if con.execute("SELECT COUNT(*) c FROM products").fetchone()["c"]:
    print("Sample data already exists. Nothing added.")
else:
    con.execute("INSERT OR IGNORE INTO users(name,email,password,role) VALUES(?,?,?,?)",
                ("Murugan", "farmer@test.com", generate_password_hash("1234"), "farmer"))
    con.execute("INSERT OR IGNORE INTO users(name,email,password,role) VALUES(?,?,?,?)",
                ("Ravi", "customer@test.com", generate_password_hash("1234"), "customer"))
    fid = con.execute("SELECT id FROM users WHERE email='farmer@test.com'").fetchone()["id"]
    products = [
        ("Country Tomatoes", 40, 25, "kg", "Fresh red tomatoes, picked this morning."),
        ("Farm Eggs", 90, 3, "dozen", "Free-range, collected today."),
        ("Nendran Bananas", 55, 30, "dozen", "Naturally ripened, no chemicals."),
        ("Fresh Cow Milk", 60, 18, "litre", "Pure morning batch."),
        ("Sambar Onions", 30, 60, "kg", "Small, sweet and full of flavour."),
        ("Carrots", 50, 20, "kg", "Crunchy and sweet."),
    ]
    for p in products:
        con.execute("INSERT INTO products(farmer_id,name,price,qty,unit,description) VALUES(?,?,?,?,?,?)", (fid, *p))
    con.commit()
    print("Sample data added!  Farmer: farmer@test.com / 1234   Customer: customer@test.com / 1234")
