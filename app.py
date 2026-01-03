from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db_connection

app = Flask(__name__)
app.secret_key = "travel_secret"


# ======================
# HOME
# ======================
@app.route("/")
def home():
    return render_template("index.html")


# ======================
# SIGNUP
# ======================
@app.route("/signup", methods=["POST"])
def signup():
    name = request.form["name"]
    email = request.form["email"]
    password = generate_password_hash(request.form["password"])

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE email=%s", (email,))
    if cursor.fetchone():
        cursor.close()
        conn.close()
        flash("Email already exists. Please login.", "error")
        return redirect(url_for("home"))

    cursor.execute(
        "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
        (name, email, password)
    )
    conn.commit()

    cursor.close()
    conn.close()

    flash("Your registration is complete. Thank you! Please login.", "success")
    return redirect(url_for("home"))


# ======================
# LOGIN
# ======================
@app.route("/login", methods=["POST"])
def login():
    email = request.form["email"]
    password = request.form["password"]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if user and check_password_hash(user["password"], password):
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        session["role"] = user["role"]
        flash("Login successful. Welcome!", "success")
        return redirect(url_for("dashboard"))

    flash("Invalid email or password", "error")
    return redirect(url_for("home"))


# ======================
# DASHBOARD
# ======================
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        flash("Please login first", "error")
        return redirect(url_for("home"))

    return render_template("dashboard.html")


# ======================
# LOGOUT
# ======================
@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully", "success")
    return redirect(url_for("home"))


# ======================
# PACKAGES
# ======================
@app.route("/packages")
def packages():
    if "user_id" not in session:
        flash("Please login first", "error")
        return redirect(url_for("home"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM packages")
    all_packages = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("packages.html", packages=all_packages)


# ======================
# BOOK PACKAGE
# ======================
@app.route("/book/<int:package_id>")
def book_package(package_id):
    if "user_id" not in session:
        flash("Please login to book a package", "error")
        return redirect(url_for("home"))

    user_id = session["user_id"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO bookings (user_id, package_id) VALUES (%s, %s)",
        (user_id, package_id)
    )

    conn.commit()
    cursor.close()
    conn.close()

    flash("Booking confirmed! 🎉", "success")
    return redirect(url_for("my_bookings"))


# ======================
# MY BOOKINGS  ✅ FIXED
# ======================
@app.route("/my-bookings")
def my_bookings():
    if "user_id" not in session:
        flash("Please login first", "error")
        return redirect(url_for("home"))

    user_id = session["user_id"]

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            b.id,
            b.booking_date,
            b.status,
            p.destination,
            p.description
        FROM bookings b
        JOIN packages p ON b.package_id = p.id
        WHERE b.user_id = %s
    """, (user_id,))

    bookings = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("my_bookings.html", bookings=bookings)


# ======================
# CANCEL BOOKING  ✅ FIXED
# ======================
@app.route("/cancel-booking/<int:booking_id>")
def cancel_booking(booking_id):
    if "user_id" not in session:
        flash("Please login first", "error")
        return redirect(url_for("home"))

    user_id = session["user_id"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE bookings SET status='Cancelled' WHERE id=%s AND user_id=%s",
        (booking_id, user_id)
    )

    conn.commit()
    cursor.close()
    conn.close()

    flash("Booking cancelled successfully", "success")
    return redirect(url_for("my_bookings"))
@app.route("/admin")
def admin_dashboard():
    if "user_id" not in session or session.get("role") != "admin":
        flash("Admin access only", "error")
        return redirect(url_for("dashboard"))

    return render_template("admin_dashboard.html")
@app.route("/admin/packages", methods=["GET", "POST"])
def admin_packages():
    if "user_id" not in session or session.get("role") != "admin":
        flash("Admin access only", "error")
        return redirect(url_for("dashboard"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # ADD PACKAGE
    if request.method == "POST":
        destination = request.form["destination"]
        price = request.form["price"]
        days = request.form["days"]
        description = request.form["description"]
        image = request.form["image"]

        cursor.execute("""
            INSERT INTO packages (destination, price, days, description, image)
            VALUES (%s, %s, %s, %s, %s)
        """, (destination, price, days, description, image))

        conn.commit()
        flash("Package added successfully", "success")

    # FETCH PACKAGES
    cursor.execute("SELECT * FROM packages")
    packages = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("admin_packages.html", packages=packages)

@app.route("/admin/delete-package/<int:package_id>")
def delete_package(package_id):
    if "user_id" not in session or session.get("role") != "admin":
        flash("Admin access only", "error")
        return redirect(url_for("dashboard"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM packages WHERE id=%s", (package_id,))
    conn.commit()

    cursor.close()
    conn.close()

    flash("Package deleted successfully", "success")
    return redirect(url_for("admin_packages"))




# ======================
# RUN APP
# ======================
if __name__ == "__main__":
    app.run(debug=True)
