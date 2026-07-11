from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Membuat database
def init_db():
    conn = sqlite3.connect("data.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS peserta(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT,
        email TEXT,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/daftar", methods=["GET", "POST"])
def daftar():

    if request.method == "POST":

        nama = request.form["nama"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("data.db")
        c = conn.cursor()

        # Menyimpan data apa adanya
        c.execute("""
        INSERT INTO peserta(nama,email,password)
        VALUES(?,?,?)
        """, (nama, email, password))

        conn.commit()
        conn.close()

        return redirect("/sukses")

    return render_template("daftar.html")


@app.route("/sukses")
def sukses():
    return render_template("sukses.html")


if __name__ == "__main__":
    app.run(debug=True)