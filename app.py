from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "replace_this_with_a_secure_random_key"  # <<-- ЗАМЕНИТЕ на случайную строку

# Demo products (замените/подключите БД при необходимости)
PRODUCTS = [
    {
        "id": 1,
        "name": "Пицца Маргарита",
        "old_price": 3000,
        "price": 1500,
        "stock": 3,
        "type": "hot",
        "image": "https://i.pinimg.com/originals/4d/56/f2/4d56f28a91823d3a1fb6790d57798af5.jpg"
    },
    {
        "id": 2,
        "name": "Суши сет",
        "old_price": 6500,
        "price": 3200,
        "stock": 2,
        "type": "hot",
        "image": "https://sushihouse.pro/wp-content/uploads/2018/09/grand-classic-giant-sushi-house-set-e1541251863296.jpg"
    },
    {
        "id": 3,
        "name": "Шашлык",
        "old_price": 2500,
        "price": 1200,
        "stock": 3,
        "type": "hot",
        "image": "https://avatars.mds.yandex.net/get-sprav-products/13852611/2a000001947f44149431e70ea108a631b7a0/M_height"
    },
{
        "id": 4,
        "name": "Хинкали",
        "old_price": 6500,
        "price": 3200,
        "stock": 2,
        "type": "hot",
        "image": "https://хинкальная-зедазени.рф/img/plate.png"
    },
{
        "id": 5,
        "name": "Лагман",
        "old_price": 3200,
        "price": 1300,
        "stock": 4,
        "type": "hot",
        "image": "https://avatars.dzeninfra.ru/get-zen_doc/271828/pub_6724b53b5fe86c3d4b95d77b_6724b5773c328b5fbf7ba9d3/scale_1200"
    },
    {
        "id": 6,
        "name": "Шоколадный торт",
        "old_price": 4500,
        "price": 3200   ,
        "stock": 5,
        "type": "dessert",
        "image": "https://i.pinimg.com/originals/dc/93/c9/dc93c9a2749bfe76c8919858e9ffee38.png"
    },
    {
        "id": 7,
        "name": "Мороженое",
        "old_price": 1200,
        "price": 600,
        "stock": 5,
        "type": "dessert",
        "image": "https://i.pinimg.com/736x/12/79/f5/1279f577f26be48e1fdb2ab3513bb858.jpg"
    },
    {
        "id": 8,
        "name": "Профитроли",
        "old_price": 1500,
        "price": 1100,
        "stock": 5,
        "type": "dessert",
        "image": "https://cdn1.ozone.ru/s3/multimedia-1-h/7524942389.jpg"
    },
{
        "id": 9,
        "name": "Меренговый рулет",
        "old_price": 2400,
        "price": 1700,
        "stock": 5,
        "type": "dessert",
        "image": "https://food2delivery.demoultron.ru/assets/images/products/136/cf36167449353e75f0cf082ff812829f6eaa076b.jpeg"
    },
]



USERS = {
    "user@example.com": {"password": "password123", "name": "Тестовый пользователь"}
}

# helper
def get_product(product_id):
    return next((p for p in PRODUCTS if p["id"] == product_id), None)

@app.route("/")
def index():
    return render_template("index.html", products=PRODUCTS)

@app.route("/product/<int:product_id>")
def product_page(product_id):
    product = get_product(product_id)
    if not product:
        return "Товар не найден", 404
    return render_template("product.html", product=product)

@app.route("/add_to_cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = get_product(product_id)
    if not product:
        flash("Товар не найден")
        return redirect(url_for("index"))

    try:
        qty = max(1, int(request.form.get("quantity", 1)))
    except ValueError:
        qty = 1

    cart = session.get("cart", {})
    prev = cart.get(str(product_id), 0)
    new_qty = prev + qty
    # optional: ограничение по stock
    if new_qty > product["stock"]:
        new_qty = product["stock"]
        flash("Достигнут максимум доступного количества")

    cart[str(product_id)] = new_qty
    session["cart"] = cart
    flash(f"Добавлено: {product['name']} ×{qty}")
    return redirect(url_for("cart"))

@app.route("/cart")
def cart():
    cart = session.get("cart", {})
    items = []
    total = 0
    for pid, qty in cart.items():
        p = get_product(int(pid))
        if not p:
            continue
        item_total = p["price"] * qty
        items.append({"product": p, "qty": qty, "item_total": item_total})
        total += item_total
    return render_template("cart.html", items=items, total=total)

@app.route("/cart/update", methods=["POST"])
def update_cart():
    # ожидаем form: product_id, quantity
    try:
        pid = int(request.form.get("product_id"))
        qty = int(request.form.get("quantity", 1))
    except (TypeError, ValueError):
        flash("Неверные данные")
        return redirect(url_for("cart"))

    product = get_product(pid)
    if not product:
        flash("Товар не найден")
        return redirect(url_for("cart"))

    if qty < 1:
        # удаляем
        session.get("cart", {}).pop(str(pid), None)
        flash("Товар удалён")
    else:
        if qty > product["stock"]:
            qty = product["stock"]
            flash("Достигнут максимум доступного количества")
        cart = session.get("cart", {})
        cart[str(pid)] = qty
        session["cart"] = cart
        flash("Кол-во обновлено")

    return redirect(url_for("cart"))

@app.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart = session.get("cart", {})
    cart.pop(str(product_id), None)
    session["cart"] = cart
    flash("Товар удалён из корзины")
    return redirect(url_for("cart"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = USERS.get(email)
        if user and user["password"] == password:
            session["user"] = {"email": email, "name": user.get("name")}
            flash("Вход успешен")
            return redirect(url_for("index"))
        else:
            flash("Неверный логин или пароль")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Вы вышли")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
