from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_connection
from dotenv import load_dotenv
import psycopg2
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask import session, flash


load_dotenv()

app = Flask(__name__)
app.secret_key = "super_secret_key_change_this"
app.secret_key = "secret-key"
def get_db_connection():
    return psycopg2.connect(
        host="localhost",
        database="gallery_db",
        user="postgres",
        password="402222137"
    )

def fa_to_en_digits(s):
    if not s:
        return s
    fa = "۰۱۲۳۴۵۶۷۸۹"
    en = "0123456789"
    for f, e in zip(fa, en):
        s = s.replace(f, e)
    return s

@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/")
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    conn = get_connection()
    cur = conn.cursor()

    # کل آثار
    cur.execute("SELECT COUNT(*) FROM artwork")
    total_artworks = cur.fetchone()[0]

    # آثار قابل فروش
    cur.execute("SELECT COUNT(*) FROM artwork WHERE status = 'For Sale'")
    available_artworks = cur.fetchone()[0]

    # آثار فروخته شده
    cur.execute("SELECT COUNT(*) FROM artwork WHERE status = 'Sold'")
    sold_artworks = cur.fetchone()[0]

    # تعداد آرتیست‌ها
    cur.execute("SELECT COUNT(*) FROM artist")
    total_artists = cur.fetchone()[0]

    # تعداد مشتریان
    cur.execute("SELECT COUNT(*) FROM client")
    total_customers = cur.fetchone()[0]

    #تعداد کارمندان
    cur.execute("SELECT COUNT(*) FROM gallery_staff")
    total_staff = cur.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        total_artworks=total_artworks,
        available_artworks=available_artworks,
        sold_artworks=sold_artworks,
        total_artists=total_artists,
        total_customers=total_customers,
        total_staff=total_staff 
    )

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()

        # چک کنیم قبلاً ثبت نشده باشه
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cur.fetchone():
            flash("این ایمیل قبلاً ثبت شده.")
            conn.close()
            return redirect("/register")

        password_hash = generate_password_hash(password)

        cur.execute(
            "INSERT INTO users (email, password_hash) VALUES (%s, %s)",
            (email, password_hash)
        )
        conn.commit()
        conn.close()

        flash("ثبت‌نام موفقیت‌آمیز بود. حالا لاگین کن.")
        return redirect("/login")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT id, email, password_hash FROM users WHERE email=%s", (email,))
        user = cur.fetchone()

        conn.close()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            return redirect(url_for("dashboard"))
        else:
            flash("ایمیل یا رمز اشتباه است")

    return render_template("login.html")
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


@app.route("/artists")
def artists():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT artistID, name, lastname, artistic_name, email, phone
        FROM artist
        ORDER BY artistID
    """)
    artists = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("artists.html", artists=artists)

@app.route("/artists/add", methods=["GET", "POST"])
def add_artist():
    conn = get_connection()
    cur = conn.cursor()

    if request.method == "POST":
        d = request.form

        artist_id = int(fa_to_en_digits(d["artistID"]))

        cur.execute("""
            INSERT INTO artist (artistID, name, lastname, artistic_name)
            VALUES (%s, %s, %s, %s)
        """, (
            artist_id,
            d["name"],
            d["lastname"],
            d["artistic_name"]
        ))

        conn.commit()
        conn.close()
        return redirect(url_for("artists"))

    conn.close()
    return render_template("add_artist.html")


@app.route("/artworks")
def artworks():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT artwork.artwork_ID, artwork.title, artwork.price,
            artwork.status, artwork.level, artwork.sold_at,
            artist.name, artist.lastname
        FROM artwork
        JOIN artist ON artwork.artistID = artist.artistID
    """)

    artworks = cur.fetchall()
    conn.close()
    return render_template("artworks.html", artworks=artworks)


@app.route("/artworks/add", methods=["GET", "POST"])
def add_artwork():
    conn = get_connection()
    cur = conn.cursor()

    if request.method == "POST":
        d = request.form

        artwork_id = int(fa_to_en_digits(d["artwork_ID"]))
        artist_id = int(fa_to_en_digits(d["artistID"]))
        artwork_price = int(fa_to_en_digits(d["price"]))

        cur.execute("""
            INSERT INTO artwork
            (artwork_ID, title, artistID, price, status)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            artwork_id,
            d["title"],
            artist_id,
            artwork_price,
            d["status"]
        ))

        conn.commit()
        conn.close()
        return redirect(url_for("artworks"))

    cur.execute("SELECT artistID, name, lastname FROM artist")
    artists = cur.fetchall()
    conn.close()
    return render_template("add_artwork.html", artists=artists)

@app.route("/buy/<int:artwork_id>", methods=["POST"])
def buy_artwork(artwork_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        UPDATE artwork
        SET status = 'Sold'
        WHERE artwork_ID = %s
          AND status = 'For Sale'
    """, (artwork_id,))

    conn.commit()
    conn.close()

    flash("اثر با موفقیت خریداری شد 🎉")
    return redirect(url_for("artworks"))


@app.route("/search")
def search_artworks():
    q = request.args.get("q", "")
    if not q:
        return render_template("search_artworks.html", results=[])
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT artwork_ID, title, price, status
        FROM artwork
        WHERE title ILIKE %s
    """, (f"%{q}%",))
    results = cur.fetchall()
    conn.close()
    return render_template("search_artworks.html", results=results)


@app.route("/customers")
def customers():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT client_id, name, lastname, email, phone, customer_level
        FROM client
        ORDER BY client_id;
    """)

    customers = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("customers.html", customers=customers)

@app.route("/staff")
def staff():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT staff_id, name, lastname, phone, position, hire_date
        FROM gallery_staff
        ORDER BY staff_id
    """)

    staff_list = cur.fetchall()
    conn.close()

    return render_template("staff.html", staff=staff_list)

@app.route("/staff/add", methods=["GET", "POST"])
def add_staff():
    conn = get_connection()
    cur = conn.cursor()

    if request.method == "POST":
        d = request.form

        staff_id = int(d["staff_ID"])
        phone = int(d["phone"])

        cur.execute("""
            INSERT INTO gallery_staff
            (staff_ID, name, lastname, phone, position, hire_date, birth_date, national_ID)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            staff_id,
            d["name"],
            d["lastname"],
            phone,
            d["position"],
            d["hire_date"],
            d["birth_date"],
            d["national_ID"]
        ))

        conn.commit()
        conn.close()
        return redirect(url_for("staff"))

    conn.close()
    return render_template("add_staff.html")

@app.route("/customers/add", methods=["GET", "POST"])
def add_customer():
    if request.method == "POST":
        name = request.form["name"]
        lastname = request.form["lastname"]
        email = request.form["email"]
        phone = request.form["phone"]
        client_id = request.form["client_id"]
        address = request.form["address"]
        postal_code = request.form["postal_code"]
        history = request.form["history_of_purchases"]
        customer_level = request.form["customer_level"]

        conn = get_connection()
        cur = conn.cursor()

        try:
            cur.execute("""
                INSERT INTO client
                (client_ID, name, lastname, email, phone, address, postal_code, history_of_purchases, customer_level)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                client_id,
                name,
                lastname,
                email,
                phone,
                address,
                postal_code,
                history,
                customer_level
            ))

            conn.commit()
            flash("مشتری با موفقیت افزوده شد", "success")
            return redirect(url_for("customers"))

        except psycopg2.IntegrityError:
            conn.rollback()
            flash("مشتری با این آیدی موجود هست، لطفا آیدی دیگری انتخاب کنید", "error")

        except Exception as e:
            conn.rollback()
            flash("مشکلی ایجا شده، مجدد تلاش کنید", "error")

        finally:
            cur.close()
            conn.close()

    return render_template("add_customer.html")

@app.route("/customers/delete/<int:client_id>", methods=["POST"])
def delete_customer(client_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM client WHERE client_ID = %s", (client_id,))

    conn.commit()
    conn.close()

    flash("مشتری با موفقیت حذف شد")
    return redirect(url_for("customers"))

@app.route("/artworks/sell/<int:artwork_id>", methods=["GET", "POST"])
def sell_artwork(artwork_id):
    conn = get_connection()
    cur = conn.cursor()

    if request.method == "POST":
        client_id = request.form["client_ID"]

        cur.execute("""
            UPDATE artwork
            SET status = 'Sold',
                client_ID = %s
            WHERE artwork_ID = %s
        """, (client_id, artwork_id))

        conn.commit()
        conn.close()
        flash("اثر با موفقیت فروخته شد ✅")
        return redirect(url_for("artworks"))

    # دریافت اطلاعات اثر
    cur.execute("SELECT artwork_ID, title FROM artwork WHERE artwork_ID=%s", (artwork_id,))
    artwork = cur.fetchone()

    # دریافت مشتری‌ها
    cur.execute("SELECT client_ID, name, lastname FROM client")
    clients = cur.fetchall()

    conn.close()
    return render_template(
        "sell_artwork.html",
        artwork=artwork,
        clients=clients
    )

if __name__ == "__main__":
    app.run(debug=True)
