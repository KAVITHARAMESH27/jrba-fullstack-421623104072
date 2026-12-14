import os, sqlite3, re
from functools import wraps
from datetime import date
from flask import Flask, jsonify, request, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
import pricing

APP_ENV = os.environ.get("APP_ENV", "development")
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-secret")
DATABASE_PATH = os.environ.get("DATABASE_PATH", "arena.db")
if APP_ENV == "production" and (not SECRET_KEY or SECRET_KEY == "dev-only-secret"):
    raise RuntimeError("SECRET_KEY must be set in production")

app = Flask(__name__, static_folder="static")
app.config.update(SECRET_KEY=SECRET_KEY, SESSION_COOKIE_HTTPONLY=True,
                  SESSION_COOKIE_SAMESITE="Lax",
                  SESSION_COOKIE_SECURE=(APP_ENV == "production"))
SEED_PASSWORDS = {"nandhini@aadukalam.in":"Staff@2026","arun@example.com":"Arun@2026",
                  "divya@example.com":"Divya@2026","farhan@example.com":"Farhan@2026"}

def get_db():
    db = sqlite3.connect(DATABASE_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db

def init_db():
    if not os.path.exists(DATABASE_PATH):
        db = get_db()
        with open("schema.sql", encoding="utf-8") as f: db.executescript(f.read())
        with open("seed.sql", encoding="utf-8") as f: db.executescript(f.read())
        for email, password in SEED_PASSWORDS.items():
            db.execute("UPDATE users SET password_hash=? WHERE email=?",
                       (generate_password_hash(password), email))
        db.commit()
        db.close()

init_db()

def error(message, status, details=None):
    body = {"error": message}
    if details is not None: body["details"] = details
    return jsonify(body), status

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"): return error("Login required", 401)
        return fn(*args, **kwargs)
    return wrapped

def staff_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"): return error("Login required", 401)
        db=get_db(); user=db.execute("SELECT role FROM users WHERE id=?",(session["user_id"],)).fetchone(); db.close()
        if not user or user["role"] != "staff": return error("Staff only",403)
        return fn(*args, **kwargs)
    return wrapped

def current_user(db):
    return db.execute("SELECT id,name,email,role FROM users WHERE id=?",(session["user_id"],)).fetchone()

def valid_date(value):
    try: date.fromisoformat(value); return True
    except (TypeError, ValueError): return False

@app.get("/")
def home(): return send_from_directory("static", "index.html")

@app.get("/api/health")
def health(): return jsonify(status="ok", env=APP_ENV)

@app.get("/api/courts")
def courts():
    db=get_db(); sport=request.args.get("sport")
    if sport:
        rows=db.execute("SELECT id,name,sport,price_per_hour FROM courts WHERE is_active=1 AND lower(sport)=lower(?) ORDER BY id",(sport,)).fetchall()
    else: rows=db.execute("SELECT id,name,sport,price_per_hour FROM courts WHERE is_active=1 ORDER BY id").fetchall()
    db.close(); return jsonify(count=len(rows),courts=[dict(r) for r in rows])

@app.get("/api/courts/<int:court_id>")
def court_detail(court_id):
    db=get_db(); row=db.execute("SELECT id,name,sport,price_per_hour FROM courts WHERE id=? AND is_active=1",(court_id,)).fetchone(); db.close()
    return (jsonify(dict(row)),200) if row else error("Court not found",404)

@app.get("/api/courts/<int:court_id>/slots")
def slots(court_id):
    day=request.args.get("date")
    if not valid_date(day): return error("Validation failed",400,{"date":"A valid YYYY-MM-DD date is required."})
    db=get_db(); court=db.execute("SELECT id FROM courts WHERE id=? AND is_active=1",(court_id,)).fetchone()
    if not court: db.close(); return error("Court not found",404)
    rows=db.execute("SELECT start_hour,hours FROM bookings WHERE court_id=? AND play_date=? AND status='booked'",(court_id,day)).fetchall(); db.close()
    busy={h for r in rows for h in range(r["start_hour"],r["start_hour"]+r["hours"])}
    return jsonify(court_id=court_id,date=day,slots=[{"hour":h,"available":h not in busy} for h in range(6,22)])

def json_body():
    if not request.is_json: return None
    return request.get_json(silent=True)

@app.post("/api/auth/register")
def register():
    data=json_body()
    if data is None: return error("Request body must be JSON",400)
    name=str(data.get("name","")).strip(); email=str(data.get("email","")).strip().lower(); password=data.get("password","")
    details={}
    if not 2<=len(name)<=60: details["name"]="Name must be 2–60 characters."
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email): details["email"]="Enter a valid email."
    if not isinstance(password,str) or len(password)<8 or not re.search(r"[A-Za-z]",password) or not re.search(r"\d",password): details["password"]="Use 8+ characters with a letter and a digit."
    if details: return error("Validation failed",400,details)
    db=get_db()
    try:
        cur=db.execute("INSERT INTO users(name,email,password_hash,role) VALUES(?,?,?,'customer')",(name,email,generate_password_hash(password)))
        db.commit(); user=db.execute("SELECT id,name,email,role FROM users WHERE id=?",(cur.lastrowid,)).fetchone()
    except sqlite3.IntegrityError: db.close(); return error("Email already registered",409)
    db.close(); session.clear(); session["user_id"]=user["id"]; return jsonify(user=dict(user)),201

@app.post("/api/auth/login")
def login():
    data=json_body()
    if data is None: return error("Request body must be JSON",400)
    email=str(data.get("email","")).strip().lower(); password=data.get("password","")
    db=get_db(); user=db.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
    if not user or not isinstance(password,str) or not check_password_hash(user["password_hash"],password):
        db.close(); return error("Invalid email or password",401)
    public={k:user[k] for k in ("id","name","email","role")}; db.close()
    session.clear(); session["user_id"]=public["id"]; return jsonify(user=public)

@app.post("/api/auth/logout")
def logout(): session.clear(); return jsonify(status="logged out")

@app.get("/api/auth/me")
def me():
    if not session.get("user_id"): return error("Login required",401)
    db=get_db(); user=current_user(db); db.close()
    return jsonify(user=dict(user)) if user else error("Login required",401)

@app.get("/api/quote")
def quote_api():
    try:
        cid=int(request.args.get("court_id","")); start=int(request.args.get("start_hour","")); hours=int(request.args.get("hours","")); day=request.args.get("date")
    except ValueError: return error("Validation failed",400,{"court_id":"Use numeric values."})
    details={}
    if not valid_date(day): details["date"]="A valid YYYY-MM-DD date is required."
    slot_error=pricing.check_slot(start,hours)
    if slot_error: details["slot"]=slot_error
    if details: return error("Validation failed",400,details)
    db=get_db(); court=db.execute("SELECT * FROM courts WHERE id=? AND is_active=1",(cid,)).fetchone(); db.close()
    if not court: return error("Court not found",404)
    result=pricing.quote(court["price_per_hour"],day,start,hours)
    return jsonify(court_id=cid,date=day,start_hour=start,hours=hours,**result)

@app.post("/api/bookings")
@login_required
def create_booking():
    data=json_body()
    if data is None: return error("Request body must be JSON",400)
    details={}
    for field in ("court_id","start_hour","hours"):
        if type(data.get(field)) is not int: details[field]="Must be a JSON number."
    day=data.get("date")
    if not valid_date(day): details["date"]="Use a real YYYY-MM-DD date."
    if details: return error("Validation failed",400,details)
    slot_error=pricing.check_slot(data["start_hour"],data["hours"])
    if slot_error: return error("Validation failed",400,{"slot":slot_error})
    db=get_db(); court=db.execute("SELECT * FROM courts WHERE id=? AND is_active=1",(data["court_id"],)).fetchone()
    if not court: db.close(); return error("Court not found",404)
    clash=db.execute("""SELECT 1 FROM bookings WHERE court_id=? AND play_date=? AND status='booked'
      AND start_hour < ? AND start_hour + hours > ?""",
      (data["court_id"],day,data["start_hour"]+data["hours"],data["start_hour"])).fetchone()
    if clash: db.close(); return error("Slot already booked",409)
    amount=pricing.quote(court["price_per_hour"],day,data["start_hour"],data["hours"])["total"]
    cur=db.execute("INSERT INTO bookings(user_id,court_id,play_date,start_hour,hours,amount,status) VALUES(?,?,?,?,?,?,'booked')",
      (session["user_id"],data["court_id"],day,data["start_hour"],data["hours"],amount))
    db.commit(); row=db.execute("""SELECT b.id,b.user_id,b.court_id,c.name AS court_name,b.play_date,b.start_hour,b.hours,b.amount,b.status
      FROM bookings b JOIN courts c ON c.id=b.court_id WHERE b.id=?""",(cur.lastrowid,)).fetchone()
    db.close(); return jsonify(dict(row)),201

@app.get("/api/bookings/mine")
@login_required
def my_bookings():
    db=get_db(); rows=db.execute("""SELECT b.id,b.user_id,b.court_id,c.name AS court_name,b.play_date,b.start_hour,b.hours,b.amount,b.status
      FROM bookings b JOIN courts c ON c.id=b.court_id WHERE b.user_id=? ORDER BY b.play_date,b.start_hour""",(session["user_id"],)).fetchall(); db.close()
    return jsonify(count=len(rows),bookings=[dict(r) for r in rows])

@app.post("/api/bookings/<int:booking_id>/cancel")
@login_required
def cancel_booking(booking_id):
    db=get_db(); row=db.execute("SELECT * FROM bookings WHERE id=?",(booking_id,)).fetchone()
    if not row: db.close(); return error("Booking not found",404)
    user=db.execute("SELECT role FROM users WHERE id=?",(session["user_id"],)).fetchone()
    if row["user_id"] != session["user_id"] and user["role"]!="staff": db.close(); return error("Not your booking",403)
    if row["status"]=="cancelled": db.close(); return error("Booking already cancelled",409)
    db.execute("UPDATE bookings SET status='cancelled' WHERE id=?",(booking_id,)); db.commit()
    updated=db.execute("SELECT b.id,b.user_id,b.court_id,c.name AS court_name,b.play_date,b.start_hour,b.hours,b.amount,b.status FROM bookings b JOIN courts c ON c.id=b.court_id WHERE b.id=?",(booking_id,)).fetchone()
    db.close(); return jsonify(dict(updated))

@app.get("/api/admin/bookings")
@staff_required
def admin_bookings():
    day=request.args.get("date")
    if not valid_date(day): return error("Validation failed",400,{"date":"A valid YYYY-MM-DD date is required."})
    db=get_db(); rows=db.execute("""SELECT b.*,c.name AS court_name,u.name AS customer_name FROM bookings b
      JOIN courts c ON c.id=b.court_id JOIN users u ON u.id=b.user_id
      WHERE b.play_date=? ORDER BY b.court_id,b.start_hour""",(day,)).fetchall(); db.close()
    return jsonify(count=len(rows),bookings=[dict(r) for r in rows])

@app.errorhandler(404)
def not_found(_): return error("Not found",404)
@app.errorhandler(405)
def method_not_allowed(_): return error("Method not allowed",405)
@app.errorhandler(500)
def server_error(_): return error("Internal server error",500)

if __name__ == "__main__":
    app.run(debug=False)
