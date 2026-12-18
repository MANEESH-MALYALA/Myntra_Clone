"""
Myntra-inspired Flask e-commerce demo.
Educational/portfolio use only — not affiliated with Myntra Designs Pvt. Ltd.
"""

import hmac
import os
import secrets
from functools import wraps
from urllib.parse import urlsplit
from werkzeug.security import generate_password_hash, check_password_hash
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, abort,
)

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE") == "1",
)


# ------------------------------------------------------------------ #
# Mock data layer (swap for a real DB in production)
# ------------------------------------------------------------------ #
USERS = {
    "demo@myntra.com": {"password_hash": generate_password_hash("demo123"), "name": "Aanya Sharma"},
}

PRODUCTS = [
    {
        "id": 1, "brand": "Tokyo Talkies", "name": "Floral Tiered Maxi Dress",
        "price": 1299, "mrp": 2599, "discount": 50, "rating": 4.3, "rating_count": 1284,
        "category": "Women", "tag": "Bestseller",
        "image": "https://images.unsplash.com/photo-1539109136881-3be0616acf4b?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": 2, "brand": "Roadster", "name": "Pure Cotton Oversized Tee",
        "price": 449, "mrp": 899, "discount": 50, "rating": 4.2, "rating_count": 8421,
        "category": "Men", "tag": "Trending",
        "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": 3, "brand": "HRX by Hrithik", "name": "Lightweight Running Shoes",
        "price": 2099, "mrp": 3499, "discount": 40, "rating": 4.5, "rating_count": 3902,
        "category": "Footwear", "tag": "New",
        "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": 4, "brand": "Sangria", "name": "Banarasi Woven Silk Saree",
        "price": 3499, "mrp": 6999, "discount": 50, "rating": 4.6, "rating_count": 612,
        "category": "Ethnic", "tag": "Heritage",
        "image": "https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": 5, "brand": "Levi's", "name": "511 Slim Fit Mid-Rise Jeans",
        "price": 2299, "mrp": 3499, "discount": 34, "rating": 4.4, "rating_count": 5104,
        "category": "Men", "tag": None,
        "image": "https://images.unsplash.com/photo-1542272604-787c3835535d?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": 6, "brand": "Lakmé Absolute", "name": "Matte Velvet Lip Crayon",
        "price": 650, "mrp": 850, "discount": 23, "rating": 4.1, "rating_count": 2018,
        "category": "Beauty", "tag": None,
        "image": "https://images.unsplash.com/photo-1586495777744-4413f21062fa?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": 7, "brand": "Mast & Harbour", "name": "Pure Linen Cuban Collar Shirt",
        "price": 1599, "mrp": 2799, "discount": 42, "rating": 4.3, "rating_count": 967,
        "category": "Men", "tag": "Editor's Pick",
        "image": "https://images.unsplash.com/photo-1604695573706-53170668f6a6?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": 8, "brand": "Caprese", "name": "Quilted Leather Sling Bag",
        "price": 2799, "mrp": 4999, "discount": 44, "rating": 4.5, "rating_count": 1430,
        "category": "Accessories", "tag": None,
        "image": "https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": 9, "brand": "Fastrack", "name": "Reflex Analog Strap Watch",
        "price": 1895, "mrp": 2595, "discount": 26, "rating": 4.2, "rating_count": 3210,
        "category": "Accessories", "tag": None,
        "image": "https://images.unsplash.com/photo-1524592094714-0f0654e20314?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": 10, "brand": "Vero Moda", "name": "Wrap Front Midi Dress",
        "price": 1799, "mrp": 2999, "discount": 40, "rating": 4.4, "rating_count": 786,
        "category": "Women", "tag": "Trending",
        "image": "https://images.unsplash.com/photo-1572804013309-59a88b7e92f1?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": 11, "brand": "Anouk", "name": "Embroidered Anarkali Kurta Set",
        "price": 999, "mrp": 1999, "discount": 50, "rating": 4.3, "rating_count": 2271,
        "category": "Ethnic", "tag": "Festive",
        "image": "https://images.unsplash.com/photo-1622445275576-721325763afe?auto=format&fit=crop&w=800&q=80",
    },
    {
        "id": 12, "brand": "Ray-Ban", "name": "Classic Aviator Sunglasses",
        "price": 6990, "mrp": 8990, "discount": 22, "rating": 4.7, "rating_count": 4156,
        "category": "Accessories", "tag": "Premium",
        "image": "https://images.unsplash.com/photo-1572635196237-14b3f281503f?auto=format&fit=crop&w=800&q=80",
    },
]

CATEGORIES = ["Women", "Men", "Ethnic", "Footwear", "Accessories", "Beauty"]


# ------------------------------------------------------------------ #
# Helpers
# ------------------------------------------------------------------ #
def safe_path(target):
    """Only allow local paths for post-login redirects."""
    if not target or not target.startswith("/") or target.startswith("//") or "\\" in target:
        return None
    parsed = urlsplit(target)
    return target if not parsed.scheme and not parsed.netloc else None


def csrf_token():
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_hex(32)
    return session["_csrf_token"]


@app.before_request
def verify_csrf():
    if request.method == "POST":
        expected = session.get("_csrf_token", "")
        submitted = request.form.get("_csrf_token", "")
        if not expected or not hmac.compare_digest(expected, submitted):
            abort(400, description="Invalid form token.")


app.jinja_env.globals["csrf_token"] = csrf_token


def get_product(pid):
    return next((p for p in PRODUCTS if p["id"] == pid), None)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            flash("Please sign in to continue.", "info")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


@app.context_processor
def inject_globals():
    cart = session.get("cart", {})
    return {
        "user_email": session.get("user"),
        "user_name": session.get("name"),
        "cart_count": sum(cart.values()) if cart else 0,
        "categories": CATEGORIES,
    }


# ------------------------------------------------------------------ #
# Public routes
# ------------------------------------------------------------------ #
@app.route("/")
def index():
    featured = [p for p in PRODUCTS if p.get("tag")]
    return render_template(
        "index.html",
        products=PRODUCTS,
        featured=featured[:4],
    )


@app.route("/category/<name>")
def category(name):
    items = [p for p in PRODUCTS if p["category"].lower() == name.lower()]
    return render_template("index.html", products=items, featured=[], category=name)


@app.route("/product/<int:pid>")
def product(pid):
    p = get_product(pid)
    if not p:
        abort(404)
    related = [x for x in PRODUCTS if x["category"] == p["category"] and x["id"] != pid][:4]
    return render_template("product.html", product=p, related=related)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()
        if not (name and email and message):
            flash("All fields are required.", "error")
        else:
            # In production: persist to DB / send via SMTP.
            flash("Demo contact form validated; no message was sent.", "success")
            return redirect(url_for("contact"))
    return render_template("contact.html")


# ------------------------------------------------------------------ #
# Auth
# ------------------------------------------------------------------ #
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        record = USERS.get(email)
        if record and check_password_hash(record["password_hash"], password):
            session.clear()
            session["user"] = email
            session["name"] = record["name"]
            flash(f"Welcome back, {record['name'].split()[0]}.", "success")
            return redirect(safe_path(request.args.get("next")) or url_for("index"))
        flash("Email or password is incorrect.", "error")
    return render_template("login.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        name = request.form.get("name", "").strip()
        if not (email and password and name):
            flash("All fields are required.", "error")
        elif email in USERS:
            flash("An account with that email already exists.", "error")
        elif len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
        else:
            USERS[email] = {"password_hash": generate_password_hash(password), "name": name}
            session.clear()
            session["user"] = email
            session["name"] = name
            flash("Account created.", "success")
            return redirect(url_for("index"))
    return render_template("signup.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Signed out.", "info")
    return redirect(url_for("index"))


@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html")


# ------------------------------------------------------------------ #
# Cart
# ------------------------------------------------------------------ #
@app.route("/cart")
@login_required
def cart():
    cart = session.get("cart", {})
    items, subtotal, savings = [], 0, 0
    for pid, qty in cart.items():
        p = get_product(int(pid))
        if not p:
            continue
        line_total = p["price"] * qty
        line_savings = (p["mrp"] - p["price"]) * qty
        items.append({**p, "qty": qty, "line_total": line_total})
        subtotal += line_total
        savings += line_savings
    shipping = 0 if subtotal == 0 or subtotal >= 1499 else 99
    total = subtotal + shipping
    return render_template(
        "cart.html",
        items=items, subtotal=subtotal, savings=savings,
        shipping=shipping, total=total,
    )


@app.route("/cart/add/<int:pid>", methods=["POST"])
@login_required
def cart_add(pid):
    if not get_product(pid):
        abort(404)
    cart = session.get("cart", {})
    cart[str(pid)] = min(cart.get(str(pid), 0) + 1, 10)
    session["cart"] = cart
    session.modified = True
    flash("Added to bag.", "success")
    return redirect(url_for("product", pid=pid))


@app.route("/cart/update/<int:pid>", methods=["POST"])
@login_required
def cart_update(pid):
    if not get_product(pid):
        abort(404)
    try:
        qty = int(request.form.get("qty", 1))
    except ValueError:
        qty = 1
    cart = session.get("cart", {})
    if qty <= 0:
        cart.pop(str(pid), None)
    else:
        cart[str(pid)] = min(qty, 10)
    session["cart"] = cart
    session.modified = True
    return redirect(url_for("cart"))


@app.route("/cart/remove/<int:pid>", methods=["POST"])
@login_required
def cart_remove(pid):
    cart = session.get("cart", {})
    cart.pop(str(pid), None)
    session["cart"] = cart
    session.modified = True
    flash("Removed from bag.", "info")
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["POST"])
@login_required
def checkout():
    session.pop("cart", None)
    flash("Demo checkout complete. No payment or email was sent.", "success")
    return redirect(url_for("index"))


# ------------------------------------------------------------------ #
# Error handlers
# ------------------------------------------------------------------ #
@app.errorhandler(404)
def not_found(_e):
    return render_template("404.html"), 404


# ------------------------------------------------------------------ #
if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)
