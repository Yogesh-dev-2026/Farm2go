from werkzeug.security import generate_password_hash
from db import get_db, init_db

init_db()
con = get_db()
email = "admin@farm2go.com"

if con.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
    print("Admin already exists.")
else:
    con.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                ("Admin", email, generate_password_hash("admin123"), "admin"))
    con.commit()
    print("Admin created: admin@farm2go.com / admin123")