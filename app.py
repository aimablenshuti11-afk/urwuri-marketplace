import json
import os
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

import requests
from email.message import EmailMessage
import smtplib
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "urwuri.db"

LANGS = {"rw": "Kinyarwanda", "en": "English"}
TRANSLATIONS = {
    "rw": {
        "nav.home": "Ahabanza",
        "nav.register": "Kwiyandikisha",
        "nav.market": "Isoko",
        "nav.buyer": "Gusaba ibihingwa",
        "nav.how": "Uko bigenda",
        "nav.contact": "Tuvugane",
        "nav.admin": "Admin",
        "nav.farmer_account": "Konti y'umuhinzi",
        "nav.buyer_account": "Konti y'umuguzi",
        "nav.messages": "Ubutumwa",
        "nav.sell_produce": "Gurisha ibihingwa",
        "nav.browse_market": "Reba isoko",
        "footer.quick": "Ibihuta",
        "footer.contact": "Itumanaho",
        "footer.rights": "Bya byose birahari.",
        "lang.switch": "EN",
        "lang.switch.label": "English",
        "lang.switch.to": "en",
        "home.eyebrow": "Ubuhinzi buvuye ku isoko mu Rwanda",
        "home.title": "Ihuza abahinzi n'abaguzi mu Rwanda.",
        "home.lead": "URWURI ni urubuga rw'ubucuruzi bw'ibihingwa mu Rwanda rufasha abahinzi kugurisha ibihingwa byabo ku biciro byiza, abaguzi bakabona imboga, ibitoki, ibishyimbo n'ibindi bihingwa byumye, byiza kandi byavuye mu Rwanda.",
        "home.cta.primary": "Gurisha ibihingwa",
        "home.cta.secondary": "Reba isoko",
        "home.stat1": "Ibiciro bikwiriye",
        "home.stat2": "Ubucuruzi butaziguye",
        "home.stat3": "Mobile Money",
        "home.stat1.label": "abahinzi n'abaguzi",
        "home.stat2.label": "nta nyabanga hagati",
        "home.stat3.label": "kwishyura byoroshye",
        "home.feature1": "Gufasha abahinzi bato",
        "home.feature2": "Gukura abacuruzi hagati",
        "home.feature3": "Guterura isoko",
        "home.feature1.desc": "Duha abahinzi uburenganzira bwo kugaragara, kubona isoko, no guhuza ibicuruzwa byabo n'abaguzi bakoresha ikoranabuhanga ryoroshye.",
        "home.feature2.desc": "Mu gukuraho abacuruzi benshi hagati, agaciro kenshi kagera ku bahinzi, abaguzi bakabona ibiciro byiza kandi bakabona ibihingwa by'ukuri.",
        "home.feature3.desc": "Abahinzi bashobora gushyira ibihingwa mu isoko vuba, abaguzi bakabona ibihingwa by'imirimo yo mu Rwanda.",
        "home.section.title": "Isoko ry'ubuhinzi rifite agaciro. Amafaranga menshi. Ubuhinzi bushingiye ku bwizerwe.",
        "home.who": "Abashobora kwiyandikisha",
        "home.who.title": "Fungura ku bahinzi, amashyirahamwe, n'amatsinda y'ubuhinzi",
        "home.notice": "Icyitonderwa",
        "home.market": "Isoko",
        "home.market.title": "Ibihingwa bishya by'abahinzi bemewe mu Rwanda",
        "home.ready": "Witeguye kujya mu isoko?",
        "home.ready.title": "Shyira ibihingwa byawe cyangwa usabe ibicuruzwa byinshi uyu munsi.",
        "home.c2a.farmer": "Kwiyandikisha nk'umuhinzi",
        "home.c2a.buyer": "Gusaba ibicuruzwa",
        "market.hero": "Ibihingwa byumye, byemewe, byavuye mu Rwanda.",
        "market.search": "Shakisha ibihingwa, akarere cyangwa umuhinzi",
        "market.sell": "Gurisha ibihingwa byanjye",
        "market.district": "Akarere",
        "market.farmer": "Umuhi",
        "market.contact": "Itumanaho",
        "market.details": "Reba ibisobanuro",
        "page.landing": "Ahabanza",
    },
    "en": {
        "nav.home": "Home",
        "nav.register": "Register",
        "nav.market": "Marketplace",
        "nav.buyer": "Buyer request",
        "nav.how": "How it works",
        "nav.contact": "Contact",
        "nav.admin": "Admin",
        "nav.farmer_account": "Farmer Account",
        "nav.buyer_account": "Buyer Account",
        "nav.messages": "Messages",
        "nav.sell_produce": "Sell produce",
        "nav.browse_market": "Browse market",
        "footer.quick": "Quick links",
        "footer.contact": "Contact",
        "footer.rights": "All rights reserved.",
        "lang.switch": "RW",
        "lang.switch.label": "Kinyarwanda",
        "lang.switch.to": "rw",
        "home.eyebrow": "Farm-to-market Rwanda",
        "home.title": "Connecting farmers and buyers across Rwanda.",
        "home.lead": "URWURI is a Rwanda produce marketplace that helps farmers sell quality crops at fair prices while buyers discover fresh vegetables, fruits, beans, and other authentic produce from Rwanda.",
        "home.cta.primary": "Sell produce",
        "home.cta.secondary": "Browse market",
        "home.stat1": "Fair prices",
        "home.stat2": "Direct trade",
        "home.stat3": "Mobile Money",
        "home.stat1.label": "farmers and buyers",
        "home.stat2.label": "no middlemen",
        "home.stat3.label": "easy payment",
        "home.feature1": "Support smallholder farmers",
        "home.feature2": "Reduce middlemen",
        "home.feature3": "Expand market reach",
        "home.feature1.desc": "We give farmers visibility, access to market opportunities, and a direct link to buyers through an easy digital platform.",
        "home.feature2.desc": "By removing extra traders, more value reaches farmers and buyers get fair prices on authentic produce.",
        "home.feature3.desc": "Farmers can list fresh products quickly and buyers can discover quality produce from Rwanda.",
        "home.section.title": "A stronger marketplace. Better incomes. Trusted agriculture.",
        "home.who": "Who can register",
        "home.who.title": "Open to farmers, cooperatives, and agricultural groups",
        "home.notice": "Important notice",
        "home.market": "Marketplace",
        "home.market.title": "Fresh produce from verified farmers across Rwanda",
        "home.ready": "Ready to join the market?",
        "home.ready.title": "List your produce or request a bulk order today.",
        "home.c2a.farmer": "Register as a farmer",
        "home.c2a.buyer": "Request produce",
        "market.hero": "Fresh, verified produce from Rwanda.",
        "market.search": "Search produce, district or farmer",
        "market.sell": "Sell my produce",
        "market.district": "District",
        "market.farmer": "Farmer",
        "market.contact": "Contact",
        "market.details": "View details",
        "page.landing": "Home",
    },
}

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "urwuri-dev-secret")
app.config["ADMIN_USERNAME"] = os.getenv("ADMIN_USERNAME", "urwuri").strip()
app.config["ADMIN_PASSWORD_HASH"] = os.getenv(
    "ADMIN_PASSWORD_HASH",
    generate_password_hash("urwuri-admin"),
).strip()
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)
app.config["SESSION_COOKIE_AGE"] = 1800
app.config["SESSION_REFRESH_EACH_REQUEST"] = True
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False


@app.context_processor
def inject_language():
    lang = request.args.get("lang", request.cookies.get("lang", "rw"))
    if lang not in LANGS:
        lang = "rw"
    def t(key):
        return TRANSLATIONS.get(lang, TRANSLATIONS["rw"]).get(key, key)
    return {"lang": lang, "t": t, "langs": LANGS}


@app.after_request
def set_lang_cookie(response):
    lang = request.args.get("lang", request.cookies.get("lang", "rw"))
    if lang not in LANGS:
        lang = "rw"
    response.set_cookie("lang", lang, max_age=60 * 60 * 24 * 30, samesite="Lax")
    return response


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            phone_number TEXT,
            district TEXT,
            sector TEXT,
            farm_name TEXT,
            profile_picture TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL,
            payload TEXT NOT NULL,
            created_at TEXT NOT NULL,
            user_id INTEGER,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT NOT NULL,
            price TEXT NOT NULL,
            district TEXT NOT NULL,
            farmer TEXT NOT NULL,
            phone TEXT NOT NULL,
            image TEXT NOT NULL,
            description TEXT,
            quantity TEXT,
            category TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS view_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            farmer_id INTEGER NOT NULL,
            product_id INTEGER,
            viewer_id INTEGER,
            viewer_name TEXT,
            viewer_role TEXT DEFAULT 'guest',
            created_at TEXT NOT NULL,
            FOREIGN KEY(farmer_id) REFERENCES users(id),
            FOREIGN KEY(product_id) REFERENCES products(id),
            FOREIGN KEY(viewer_id) REFERENCES users(id)
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            sender_role TEXT NOT NULL,
            receiver_id INTEGER NOT NULL,
            receiver_role TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    user_columns = [row[1] for row in conn.execute("PRAGMA table_info(users)").fetchall()]
    if "profile_picture" not in user_columns:
        conn.execute("ALTER TABLE users ADD COLUMN profile_picture TEXT")
    if "role" not in user_columns:
        conn.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'farmer'")

    columns = [row[1] for row in conn.execute("PRAGMA table_info(entries)").fetchall()]
    if "user_id" not in columns:
        conn.execute("ALTER TABLE entries ADD COLUMN user_id INTEGER")

    product_columns = [row[1] for row in conn.execute("PRAGMA table_info(products)").fetchall()]
    for column_name in ["user_id", "description", "quantity", "category", "created_at"]:
        if column_name not in product_columns:
            conn.execute(f"ALTER TABLE products ADD COLUMN {column_name} TEXT")

    conn.execute(
        "UPDATE products SET created_at = ? WHERE created_at IS NULL",
        (datetime.now(timezone.utc).isoformat(),),
    )

    existing = conn.execute("SELECT COUNT(*) AS count FROM products").fetchone()["count"]
    if existing == 0:
        seed_products = [
            ("Maize", "RWF 600/kg", "Karongi", "Jean de Dieu", "+250 788 123 456", "https://images.unsplash.com/photo-1542838132-92c53300491e?auto=format&fit=crop&w=800&q=80"),
            ("Vegetables", "RWF 1,200/bundle", "Bwishyura", "Aline Mukamana", "+250 783 445 566", "https://images.unsplash.com/photo-1518843875459-f738682238a6?auto=format&fit=crop&w=800&q=80"),
            ("Bananas", "RWF 800/hand", "Nyamasheke", "Emmanuel Ndayisenga", "+250 788 778 899", "https://images.unsplash.com/photo-1615485290382-441e4d049cb5?auto=format&fit=crop&w=800&q=80"),
            ("Potatoes", "RWF 700/kg", "Musanze", "Mutesa Eric", "+250 782 223 344", "https://images.unsplash.com/photo-1560493676-04071c5f467b?auto=format&fit=crop&w=800&q=80"),
            ("Fruits", "RWF 2,500/crate", "Rubavu", "Solange Uwase", "+250 790 110 022", "https://images.unsplash.com/photo-1464226184884-fa52ac7d9b24?auto=format&fit=crop&w=800&q=80"),
            ("Beans", "RWF 950/kg", "Gicumbi", "Jean Bosco", "+250 785 667 788", "https://images.unsplash.com/photo-1471193945509-9ad0617afabf?auto=format&fit=crop&w=800&q=80"),
        ]
        conn.executemany(
            "INSERT INTO products (name, price, district, farmer, phone, image) VALUES (?, ?, ?, ?, ?, ?)",
            seed_products,
        )
    conn.commit()
    conn.close()


def notify_external_channels(kind, payload):
    webhook_url = os.getenv("GOOGLE_SHEETS_WEBHOOK")
    if webhook_url:
        try:
            requests.post(webhook_url, timeout=10, json={"kind": kind, "payload": payload})
        except requests.RequestException:
            pass

    smtp_host = os.getenv("SMTP_HOST")
    if smtp_host and os.getenv("MAIL_TO"):
        try:
            msg = EmailMessage()
            msg["Subject"] = f"URWURI {kind} submission"
            msg["From"] = os.getenv("EMAIL_FROM", "noreply@urwuri.local")
            msg["To"] = os.getenv("MAIL_TO")
            msg.set_content(json.dumps(payload, indent=2))
            with smtplib.SMTP(smtp_host, int(os.getenv("SMTP_PORT", "587"))) as server:
                if os.getenv("SMTP_USERNAME"):
                    server.starttls()
                    server.login(os.getenv("SMTP_USERNAME"), os.getenv("SMTP_PASSWORD", ""))
                server.send_message(msg)
        except Exception:
            pass


def save_entry(kind, payload, user_id=None):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO entries (kind, payload, created_at, user_id) VALUES (?, ?, ?, ?)",
        (kind, json.dumps(payload), datetime.utcnow().isoformat(), user_id),
    )
    conn.commit()
    conn.close()
    notify_external_channels(kind, payload)


def get_entries(kind, user_id=None):
    conn = get_db_connection()
    if user_id is None:
        rows = conn.execute(
            "SELECT payload, created_at, user_id FROM entries WHERE kind = ? ORDER BY id DESC",
            (kind,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT payload, created_at, user_id FROM entries WHERE kind = ? AND user_id = ? ORDER BY id DESC",
            (kind, user_id),
        ).fetchall()
    conn.close()
    return [{"payload": json.loads(r["payload"]), "created_at": r["created_at"], "user_id": r["user_id"]} for r in rows]


def get_user_by_username_or_email(identifier, role=None):
    conn = get_db_connection()
    if role:
        row = conn.execute(
            "SELECT * FROM users WHERE (username = ? OR email = ?) AND role = ? LIMIT 1",
            (identifier, identifier, role),
        ).fetchone()
    else:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ? OR email = ? LIMIT 1",
            (identifier, identifier),
        ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_id(user_id):
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ? LIMIT 1", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_profile_picture(user):
    if user and user.get("profile_picture"):
        return user["profile_picture"]
    return ""


def save_uploaded_image(file_storage, folder_name):
    if not file_storage or not file_storage.filename:
        return ""

    upload_dir = BASE_DIR / "static" / "uploads" / folder_name
    upload_dir.mkdir(parents=True, exist_ok=True)

    original_name = secure_filename(file_storage.filename)
    _, extension = os.path.splitext(original_name)
    unique_name = f"{uuid.uuid4().hex}{extension.lower()}"
    saved_path = upload_dir / unique_name
    file_storage.save(saved_path)

    return url_for("static", filename=f"uploads/{folder_name}/{unique_name}")


def save_profile_picture(file_storage):
    return save_uploaded_image(file_storage, "farmers")


def get_product_by_id(product_id):
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM products WHERE id = ? LIMIT 1", (product_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_products():
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT id, name, price, district, farmer, phone, image, description, quantity, category, created_at, user_id FROM products ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_user_products(user_id):
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT id, name, price, district, farmer, phone, image, description, quantity, category, created_at, user_id FROM products WHERE user_id = ? ORDER BY id DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def record_view(farmer_id, product_id=None, viewer_id=None, viewer_name="Guest"):
    if not farmer_id:
        return

    viewer_role = "guest"
    if viewer_id:
        viewer_user = get_user_by_id(viewer_id)
        viewer_role = (viewer_user or {}).get("role", "guest")
        viewer_name = (viewer_user or {}).get("full_name", viewer_name or "Buyer")

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO view_events (farmer_id, product_id, viewer_id, viewer_name, viewer_role, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (farmer_id, product_id, viewer_id, viewer_name, viewer_role, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()


def get_farmer_views(farmer_id):
    conn = get_db_connection()
    rows = conn.execute(
        """
        SELECT v.*, p.name AS product_name, u.full_name AS viewer_name
        FROM view_events v
        LEFT JOIN products p ON p.id = v.product_id
        LEFT JOIN users u ON u.id = v.viewer_id
        WHERE v.farmer_id = ?
        ORDER BY v.created_at DESC
        """,
        (farmer_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_view_events(limit=None):
    conn = get_db_connection()
    sql = """
        SELECT v.*, p.name AS product_name, f.full_name AS farmer_name, b.full_name AS viewer_name
        FROM view_events v
        LEFT JOIN products p ON p.id = v.product_id
        LEFT JOIN users f ON f.id = v.farmer_id
        LEFT JOIN users b ON b.id = v.viewer_id
        ORDER BY v.created_at DESC
    """
    if limit:
        sql += " LIMIT ?"
        rows = conn.execute(sql, (limit,)).fetchall()
    else:
        rows = conn.execute(sql).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_buyer_views(buyer_id):
    conn = get_db_connection()
    rows = conn.execute(
        """
        SELECT v.*, p.name AS product_name, f.full_name AS farmer_name
        FROM view_events v
        LEFT JOIN products p ON p.id = v.product_id
        LEFT JOIN users f ON f.id = v.farmer_id
        WHERE v.viewer_id = ? AND v.viewer_role = 'buyer'
        ORDER BY v.created_at DESC
        """,
        (buyer_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def save_chat_message(sender_id, sender_role, receiver_id, receiver_role, message):
    if not sender_id or not receiver_id or not message or not message.strip():
        return False

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO messages (sender_id, sender_role, receiver_id, receiver_role, message, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (sender_id, sender_role, receiver_id, receiver_role, message.strip(), datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()
    return True


def get_chat_threads(current_user_id, current_role):
    conn = get_db_connection()
    rows = conn.execute(
        """
        SELECT * FROM messages
        WHERE (sender_id = ? AND sender_role = ?) OR (receiver_id = ? AND receiver_role = ?)
        ORDER BY created_at DESC
        """,
        (current_user_id, current_role, current_user_id, current_role),
    ).fetchall()
    conn.close()

    threads = {}
    for row in rows:
        other_id = row["receiver_id"] if row["sender_id"] == current_user_id else row["sender_id"]
        other_role = row["receiver_role"] if row["sender_id"] == current_user_id else row["sender_role"]
        key = (other_id, other_role)
        existing = threads.get(key)
        if not existing or row["created_at"] > existing["created_at"]:
            threads[key] = {
                "user_id": other_id,
                "role": other_role,
                "created_at": row["created_at"],
                "message": row["message"],
            }

    ordered = sorted(threads.values(), key=lambda item: item["created_at"], reverse=True)
    for item in ordered:
        user = get_user_by_id(item["user_id"])
        item["name"] = (user or {}).get("full_name") or (user or {}).get("username") or "User"
    return ordered


def get_chat_messages(current_user_id, current_role, other_user_id, other_role):
    conn = get_db_connection()
    rows = conn.execute(
        """
        SELECT * FROM messages
        WHERE (
            (sender_id = ? AND sender_role = ? AND receiver_id = ? AND receiver_role = ?) OR
            (sender_id = ? AND sender_role = ? AND receiver_id = ? AND receiver_role = ?)
        )
        ORDER BY created_at ASC
        """,
        (
            current_user_id,
            current_role,
            other_user_id,
            other_role,
            other_user_id,
            other_role,
            current_user_id,
            current_role,
        ),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/farmer/signup", methods=["GET", "POST"])
def farmer_signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        full_name = request.form.get("full_name", "").strip()
        phone_number = request.form.get("phone_number", "").strip()
        district = request.form.get("district", "").strip()
        sector = request.form.get("sector", "").strip()
        farm_name = request.form.get("farm_name", "").strip()
        uploaded_file = request.files.get("profile_picture")
        profile_picture = save_profile_picture(uploaded_file)

        if not username or not email or not password or not full_name or not profile_picture:
            return render_template("farmer-signup.html", error="Please upload a real profile image before creating your account.")

        existing_user = get_user_by_username_or_email(username, role="farmer") or get_user_by_username_or_email(email, role="farmer")
        if existing_user:
            return render_template("farmer-signup.html", error="This username or email is already registered.")

        conn = get_db_connection()
        cur = conn.execute(
            """
            INSERT INTO users (username, email, password_hash, full_name, phone_number, district, sector, farm_name, profile_picture, role, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                username,
                email,
                generate_password_hash(password),
                full_name,
                phone_number,
                district,
                sector,
                farm_name,
                profile_picture,
                "farmer",
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        user_id = cur.lastrowid
        conn.commit()
        conn.close()

        session.permanent = True
        session["farmer_id"] = user_id
        session["farmer_username"] = username
        return redirect(url_for("farmer_dashboard"))

    return render_template("farmer-signup.html", error=None)


@app.route("/farmer/login", methods=["GET", "POST"])
def farmer_login():
    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        password = request.form.get("password", "").strip()

        user = get_user_by_username_or_email(identifier, role="farmer")
        if user and check_password_hash(user["password_hash"], password):
            session.permanent = True
            session["farmer_id"] = user["id"]
            session["farmer_username"] = user["username"]
            session.pop("buyer_id", None)
            session.pop("buyer_username", None)
            return redirect(url_for("farmer_dashboard"))

        return render_template("farmer-login.html", error="Incorrect username/email or password.")

    return render_template("farmer-login.html", error=None)


@app.route("/farmer/logout")
def farmer_logout():
    session.pop("farmer_id", None)
    session.pop("farmer_username", None)
    return redirect(url_for("farmer_login"))


@app.route("/farmer/dashboard", methods=["GET", "POST"])
def farmer_dashboard():
    if not session.get("farmer_id"):
        return redirect(url_for("farmer_login"))

    user = get_user_by_id(session["farmer_id"])
    farmer_entries = get_entries("farmerSubmissions", session["farmer_id"])
    my_products = get_user_products(session["farmer_id"])
    farmer_views = get_farmer_views(session["farmer_id"])

    if request.method == "POST":
        product_name = request.form.get("product_name", "").strip()
        price = request.form.get("price", "").strip()
        district = request.form.get("district", "").strip() or user.get("district", "")
        uploaded_image = request.files.get("image")
        image = save_uploaded_image(uploaded_image, "products")
        quantity = request.form.get("quantity", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()

        if not product_name or not price or not image:
            return render_template(
                "farmer-dashboard.html",
                user=user,
                entries=farmer_entries,
                products=my_products,
                profile_picture=get_profile_picture(user),
                farmer_views=farmer_views,
                error="Product name, price, and a real product image are required.",
            )

        conn = get_db_connection()
        conn.execute(
            """
            INSERT INTO products (user_id, name, price, district, farmer, phone, image, description, quantity, category, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session["farmer_id"],
                product_name,
                price,
                district,
                user.get("full_name", "Farmer"),
                user.get("phone_number", ""),
                image,
                description,
                quantity,
                category,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        conn.commit()
        conn.close()
        my_products = get_user_products(session["farmer_id"])
        farmer_views = get_farmer_views(session["farmer_id"])
        return render_template(
            "farmer-dashboard.html",
            user=user,
            entries=farmer_entries,
            products=my_products,
            profile_picture=get_profile_picture(user),
            farmer_views=farmer_views,
            success="Your product was posted successfully.",
        )

    return render_template(
        "farmer-dashboard.html",
        user=user,
        entries=farmer_entries,
        products=my_products,
        profile_picture=get_profile_picture(user),
        farmer_views=farmer_views,
        error=None,
        success=None,
    )


@app.route("/farmer-registration", methods=["GET", "POST"])
def farmer_registration():
    if not session.get("farmer_id"):
        return redirect(url_for("farmer_login"))

    if request.method == "POST":
        payload = {
            "full_name": request.form.get("full_name", ""),
            "phone_number": request.form.get("phone_number", ""),
            "district": request.form.get("district", ""),
            "sector": request.form.get("sector", ""),
            "farm_name": request.form.get("farm_name", ""),
            "crop_type": request.form.get("crop_type", ""),
            "quantity_available": request.form.get("quantity_available", ""),
            "expected_price": request.form.get("expected_price", ""),
            "harvest_period": request.form.get("harvest_period", ""),
            "first_month_fee": request.form.get("first_month_fee", "2000 RWF"),
            "monthly_platform_fee": request.form.get("monthly_platform_fee", ""),
            "payment_status": request.form.get("payment_status", "pending"),
            "payment_method": request.form.get("payment_method", ""),
            "product_description": request.form.get("product_description", ""),
        }
        save_entry("farmerSubmissions", payload, session["farmer_id"])
        return redirect(url_for("farmer_registration", submitted="1"))
    return render_template("farmer-registration.html", submitted=request.args.get("submitted") == "1")


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = get_product_by_id(product_id)
    if not product:
        return redirect(url_for("market_place"))

    viewer_id = session.get("buyer_id") or session.get("farmer_id")
    viewer_name = "Guest"
    if viewer_id:
        viewer_info = get_user_by_id(viewer_id)
        viewer_name = viewer_info.get("full_name", "User") if viewer_info else "User"

    if viewer_id and viewer_id != product.get("user_id"):
        record_view(product["user_id"], product_id=product_id, viewer_id=viewer_id, viewer_name=viewer_name)
    elif not viewer_id:
        record_view(product["user_id"], product_id=product_id, viewer_id=None, viewer_name="Guest")

    product_views = get_farmer_views(product["user_id"])
    product_view_count = len([v for v in product_views if v.get("product_id") == product_id])
    seller = get_user_by_id(product.get("user_id"))
    return render_template(
        "product-detail.html",
        product=product,
        product_view_count=product_view_count,
        product_views=product_views,
        seller=seller,
    )


@app.route("/market-place")
def market_place():
    return render_template("market-place.html", products=get_products())


@app.route("/buyer/signup", methods=["GET", "POST"])
def buyer_signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()
        full_name = request.form.get("full_name", "").strip()
        phone_number = request.form.get("phone_number", "").strip()
        district = request.form.get("district", "").strip()

        if not username or not email or not password or not full_name:
            return render_template("buyer-signup.html", error="All required fields are required.")

        existing_user = get_user_by_username_or_email(username, role="buyer") or get_user_by_username_or_email(email, role="buyer")
        if existing_user:
            return render_template("buyer-signup.html", error="This buyer account already exists.")

        conn = get_db_connection()
        cur = conn.execute(
            """
            INSERT INTO users (username, email, password_hash, full_name, phone_number, district, role, profile_picture, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                username,
                email,
                generate_password_hash(password),
                full_name,
                phone_number,
                district,
                "buyer",
                "",
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        buyer_id = cur.lastrowid
        conn.commit()
        conn.close()

        session.permanent = True
        session["buyer_id"] = buyer_id
        session["buyer_username"] = username
        session.pop("farmer_id", None)
        session.pop("farmer_username", None)
        return redirect(url_for("buyer_dashboard"))

    return render_template("buyer-signup.html", error=None)


@app.route("/buyer/login", methods=["GET", "POST"])
def buyer_login():
    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        password = request.form.get("password", "").strip()
        user = get_user_by_username_or_email(identifier, role="buyer")

        if user and check_password_hash(user["password_hash"], password):
            session.permanent = True
            session["buyer_id"] = user["id"]
            session["buyer_username"] = user["username"]
            session.pop("farmer_id", None)
            session.pop("farmer_username", None)
            return redirect(url_for("buyer_dashboard"))

        return render_template("buyer-login.html", error="Incorrect username/email or password.")

    return render_template("buyer-login.html", error=None)


@app.route("/buyer/logout")
def buyer_logout():
    session.pop("buyer_id", None)
    session.pop("buyer_username", None)
    return redirect(url_for("buyer_login"))


@app.route("/buyer/dashboard")
def buyer_dashboard():
    if not session.get("buyer_id"):
        return redirect(url_for("buyer_login"))

    user = get_user_by_id(session["buyer_id"])
    buyer_views = get_buyer_views(session["buyer_id"])
    return render_template("buyer-dashboard.html", user=user, buyer_views=buyer_views)


@app.route("/buyer-request", methods=["GET", "POST"])
def buyer_request():
    if request.method == "POST":
        payload = {
            "full_name": request.form.get("full_name", ""),
            "phone_number": request.form.get("phone_number", ""),
            "email": request.form.get("email", ""),
            "product_needed": request.form.get("product_needed", ""),
            "quantity_required": request.form.get("quantity_required", ""),
            "preferred_district": request.form.get("preferred_district", ""),
            "delivery_timeline": request.form.get("delivery_timeline", ""),
            "additional_details": request.form.get("additional_details", ""),
        }
        save_entry("buyerSubmissions", payload)
        return redirect(url_for("buyer_request", submitted="1"))
    return render_template("buyer-request.html", submitted=request.args.get("submitted") == "1")


@app.route("/how-it-works")
def how_it_works():
    return render_template("how-it-works.html")


@app.route("/contact-us", methods=["GET", "POST"])
def contact_us():
    if request.method == "POST":
        payload = {
            "full_name": request.form.get("full_name", ""),
            "email": request.form.get("email", ""),
            "phone": request.form.get("phone", ""),
            "subject": request.form.get("subject", ""),
            "message": request.form.get("message", ""),
        }
        save_entry("contactSubmissions", payload)
        return redirect(url_for("contact_us", submitted="1"))
    return render_template("contact-us.html", submitted=request.args.get("submitted") == "1")


@app.route("/chat", methods=["GET", "POST"])
def chat_page():
    if session.get("buyer_id"):
        current_user_id = session["buyer_id"]
        current_role = "buyer"
    elif session.get("farmer_id"):
        current_user_id = session["farmer_id"]
        current_role = "farmer"
    else:
        return redirect(url_for("buyer_login"))

    selected_user_id = request.args.get("user_id") or request.form.get("user_id")
    selected_role = request.args.get("role") or request.form.get("role") or ("farmer" if current_role == "buyer" else "buyer")
    threads = get_chat_threads(current_user_id, current_role)

    if selected_user_id and selected_role:
        try:
            selected_user_id = int(selected_user_id)
        except ValueError:
            selected_user_id = None

    if request.method == "POST" and request.form.get("message"):
        selected_user_id = int(request.form.get("user_id"))
        selected_role = request.form.get("role")
        text = request.form.get("message", "").strip()
        if selected_user_id and selected_role:
            save_chat_message(current_user_id, current_role, selected_user_id, selected_role, text)
            return redirect(url_for("chat_page", user_id=selected_user_id, role=selected_role))

    if not selected_user_id:
        selected_user_id = threads[0]["user_id"] if threads else None
        selected_role = threads[0]["role"] if threads else ("farmer" if current_role == "buyer" else "buyer")

    messages = []
    selected_user = None
    if selected_user_id is not None:
        selected_user = get_user_by_id(selected_user_id)
        messages = get_chat_messages(current_user_id, current_role, selected_user_id, selected_role)

    return render_template(
        "chat.html",
        user=get_user_by_id(current_user_id),
        threads=threads,
        messages=messages,
        selected_user=selected_user,
        selected_role=selected_role,
        current_role=current_role,
    )


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        submitted_username = request.form.get("username", "").strip()
        submitted_password = request.form.get("password", "").strip()
        stored_hash = app.config.get("ADMIN_PASSWORD_HASH")
        username_matches = submitted_username == app.config["ADMIN_USERNAME"]
        password_matches = bool(stored_hash) and check_password_hash(stored_hash, submitted_password)

        if username_matches and password_matches:
            session.permanent = True
            session["admin_authenticated"] = True
            session["admin_username"] = submitted_username
            return redirect(url_for("admin_dashboard"))

        return render_template(
            "admin-login.html",
            error="Incorrect username or password. Please try again.",
        )

    return render_template("admin-login.html", error=None)


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


@app.route("/admin")
def admin_dashboard():
    if not session.get("admin_authenticated"):
        return redirect(url_for("admin_login"))

    farmer_entries = get_entries("farmerSubmissions")
    buyer_entries = get_entries("buyerSubmissions")
    contact_entries = get_entries("contactSubmissions")
    products = get_products()
    view_events = get_view_events()
    return render_template(
        "admin.html",
        farmer_entries=farmer_entries,
        buyer_entries=buyer_entries,
        contact_entries=contact_entries,
        products=products,
        view_events=view_events,
    )


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
