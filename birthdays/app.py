from cs50 import SQL
from flask import Flask, redirect, render_template, request

app = Flask(__name__)

db = SQL("sqlite:///birthdays.db")


@app.after_request
def after_request(response):
    """Disable caching."""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # フォームから入力値を取得する
        name = request.form.get("name")
        month = request.form.get("month")
        day = request.form.get("day")

        # 未入力なら登録せずトップページへ戻る
        if not name or not month or not day:
            return redirect("/")

        # 月と日を整数へ変換する
        try:
            month = int(month)
            day = int(day)
        except ValueError:
            return redirect("/")

        # 月と日の範囲を確認する
        if month < 1 or month > 12:
            return redirect("/")

        if day < 1 or day > 31:
            return redirect("/")

        # データベースへ誕生日を保存する
        db.execute(
            """
            INSERT INTO birthdays (name, month, day)
            VALUES (?, ?, ?)
            """,
            name.strip(),
            month,
            day,
        )

        # POSTの再送信を防ぐため、GETでトップページを開き直す
        return redirect("/")

    # データベース内の誕生日を取得する
    birthdays = db.execute(
        """
        SELECT *
        FROM birthdays
        ORDER BY month, day, name
        """
    )

    # index.htmlへ誕生日の一覧を渡す
    return render_template("index.html", birthdays=birthdays)
