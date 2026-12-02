from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from db import get_db, init_db

app = Flask(__name__)
app.secret_key = "change-this-secret"
init_db()


def login_required(role=None):
    def deco(f):
        @wraps(f)
        def wrap(*a, **k):
            if "uid" not in session:
                return redirect("/login")
            if role and session["role"] != role:
                return redirect("/")
            return f(*a, **k)
        return wrap
    return deco


# ---------- AUTH ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        f = request.form
        try:
            con = get_db()
            con.execute(
                "INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                (f["name"], f["email"], generate_password_hash(f["password"]), f["role"]))
            con.commit()
            flash("Registered! Please login.")
            return redirect("/login")
        except Exception:
            flash("Email already exists.")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        con = get_db()
        u = con.execute("SELECT * FROM users WHERE email=?",
                        (request.form["email"],)).fetchone()
        if u and check_password_hash(u["password"], request.form["password"]):
            session.update(uid=u["id"], name=u["name"], role=u["role"])
            return redirect("/farmer" if u["role"] == "farmer" else "/")
        flash("Invalid email or password.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------- FARMER ----------
@app.route("/farmer")
@login_required("farmer")
def farmer():
    con = get_db()
    items = con.execute("SELECT * FROM products WHERE farmer_id=?",
                        (session["uid"],)).fetchall()
    return render_template("farmer.html", items=items)


@app.route("/farmer/add", methods=["GET", "POST"])
@login_required("farmer")
def add_product():
    if request.method == "POST":
        f = request.form
        con = get_db()
        con.execute(
            "INSERT INTO products(farmer_id,name,price,qty,unit,description) VALUES(?,?,?,?,?,?)",
            (session["uid"], f["name"], f["price"], f["qty"], f["unit"], f["description"]))
        con.commit()
        return redirect("/farmer")
    return render_template("add_product.html")


@app.route("/farmer/delete/<int:pid>")
@login_required("farmer")
def delete_product(pid):
    con = get_db()
    con.execute("DELETE FROM products WHERE id=? AND farmer_id=?", (pid, session["uid"]))
    con.commit()
    return redirect("/farmer")


# ---------- CUSTOMER ----------
@app.route("/")
def index():
    q = request.args.get("q", "")
    con = get_db()
    items = con.execute("""SELECT p.*, u.name AS farmer FROM products p
        JOIN users u ON u.id=p.farmer_id
        WHERE p.qty>0 AND p.name LIKE ?""", (f"%{q}%",)).fetchall()
    return render_template("index.html", items=items, q=q)


@app.route("/cart/add/<int:pid>")
@login_required("customer")
def cart_add(pid):
    cart = session.get("cart", {})
    cart[str(pid)] = cart.get(str(pid), 0) + 1
    session["cart"] = cart
    flash("Added to cart")
    return redirect("/")


@app.route("/cart")
@login_required("customer")
def cart():
    con = get_db()
    rows, total = [], 0
    for pid, qty in session.get("cart", {}).items():
        p = con.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
        if p:
            sub = p["price"] * qty
            total += sub
            rows.append({"p": p, "qty": qty, "sub": sub})
    return render_template("cart.html", rows=rows, total=total)


@app.route("/cart/clear")
@login_required("customer")
def cart_clear():
    session.pop("cart", None)
    return redirect("/cart")


@app.route("/checkout")
@login_required("customer")
def checkout():
    con = get_db()
    for pid, qty in session.get("cart", {}).items():
        p = con.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
        if p and p["qty"] >= qty:
            con.execute(
                "INSERT INTO orders(customer_id,product_id,qty,total) VALUES(?,?,?,?)",
                (session["uid"], pid, qty, p["price"] * qty))
            con.execute("UPDATE products SET qty=qty-? WHERE id=?", (qty, pid))
    con.commit()
    session.pop("cart", None)
    flash("Order placed!")
    return redirect("/orders")


@app.route("/orders")
@login_required("customer")
def orders():
    con = get_db()
    rows = con.execute("""SELECT o.*, p.name FROM orders o
        JOIN products p ON p.id=o.product_id
        WHERE o.customer_id=? ORDER BY o.id DESC""", (session["uid"],)).fetchall()
    return render_template("orders.html", rows=rows)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
