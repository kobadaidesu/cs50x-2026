from decimal import Decimal, InvalidOperation

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd


app = Flask(__name__)

# Automatically reload templates after changes
app.config["TEMPLATES_AUTO_RELOAD"] = True

# Format numbers as US dollars in Jinja
app.jinja_env.filters["usd"] = usd
app.jinja_env.filters["abs"] = abs

# Store session information on the server
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Connect to the SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Disable browser caching."""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


# Create a table for all buy and sell transactions
db.execute(
    """
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        symbol TEXT NOT NULL,
        shares INTEGER NOT NULL,
        price NUMERIC NOT NULL,
        transacted TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """
)

db.execute(
    """
    CREATE INDEX IF NOT EXISTS transactions_user_id
    ON transactions(user_id)
    """
)


def positive_integer(value):
    """Return a positive integer, or None if invalid."""
    if value is None:
        return None

    value = value.strip()

    if not value.isdigit():
        return None

    number = int(value)

    if number <= 0:
        return None

    return number


@app.route("/")
@login_required
def index():
    """Display the user's portfolio."""

    holdings = db.execute(
        """
        SELECT symbol, SUM(shares) AS shares
        FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING SUM(shares) > 0
        ORDER BY symbol
        """,
        session["user_id"],
    )

    portfolio = []
    stocks_total = 0.0

    for holding in holdings:
        quote = lookup(holding["symbol"])

        if quote is None:
            continue

        shares = holding["shares"]
        price = quote["price"]
        total = shares * price

        portfolio.append(
            {
                "name": quote["name"],
                "symbol": quote["symbol"],
                "shares": shares,
                "price": price,
                "total": total,
            }
        )

        stocks_total += total

    rows = db.execute(
        "SELECT cash FROM users WHERE id = ?",
        session["user_id"],
    )

    cash = rows[0]["cash"]
    grand_total = cash + stocks_total

    return render_template(
        "index.html",
        portfolio=portfolio,
        cash=cash,
        grand_total=grand_total,
    )


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Allow the user to buy shares."""

    if request.method == "POST":
        symbol = request.form.get("symbol", "").strip()
        shares = positive_integer(request.form.get("shares"))

        if not symbol:
            return apology("must provide symbol")

        if shares is None:
            return apology("shares must be a positive integer")

        quote = lookup(symbol)

        if quote is None:
            return apology("invalid symbol")

        rows = db.execute(
            "SELECT cash FROM users WHERE id = ?",
            session["user_id"],
        )

        cash = rows[0]["cash"]
        cost = quote["price"] * shares

        if cost > cash:
            return apology("not enough cash")

        db.execute(
            """
            INSERT INTO transactions (user_id, symbol, shares, price)
            VALUES (?, ?, ?, ?)
            """,
            session["user_id"],
            quote["symbol"],
            shares,
            quote["price"],
        )

        db.execute(
            """
            UPDATE users
            SET cash = cash - ?
            WHERE id = ?
            """,
            cost,
            session["user_id"],
        )

        flash(
            f"Bought {shares} share(s) of {quote['symbol']}."
        )

        return redirect("/")

    return render_template("buy.html")


@app.route("/history")
@login_required
def history():
    """Display all of the user's transactions."""

    transactions = db.execute(
        """
        SELECT
            symbol,
            shares,
            price,
            transacted,
            CASE
                WHEN shares > 0 THEN 'BUY'
                ELSE 'SELL'
            END AS type
        FROM transactions
        WHERE user_id = ?
        ORDER BY transacted DESC, id DESC
        """,
        session["user_id"],
    )

    return render_template(
        "history.html",
        transactions=transactions,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log the user in."""

    session.clear()

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username:
            return apology("must provide username", 403)

        if not password:
            return apology("must provide password", 403)

        rows = db.execute(
            "SELECT * FROM users WHERE username = ?",
            username,
        )

        if (
            len(rows) != 1
            or not check_password_hash(rows[0]["hash"], password)
        ):
            return apology("invalid username and/or password", 403)

        session["user_id"] = rows[0]["id"]

        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Log the user out."""

    session.clear()
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Look up a stock's current price."""

    if request.method == "POST":
        symbol = request.form.get("symbol", "").strip()

        if not symbol:
            return apology("must provide symbol")

        stock = lookup(symbol)

        if stock is None:
            return apology("invalid symbol")

        return render_template("quoted.html", stock=stock)

    return render_template("quote.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register a new user."""

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        if not username:
            return apology("must provide username")

        if not password:
            return apology("must provide password")

        if not confirmation:
            return apology("must confirm password")

        if password != confirmation:
            return apology("passwords do not match")

        password_hash = generate_password_hash(password)

        try:
            user_id = db.execute(
                """
                INSERT INTO users (username, hash)
                VALUES (?, ?)
                """,
                username,
                password_hash,
            )
        except ValueError:
            return apology("username already exists")

        session["user_id"] = user_id

        flash("Registration successful.")
        return redirect("/")

    return render_template("register.html")


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Allow the user to sell shares."""

    holdings = db.execute(
        """
        SELECT symbol, SUM(shares) AS shares
        FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING SUM(shares) > 0
        ORDER BY symbol
        """,
        session["user_id"],
    )

    if request.method == "POST":
        symbol = request.form.get("symbol", "").strip().upper()
        shares = positive_integer(request.form.get("shares"))

        if not symbol:
            return apology("must select symbol")

        if shares is None:
            return apology("shares must be a positive integer")

        owned_rows = db.execute(
            """
            SELECT SUM(shares) AS shares
            FROM transactions
            WHERE user_id = ? AND symbol = ?
            """,
            session["user_id"],
            symbol,
        )

        owned = owned_rows[0]["shares"]

        if owned is None or owned <= 0:
            return apology("you do not own this stock")

        if shares > owned:
            return apology("not enough shares")

        quote = lookup(symbol)

        if quote is None:
            return apology("invalid symbol")

        proceeds = quote["price"] * shares

        db.execute(
            """
            INSERT INTO transactions (user_id, symbol, shares, price)
            VALUES (?, ?, ?, ?)
            """,
            session["user_id"],
            quote["symbol"],
            -shares,
            quote["price"],
        )

        db.execute(
            """
            UPDATE users
            SET cash = cash + ?
            WHERE id = ?
            """,
            proceeds,
            session["user_id"],
        )

        flash(
            f"Sold {shares} share(s) of {quote['symbol']}."
        )

        return redirect("/")

    return render_template("sell.html", holdings=holdings)


@app.route("/add-cash", methods=["GET", "POST"])
@login_required
def add_cash():
    """Personal touch: allow users to add virtual cash."""

    if request.method == "POST":
        raw_amount = request.form.get("amount", "").strip()

        try:
            amount = Decimal(raw_amount)
        except InvalidOperation:
            return apology("invalid cash amount")

        if not amount.is_finite() or amount <= 0:
            return apology("cash amount must be positive")

        if amount > Decimal("1000000"):
            return apology("cash amount is too large")

        db.execute(
            """
            UPDATE users
            SET cash = cash + ?
            WHERE id = ?
            """,
            float(amount),
            session["user_id"],
        )

        flash(f"Added {usd(float(amount))} in virtual cash.")
        return redirect("/")

    return render_template("add_cash.html")
