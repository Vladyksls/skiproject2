# app.py
from flask import flash, abort
from data import products
from datetime import timedelta
from flask import Flask, render_template, request, redirect, url_for, session


app = Flask(__name__)
app.secret_key = "super-secret-key"
app.permanent_session_lifetime = timedelta(days=7)
users = {}


# ----- helpers -----
def unique_values(items, key):
    return sorted({p.get(key) for p in items if p.get(key) is not None})


def apply_filters(items):
    filtered = items[:]

    # SEARCH (by name)
    q = request.args.get("q", "").strip().lower()
    if q:
        filtered = [p for p in filtered if q in p["name"].lower()]

    # PRICE
    min_price = request.args.get("min_price", type=int)
    max_price = request.args.get("max_price", type=int)

    if min_price is not None:
        filtered = [p for p in filtered if p["price"] >= min_price]
    if max_price is not None:
        filtered = [p for p in filtered if p["price"] <= max_price]

    # MULTI: brand / level / style
    brands = request.args.getlist("brand")
    if brands:
        filtered = [p for p in filtered if p.get("brand") in brands]

    levels = request.args.getlist("level")
    if levels:
        filtered = [p for p in filtered if p.get("level") in levels]

    styles = request.args.getlist("style")
    if styles:
        filtered = [p for p in filtered if p.get("style") in styles]

    # SORT
    sort = request.args.get("sort", "default")
    if sort == "price_asc":
        filtered.sort(key=lambda p: p["price"])
    elif sort == "price_desc":
        filtered.sort(key=lambda p: p["price"], reverse=True)
    elif sort == "name":
        filtered.sort(key=lambda p: p["name"].lower())

    return filtered


# ----- routes -----
@app.route("/")
def home():
    # підрахунок по категоріях (красиво для головної)
    categories = {}
    for p in products:
        categories[p["category"]] = categories.get(p["category"], 0) + 1

    new_arrivals = [p for p in products if p.get("is_new")]
    sales = [p for p in products if p.get("is_sale")]

    return render_template("index.html", categories=categories, new_arrivals=new_arrivals[:1], sales=sales[:1], products=products[:4])

@app.route("/test")
def test():
    return render_template("test.html")

@app.route("/catalog/<category>")
def catalog(category):
    category_items = [p for p in products if p.get("category") == category]
    if not category_items:
        abort(404)

    filtered = apply_filters(category_items)

    # дані для чекбоксів
    filters = {
        "brands": unique_values(category_items, "brand"),
        "levels": unique_values(category_items, "level"),
        "styles": unique_values(category_items, "style"),
    }

    # щоб шаблон знав що вибрано
    selected = {
        "q": request.args.get("q", ""),
        "min_price": request.args.get("min_price", ""),
        "max_price": request.args.get("max_price", ""),
        "brand": request.args.getlist("brand"),
        "level": request.args.getlist("level"),
        "style": request.args.getlist("style"),
        "sort": request.args.get("sort", "default"),
    }

    return render_template(
        "catalog.html",
        category=category,
        products=filtered,
        filters=filters,
        selected=selected,
        count=len(filtered)
    )


@app.route("/product/<int:pid>")
def product_page(pid):
    item = next((p for p in products if p["id"] == pid), None)
    if not item:
        abort(404)

    related = [p for p in products if p["category"] == item["category"] and p["id"] != pid][:4]
    return render_template("product.html", product=item, related=related)


@app.route("/sales")
def sales():
    sale_items = [p for p in products if p.get("is_sale")]
    return render_template("catalog.html",
                           category="sales",
                           products=apply_filters(sale_items),
                           filters={
                               "brands": unique_values(sale_items, "brand"),
                               "levels": unique_values(sale_items, "level"),
                               "styles": unique_values(sale_items, "style"),
                           },
                           selected={
                               "q": request.args.get("q", ""),
                               "min_price": request.args.get("min_price", ""),
                               "max_price": request.args.get("max_price", ""),
                               "brand": request.args.getlist("brand"),
                               "level": request.args.getlist("level"),
                               "style": request.args.getlist("style"),
                               "sort": request.args.get("sort", "default"),
                           },
                           count=len(apply_filters(sale_items))
                           )


@app.route("/arrivals")
def arrivals():
    new_items = [p for p in products if p.get("is_new")]
    return render_template("catalog.html",
                           category="arrivals",
                           products=apply_filters(new_items),
                           filters={
                               "brands": unique_values(new_items, "brand"),
                               "levels": unique_values(new_items, "level"),
                               "styles": unique_values(new_items, "style"),
                           },
                           selected={
                               "q": request.args.get("q", ""),
                               "min_price": request.args.get("min_price", ""),
                               "max_price": request.args.get("max_price", ""),
                               "brand": request.args.getlist("brand"),
                               "level": request.args.getlist("level"),
                               "style": request.args.getlist("style"),
                               "sort": request.args.get("sort", "default"),
                           },
                           count=len(apply_filters(new_items))
                           )


@app.route("/add-to-cart/<int:product_id>")
def add_to_cart(product_id):
    if "cart" not in session:
        session["cart"] = []

    session["cart"].append(product_id)
    session.modified = True

    flash("Товар добавлен в корзину")
    return redirect(request.referrer or url_for("cart"))

@app.route("/remove_from_cart/<int:product_id>")
def remove_from_cart(product_id):
    cart = session.get("cart", [])

    if product_id in cart:
        cart.remove(product_id)

    session["cart"] = cart
    return redirect(url_for("cart"))



@app.route("/cart")
def cart():
    cart_ids = session.get("cart", [])
    cart_products = [p for p in products if p["id"] in cart_ids]
    total = sum(p["price"] for p in cart_products)

    return render_template(
        "cart.html",
        products=cart_products,
        total=total
    )

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if request.method == "POST":
        session.pop("cart", None)
        flash("Оплата прошла успешно! Спасибо за покупку 🎉")
        return redirect(url_for("home"))

    return render_template("checkout.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        users[email] = password   # ← THIS is critical
        session["user"] = email

        return redirect(url_for("home"))

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("home"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if email in users and users[email] == password:
            session["user"] = email
            return redirect(url_for("home"))

        return "Invalid login"

    return render_template("login.html")


if __name__ == "__main__":
    app.run(debug=True)
