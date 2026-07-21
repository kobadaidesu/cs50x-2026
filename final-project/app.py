from datetime import datetime
from functools import wraps

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)

app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"

Session(app)

db = SQL("sqlite:///devlog.db")

CATEGORIES = [
    "C",
    "Python",
    "Go",
    "JavaScript",
    "Swift",
    "Database",
    "Cloud",
    "Algorithm",
    "Other",
]


@app.after_request
def after_request(response):
    """ブラウザのキャッシュを無効にする。"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


def login_required(view_function):
    """ログイン中のユーザーだけがページを開けるようにする。"""

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")

        return view_function(*args, **kwargs)

    return wrapped_view


def positive_integer(value):
    """正の整数ならintへ変換し、無効ならNoneを返す。"""

    if value is None:
        return None

    value = value.strip()

    if not value.isdigit():
        return None

    number = int(value)

    if number <= 0:
        return None

    return number


def valid_date(value):
    """YYYY-MM-DD形式の正しい日付か確認する。"""

    try:
        datetime.strptime(value, "%Y-%m-%d")
    except (TypeError, ValueError):
        return False

    return True


@app.route("/")
@login_required
def index():
    """ダッシュボードを表示する。"""

    user = db.execute(
        """
        SELECT username
        FROM users
        WHERE id = ?
        """,
        session["user_id"],
    )

    summary = db.execute(
        """
        SELECT
            COUNT(*) AS log_count,
            COALESCE(SUM(minutes), 0) AS total_minutes
        FROM study_logs
        WHERE user_id = ?
        """,
        session["user_id"],
    )[0]

    active_goals = db.execute(
        """
        SELECT COUNT(*) AS goal_count
        FROM goals
        WHERE user_id = ?
          AND is_completed = 0
        """,
        session["user_id"],
    )[0]["goal_count"]

    recent_logs = db.execute(
        """
        SELECT
            id,
            title,
            category,
            minutes,
            study_date
        FROM study_logs
        WHERE user_id = ?
        ORDER BY study_date DESC, created_at DESC
        LIMIT 5
        """,
        session["user_id"],
    )

    category_totals = db.execute(
        """
        SELECT
            category,
            SUM(minutes) AS total_minutes
        FROM study_logs
        WHERE user_id = ?
        GROUP BY category
        ORDER BY total_minutes DESC
        """,
        session["user_id"],
    )

    return render_template(
        "index.html",
        username=user[0]["username"],
        log_count=summary["log_count"],
        total_minutes=summary["total_minutes"],
        active_goals=active_goals,
        recent_logs=recent_logs,
        category_totals=category_totals,
    )


@app.route("/add", methods=["GET", "POST"])
@login_required
def add():
    """新しい学習記録を追加する。"""

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        minutes = positive_integer(request.form.get("minutes"))
        study_date = request.form.get("study_date", "").strip()
        notes = request.form.get("notes", "").strip()

        if not title:
            flash("学習タイトルを入力してください。", "danger")
            return render_template(
                "add.html",
                categories=CATEGORIES,
            )

        if len(title) > 100:
            flash("タイトルは100文字以内にしてください。", "danger")
            return render_template(
                "add.html",
                categories=CATEGORIES,
            )

        if category not in CATEGORIES:
            flash("正しいカテゴリを選択してください。", "danger")
            return render_template(
                "add.html",
                categories=CATEGORIES,
            )

        if minutes is None:
            flash("学習時間は正の整数で入力してください。", "danger")
            return render_template(
                "add.html",
                categories=CATEGORIES,
            )

        if minutes > 1440:
            flash("学習時間は1440分以内にしてください。", "danger")
            return render_template(
                "add.html",
                categories=CATEGORIES,
            )

        if not valid_date(study_date):
            flash("正しい学習日を入力してください。", "danger")
            return render_template(
                "add.html",
                categories=CATEGORIES,
            )

        if len(notes) > 1000:
            flash("メモは1000文字以内にしてください。", "danger")
            return render_template(
                "add.html",
                categories=CATEGORIES,
            )

        db.execute(
            """
            INSERT INTO study_logs
                (user_id, title, category, minutes, notes, study_date)
            VALUES
                (?, ?, ?, ?, ?, ?)
            """,
            session["user_id"],
            title,
            category,
            minutes,
            notes,
            study_date,
        )

        flash("学習記録を追加しました。", "success")
        return redirect("/history")

    return render_template(
        "add.html",
        categories=CATEGORIES,
    )


@app.route("/history")
@login_required
def history():
    """学習記録一覧を表示する。"""

    selected_category = request.args.get("category", "").strip()

    if selected_category and selected_category not in CATEGORIES:
        selected_category = ""

    if selected_category:
        logs = db.execute(
            """
            SELECT
                id,
                title,
                category,
                minutes,
                notes,
                study_date,
                created_at
            FROM study_logs
            WHERE user_id = ?
              AND category = ?
            ORDER BY study_date DESC, created_at DESC
            """,
            session["user_id"],
            selected_category,
        )
    else:
        logs = db.execute(
            """
            SELECT
                id,
                title,
                category,
                minutes,
                notes,
                study_date,
                created_at
            FROM study_logs
            WHERE user_id = ?
            ORDER BY study_date DESC, created_at DESC
            """,
            session["user_id"],
        )

    total_minutes = sum(log["minutes"] for log in logs)

    return render_template(
        "history.html",
        logs=logs,
        categories=CATEGORIES,
        selected_category=selected_category,
        total_minutes=total_minutes,
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    """新しいユーザーを登録する。"""

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        if not username:
            flash("ユーザー名を入力してください。", "danger")
            return render_template("register.html")

        if len(username) < 3:
            flash("ユーザー名は3文字以上にしてください。", "danger")
            return render_template("register.html")

        if not password:
            flash("パスワードを入力してください。", "danger")
            return render_template("register.html")

        if len(password) < 8:
            flash("パスワードは8文字以上にしてください。", "danger")
            return render_template("register.html")

        if password != confirmation:
            flash("確認用パスワードが一致していません。", "danger")
            return render_template("register.html")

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
            flash("そのユーザー名はすでに使われています。", "danger")
            return render_template("register.html")

        session.clear()
        session["user_id"] = user_id

        flash("ユーザー登録が完了しました。", "success")
        return redirect("/")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """ユーザーをログインさせる。"""

    session.clear()

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username:
            flash("ユーザー名を入力してください。", "danger")
            return render_template("login.html")

        if not password:
            flash("パスワードを入力してください。", "danger")
            return render_template("login.html")

        users = db.execute(
            """
            SELECT id, username, hash
            FROM users
            WHERE username = ?
            """,
            username,
        )

        if len(users) != 1:
            flash("ユーザー名またはパスワードが違います。", "danger")
            return render_template("login.html")

        user = users[0]

        if not check_password_hash(user["hash"], password):
            flash("ユーザー名またはパスワードが違います。", "danger")
            return render_template("login.html")

        session["user_id"] = user["id"]

        flash("ログインしました。", "success")
        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """ログアウトする。"""

    session.clear()
    return redirect("/login")
