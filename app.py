import os

from dotenv import load_dotenv

load_dotenv()  # reads the .env file, so keys and secrets stay out of git

from flask import Flask, render_template, request, redirect, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

import chatbot
from db import get_db, init_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or "dev-only-change-me"
init_db()


def login_required(role=None):
    def deco(f):
        @wraps(f)
        def wrap(*a, **k):
            if "uid" not in session:
                return redirect("/login")
            u = get_db().execute("SELECT active FROM users WHERE id=?",
                                 (session["uid"],)).fetchone()
            if not u or not u["active"]:
                session.clear()
                flash("Your account is not active.")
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
        role = f.get("role")
        if role not in ("farmer", "customer"):
            role = "customer"
        try:
            con = get_db()
            con.execute(
                "INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                (f["name"], f["email"], generate_password_hash(f["password"]), role))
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
            if not u["active"]:
                flash("Your account is blocked. Contact the admin.")
                return render_template("login.html")
            session.update(uid=u["id"], name=u["name"], role=u["role"])
            go = {"farmer": "/farmer", "admin": "/admin"}.get(u["role"], "/")
            return redirect(go)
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
        WHERE p.qty>0 AND u.active=1 AND p.name LIKE ?""", (f"%{q}%",)).fetchall()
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


# ---------- ADMIN ----------
@app.route("/admin")
@login_required("admin")
def admin_dashboard():
    con = get_db()
    counts = {r["role"]: r["c"] for r in
              con.execute("SELECT role, COUNT(*) c FROM users GROUP BY role")}
    products = con.execute("SELECT COUNT(*) c FROM products").fetchone()["c"]
    o = con.execute("SELECT COUNT(*) c, COALESCE(SUM(total),0) s FROM orders").fetchone()
    recent = con.execute("""SELECT o.*, u.name AS customer, p.name AS product
        FROM orders o JOIN users u ON u.id=o.customer_id
        JOIN products p ON p.id=o.product_id
        ORDER BY o.id DESC LIMIT 5""").fetchall()
    return render_template("admin_dashboard.html",
                           farmers=counts.get("farmer", 0),
                           customers=counts.get("customer", 0),
                           products=products, orders=o["c"],
                           revenue=o["s"], recent=recent)


@app.route("/admin/users")
@login_required("admin")
def admin_users():
    role = request.args.get("role", "")
    q = request.args.get("q", "")
    sql = "SELECT * FROM users WHERE role != 'admin' AND (name LIKE ? OR email LIKE ?)"
    args = [f"%{q}%", f"%{q}%"]
    if role in ("farmer", "customer"):
        sql += " AND role=?"
        args.append(role)
    users = get_db().execute(sql + " ORDER BY id DESC", args).fetchall()
    return render_template("admin_users.html", users=users, role=role, q=q)


@app.route("/admin/users/<int:uid>/toggle", methods=["POST"])
@login_required("admin")
def admin_toggle(uid):
    con = get_db()
    con.execute("UPDATE users SET active = 1 - active WHERE id=? AND role != 'admin'", (uid,))
    con.commit()
    flash("User status updated.")
    return redirect(request.referrer or "/admin/users")


@app.route("/admin/users/<int:uid>/delete", methods=["POST"])
@login_required("admin")
def admin_delete(uid):
    con = get_db()
    u = con.execute("SELECT role FROM users WHERE id=?", (uid,)).fetchone()
    if u and u["role"] != "admin":
        if u["role"] == "farmer":
            con.execute("DELETE FROM orders WHERE product_id IN "
                        "(SELECT id FROM products WHERE farmer_id=?)", (uid,))
            con.execute("DELETE FROM products WHERE farmer_id=?", (uid,))
        else:
            con.execute("DELETE FROM orders WHERE customer_id=?", (uid,))
        con.execute("DELETE FROM users WHERE id=?", (uid,))
        con.commit()
        flash("User deleted.")
    return redirect("/admin/users")


# ---------- CHATBOT ----------
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    text = chatbot.reply(str(data.get("message", "")), session, get_db())
    return jsonify(reply=text)


if __name__ == "__main__":
    app.run(debug=True, port=5001)