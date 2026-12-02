from webbrowser import get
from flask import Flask, render_template, request, redirect, session, flash
from httpx import get
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from db import get_db, init_db

app = Flask(__name__)
app.secret_key = 'your_secret_key'   # Replace with a secure random key 
init_db()

def login_required(f):
    def deco(f):
        @wraps(f)
        def wrap(*args, **kwargs):
            if "user_id" not in session:
                return redirect("/login")
            if role and session["role"] != role:
                return redirect("/")
            return f(*args, **kwargs)
        return wrap
    return deco

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        f= request.form
        try:
            con = get.db()
            con.execute("INSERT INTO users(username, email, password, role) VALUES(?,?,?,?)"),
                (f["name"], f["email"], generate_password_hash(f["password"]), "user")
            con.commit()
            flash("Registration successful! Please log in.", "success")
        except Exception as e:
            print(e)
            flash("Email already exists or an error occurred. Please try again.", "danger")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        con =get_db()
        user = con.execute("SELECT * FROM users WHERE email=?", (request.form["email"],)).fetchone()
        if user and check_password_hash(user["password"], request.form["password"]):
            session.update({"user_id": user["id"], "role": user["role"]})
            return redirect("/farmer" if user["role"] == "farmer" else "/")
        flash("Login successful!", "success")
            return redirect("/")
    else:
        flash("Invalid email or password. Please tyr again.","danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/farmer")
@login_required("farmer")
def farmer():
    con = get_db()
    items = con.execute("SELECT * FROM products WHERE farmer_id=?", (session["user_id"],)).fetchall()
    return render.template("farmer.html", items=items)

@app.route("/farmer/add_product", methods=["GET", "POST"])
@login_required("farmer")
def add_product():
    if request.method == "POST";
        f=request.form
        con = get_db()
        con.execute("INSERT INTO products(farmer_id, name, price, qty, unit, description) VALUES(?,?,?,?,?,?)",
            (session["user_id"], f["name"], f["price"], f["qty"], f["unit"], f["description"]))
        con.commit()
        flash("Product added successfully!", "success")
        return redirect("/farmer")
        return render_template("add_product.html") 

@app.route("farmer/delete/<int:pid>")
@login_required("farmer")
def delete_product(pid):
    con = get_db()
    con.execute("DELETE FROM products WHERE id=? AND  farmer_id=?", (pid, session["user_id"]))
    con.commit()
    flash("Prduct deleted successfully!", "success")
    return redirect("/farmer")

           
if __name__ == "__main__":
    app.run(debug=True)
    