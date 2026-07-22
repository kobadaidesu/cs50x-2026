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


def format_duration(minutes):
    """分を「2時間30分」の形式へ変換する。"""

    total_minutes = int(minutes or 0)
    hours, remaining_minutes = divmod(total_minutes, 60)

    if hours and remaining_minutes:
        return f"{hours}時間{remaining_minutes}分"

    if hours:
        return f"{hours}時間"

    return f"{remaining_minutes}分"


app.jinja_env.filters["duration"] = format_duration


@app.after_request
def after_request(response):
    """ブラウザのキャッシュを無効にする。"""

    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"

    return response


def login_required(view_function):
    """ログイン済みユーザーだけがページを開けるようにする。"""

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
    """YYYY-MM-DD形式の実在する日付か確認する。"""

    try:
        datetime.strptime(value, "%Y-%m-%d")
    except (TypeError, ValueError):
        return False

    return True


def get_study_log(log_id):
    """ログイン中のユーザーが所有する学習記録を取得する。"""

    logs = db.execute(
        """
        SELECT
            id,
            title,
            category,
            minutes,
            notes,
            study_date
        FROM study_logs
        WHERE id = ?
          AND user_id = ?
        """,
        log_id,
        session["user_id"],
    )

    if len(logs) != 1:
        return None

    return logs[0]


def get_goal(goal_id):
    """ログイン中のユーザーが所有する目標を取得する。"""

    goals = db.execute(
        """
        SELECT
            id,
            title,
            target_minutes,
            deadline,
            is_completed,
            created_at
        FROM goals
        WHERE id = ?
          AND user_id = ?
        """,
        goal_id,
        session["user_id"],
    )

    if len(goals) != 1:
        return None

    return goals[0]


@app.route("/")
@login_required
def index():
    """学習状況をまとめたダッシュボードを表示する。"""

    users = db.execute(
        """
        SELECT username
        FROM users
        WHERE id = ?
        """,
        session["user_id"],
    )

    if len(users) != 1:
        session.clear()
        return redirect("/login")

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
        ORDER BY total_minutes DESC, category
        """,
        session["user_id"],
    )

    return render_template(
        "index.html",
        username=users[0]["username"],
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

    today = datetime.now().strftime("%Y-%m-%d")

    form_data = {
        "title": "",
        "category": "",
        "minutes": "",
        "study_date": today,
        "notes": "",
    }

    if request.method == "POST":
        form_data = {
            "title": request.form.get("title", "").strip(),
            "category": request.form.get("category", "").strip(),
            "minutes": request.form.get("minutes", "").strip(),
            "study_date": request.form.get("study_date", "").strip(),
            "notes": request.form.get("notes", "").strip(),
        }

        minutes = positive_integer(form_data["minutes"])

        if not form_data["title"]:
            flash("学習タイトルを入力してください。", "danger")
        elif len(form_data["title"]) > 100:
            flash("タイトルは100文字以内にしてください。", "danger")
        elif form_data["category"] not in CATEGORIES:
            flash("正しいカテゴリを選択してください。", "danger")
        elif minutes is None:
            flash("学習時間は正の整数で入力してください。", "danger")
        elif minutes > 1440:
            flash("学習時間は1440分以内にしてください。", "danger")
        elif not valid_date(form_data["study_date"]):
            flash("正しい学習日を入力してください。", "danger")
        elif len(form_data["notes"]) > 1000:
            flash("メモは1000文字以内にしてください。", "danger")
        else:
            db.execute(
                """
                INSERT INTO study_logs
                    (
                        user_id,
                        title,
                        category,
                        minutes,
                        notes,
                        study_date
                    )
                VALUES
                    (?, ?, ?, ?, ?, ?)
                """,
                session["user_id"],
                form_data["title"],
                form_data["category"],
                minutes,
                form_data["notes"] or None,
                form_data["study_date"],
            )

            flash("学習記録を追加しました。", "success")
            return redirect("/history")

    return render_template(
        "form.html",
        categories=CATEGORIES,
        form_data=form_data,
    )


@app.route("/history")
@login_required
def history():
    """学習記録を一覧表示する。"""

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


@app.route("/edit/<int:log_id>", methods=["GET", "POST"])
@login_required
def edit(log_id):
    """既存の学習記録を編集する。"""

    log = get_study_log(log_id)

    if log is None:
        flash("指定された学習記録が見つかりません。", "danger")
        return redirect("/history")

    if request.method == "POST":
        submitted_log = {
            "id": log_id,
            "title": request.form.get("title", "").strip(),
            "category": request.form.get("category", "").strip(),
            "minutes": request.form.get("minutes", "").strip(),
            "study_date": request.form.get("study_date", "").strip(),
            "notes": request.form.get("notes", "").strip(),
        }

        minutes = positive_integer(submitted_log["minutes"])

        if not submitted_log["title"]:
            flash("学習タイトルを入力してください。", "danger")
        elif len(submitted_log["title"]) > 100:
            flash("タイトルは100文字以内にしてください。", "danger")
        elif submitted_log["category"] not in CATEGORIES:
            flash("正しいカテゴリを選択してください。", "danger")
        elif minutes is None:
            flash("学習時間は正の整数で入力してください。", "danger")
        elif minutes > 1440:
            flash("学習時間は1440分以内にしてください。", "danger")
        elif not valid_date(submitted_log["study_date"]):
            flash("正しい学習日を入力してください。", "danger")
        elif len(submitted_log["notes"]) > 1000:
            flash("メモは1000文字以内にしてください。", "danger")
        else:
            db.execute(
                """
                UPDATE study_logs
                SET
                    title = ?,
                    category = ?,
                    minutes = ?,
                    notes = ?,
                    study_date = ?
                WHERE id = ?
                  AND user_id = ?
                """,
                submitted_log["title"],
                submitted_log["category"],
                minutes,
                submitted_log["notes"] or None,
                submitted_log["study_date"],
                log_id,
                session["user_id"],
            )

            flash("学習記録を更新しました。", "success")
            return redirect("/history")

        log = submitted_log

    return render_template(
        "form.html",
        log=log,
        categories=CATEGORIES,
    )


@app.route("/delete/<int:log_id>", methods=["POST"])
@login_required
def delete(log_id):
    """学習記録を削除する。"""

    log = get_study_log(log_id)

    if log is None:
        flash("指定された学習記録が見つかりません。", "danger")
        return redirect("/history")

    db.execute(
        """
        DELETE FROM study_logs
        WHERE id = ?
          AND user_id = ?
        """,
        log_id,
        session["user_id"],
    )

    flash("学習記録を削除しました。", "success")
    return redirect("/history")


@app.route("/goals", methods=["GET", "POST"])
@login_required
def goals():
    """学習目標の追加と一覧表示を行う。"""

    today = datetime.now().strftime("%Y-%m-%d")

    form_data = {
        "title": "",
        "target_minutes": "",
        "deadline": "",
    }

    if request.method == "POST":
        form_data = {
            "title": request.form.get("title", "").strip(),
            "target_minutes": request.form.get(
                "target_minutes",
                "",
            ).strip(),
            "deadline": request.form.get("deadline", "").strip(),
        }

        target_minutes = positive_integer(form_data["target_minutes"])

        if not form_data["title"]:
            flash("目標タイトルを入力してください。", "danger")
        elif len(form_data["title"]) > 100:
            flash("目標タイトルは100文字以内にしてください。", "danger")
        elif target_minutes is None:
            flash("目標時間は正の整数で入力してください。", "danger")
        elif target_minutes > 100000:
            flash("目標時間が大きすぎます。", "danger")
        elif form_data["deadline"] and not valid_date(form_data["deadline"]):
            flash("正しい期限を入力してください。", "danger")
        else:
            db.execute(
                """
                INSERT INTO goals
                    (
                        user_id,
                        title,
                        target_minutes,
                        deadline
                    )
                VALUES
                    (?, ?, ?, ?)
                """,
                session["user_id"],
                form_data["title"],
                target_minutes,
                form_data["deadline"] or None,
            )

            flash("学習目標を追加しました。", "success")
            return redirect("/goals")

    user_goals = db.execute(
        """
        SELECT
            id,
            title,
            target_minutes,
            deadline,
            is_completed,
            created_at
        FROM goals
        WHERE user_id = ?
        ORDER BY
            is_completed ASC,
            CASE
                WHEN deadline IS NULL THEN 1
                ELSE 0
            END,
            deadline ASC,
            created_at DESC
        """,
        session["user_id"],
    )

    completed_count = sum(
        1 for goal in user_goals if goal["is_completed"] == 1
    )

    return render_template(
        "goals.html",
        goals=user_goals,
        completed_count=completed_count,
        form_data=form_data,
        today=today,
    )


@app.route("/goals/<int:goal_id>/toggle", methods=["POST"])
@login_required
def toggle_goal(goal_id):
    """目標の完了・未完了状態を切り替える。"""

    goal = get_goal(goal_id)

    if goal is None:
        flash("指定された目標が見つかりません。", "danger")
        return redirect("/goals")

    new_status = 0 if goal["is_completed"] else 1

    db.execute(
        """
        UPDATE goals
        SET is_completed = ?
        WHERE id = ?
          AND user_id = ?
        """,
        new_status,
        goal_id,
        session["user_id"],
    )

    if new_status == 1:
        flash("目標を完了にしました。", "success")
    else:
        flash("目標を未完了に戻しました。", "success")

    return redirect("/goals")


@app.route("/goals/<int:goal_id>/delete", methods=["POST"])
@login_required
def delete_goal(goal_id):
    """学習目標を削除する。"""

    goal = get_goal(goal_id)

    if goal is None:
        flash("指定された目標が見つかりません。", "danger")
        return redirect("/goals")

    db.execute(
        """
        DELETE FROM goals
        WHERE id = ?
          AND user_id = ?
        """,
        goal_id,
        session["user_id"],
    )

    flash("学習目標を削除しました。", "success")
    return redirect("/goals")


@app.route("/register", methods=["GET", "POST"])
def register():
    """新しいユーザーを登録する。"""

    if session.get("user_id") is not None:
        return redirect("/")

    form_data = {
        "username": "",
    }

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        form_data["username"] = username

        if not username:
            flash("ユーザー名を入力してください。", "danger")
        elif len(username) < 3:
            flash("ユーザー名は3文字以上にしてください。", "danger")
        elif len(username) > 30:
            flash("ユーザー名は30文字以内にしてください。", "danger")
        elif not password:
            flash("パスワードを入力してください。", "danger")
        elif len(password) < 8:
            flash("パスワードは8文字以上にしてください。", "danger")
        elif password != confirmation:
            flash("確認用パスワードが一致していません。", "danger")
        else:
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
                flash(
                    "そのユーザー名はすでに使われています。",
                    "danger",
                )
            else:
                session.clear()
                session["user_id"] = user_id

                flash("ユーザー登録が完了しました。", "success")
                return redirect("/")

    return render_template(
        "register.html",
        form_data=form_data,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    """ユーザーをログインさせる。"""

    if session.get("user_id") is not None:
        return redirect("/")

    form_data = {
        "username": "",
    }

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        form_data["username"] = username

        if not username:
            flash("ユーザー名を入力してください。", "danger")
        elif not password:
            flash("パスワードを入力してください。", "danger")
        else:
            users = db.execute(
                """
                SELECT id, username, hash
                FROM users
                WHERE username = ?
                """,
                username,
            )

            if (
                len(users) != 1
                or not check_password_hash(users[0]["hash"], password)
            ):
                flash(
                    "ユーザー名またはパスワードが違います。",
                    "danger",
                )
            else:
                session.clear()
                session["user_id"] = users[0]["id"]

                flash("ログインしました。", "success")
                return redirect("/")

    return render_template(
        "login.html",
        form_data=form_data,
    )


@app.route("/logout")
def logout():
    """ログアウトする。"""

    session.clear()
    return redirect("/login")
