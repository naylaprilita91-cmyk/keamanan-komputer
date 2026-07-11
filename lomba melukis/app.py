from flask import Flask, render_template, request, redirect, flash
from flask_wtf.csrf import CSRFProtect
from flask_bcrypt import Bcrypt
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from markupsafe import escape

import sqlite3
import logging
import re

app = Flask(__name__)

# ======================================================
# SECRET KEY
# ======================================================

app.config["SECRET_KEY"] = "LombaMelukis2026"

# ======================================================
# SESSION SECURITY
# ======================================================

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=False,      # Ubah True jika menggunakan HTTPS
    SESSION_COOKIE_SAMESITE="Lax"
)

# ======================================================
# CSRF
# ======================================================

csrf = CSRFProtect(app)

# ======================================================
# PASSWORD HASH
# ======================================================

bcrypt = Bcrypt(app)

# ======================================================
# RATE LIMIT
# ======================================================

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["50 per hour"]
)

# ======================================================
# LOGGING
# ======================================================

logging.basicConfig(
    filename="activity.log",
    level=logging.INFO,
    format="%(asctime)s %(message)s"
)

# ======================================================
# DATABASE
# ======================================================

def init_db():

    conn = sqlite3.connect("data.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS peserta(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        nama TEXT NOT NULL,

        email TEXT UNIQUE NOT NULL,

        password TEXT NOT NULL

    )
    """)

    conn.commit()
    conn.close()

init_db()

# ======================================================
# SECURITY HEADERS
# ======================================================

@app.after_request
def security_headers(response):

    response.headers["X-Frame-Options"] = "DENY"

    response.headers["X-Content-Type-Options"] = "nosniff"

    response.headers["Referrer-Policy"] = "strict-origin"

    response.headers["Content-Security-Policy"] = "default-src 'self'"

    return response

# ======================================================
# HOME
# ======================================================

@app.route("/")
def home():

    return render_template("index.html")

# ======================================================
# DAFTAR
# ======================================================

@app.route("/daftar", methods=["GET","POST"])
@limiter.limit("5 per minute")
def daftar():

    if request.method == "POST":

        nama = escape(request.form["nama"].strip())

        email = escape(request.form["email"].strip())

        password = request.form["password"]

        # -----------------------------
        # Validasi Nama
        # -----------------------------

        if len(nama) < 3:

            flash("Nama minimal 3 karakter")

            return redirect("/daftar")

        if len(nama) > 50:

            flash("Nama terlalu panjang")

            return redirect("/daftar")

        # -----------------------------
        # Validasi Email
        # -----------------------------

        pola_email = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'

        if not re.match(pola_email,email):

            flash("Email tidak valid")

            return redirect("/daftar")

        # -----------------------------
        # Validasi Password
        # -----------------------------

        password_regex = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$'

        if not re.match(password_regex,password):

            flash("Password minimal 8 karakter, huruf besar, kecil, angka dan simbol")

            return redirect("/daftar")

        # -----------------------------
        # Hash Password
        # -----------------------------

        password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

        conn = sqlite3.connect("data.db")

        c = conn.cursor()

        try:

            c.execute("""

            INSERT INTO peserta

            (nama,email,password)

            VALUES(?,?,?)

            """,(nama,email,password_hash))

            conn.commit()

            logging.info(f"{email} berhasil mendaftar")

            return redirect("/sukses")

        except sqlite3.IntegrityError:

            flash("Email sudah digunakan")

            logging.warning(f"Email ganda : {email}")

            return redirect("/daftar")

        except Exception as e:

            logging.error(str(e))

            flash("Terjadi kesalahan.")

            return redirect("/daftar")

        finally:

            conn.close()

    return render_template("daftar.html")

# ======================================================
# SUKSES
# ======================================================

@app.route("/sukses")
def sukses():

    return render_template("sukses.html")

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )