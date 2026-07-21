from functools import wraps

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)

# HTMLを変更したとき、自動で再読み込みする
app.config["TEMPLATES_AUTO_RELOAD"] = True

# セッション情報をサーバー側へ保存する
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# SQLiteへ接続する
db = SQL("sqlite:///devlog.db")


@app.after_request
def after_request(response):
    """ブラウザのキャッシュを無効にする。"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


def login_required(view_function):
    """ログインしているユーザーだけがページを開けるようにする。"""

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")

        return view_function(*args, **kwargs)

    return wrapped_view


@app.route("/")
@login_required
def index():
    """ダッシュボードを表示する。"""

    users = db.execute(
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

    return render_template(
        "index.html",
        username=users[0]["username"],
        log_count=summary["log_count"],
        total_minutes=summary["total_minutes"],
        active_goals=active_goals,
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
