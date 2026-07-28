import bcrypt
from datetime import datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from db.database import users_collection

login_bp = Blueprint("login", __name__)


# --------------------------
# Login Route
# --------------------------

@login_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return render_template("login.html")

    # --------------------------
    # Retrieve Form Data
    # --------------------------

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    # --------------------------
    # Validate Input
    # --------------------------

    if not username or not password:
        flash("Username and password are required.", "danger")
        return redirect(url_for("login.login"))

    # --------------------------
    # Find User
    # --------------------------

    user = users_collection.find_one({"username": username})

    if not user:
        flash("Invalid username or password.", "danger")
        return redirect(url_for("login.login"))

    # --------------------------
    # Verify Password
    # --------------------------

    if not bcrypt.checkpw(
        password.encode("utf-8"),
        user["password_hash"]
    ):
        flash("Invalid username or password.", "danger")
        return redirect(url_for("login.login"))

    # --------------------------
    # Update Last Login
    # --------------------------

    users_collection.update_one(
        {"_id": user["_id"]},
        {
            "$set": {
                "last_login": datetime.utcnow()
            }
        }
    )

    # --------------------------
    # Create Session
    # --------------------------

    session.clear()

    session["user_id"] = str(user["_id"])
    session["username"] = user["username"]
    session["first_name"] = user["first_name"]
    session["last_name"] = user["last_name"]
    session["logged_in"] = True

    flash(
        f"Welcome back, {user['first_name']}!",
        "success"
    )

    # --------------------------
    # Redirect
    # --------------------------

    return redirect(url_for("index.index"))