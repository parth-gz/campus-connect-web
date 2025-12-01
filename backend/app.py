import os
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import pymysql

# -----------------------------
# INITIAL SETUP
# -----------------------------
load_dotenv()

app = Flask(__name__)
CORS(app, supports_credentials=True)

DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "mysql_password"
DB_NAME = "event_management"

# Auto-create DB
try:
    conn = pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS)
    with conn.cursor() as cursor:
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    conn.commit()
    conn.close()
except Exception as e:
    print("Failed creating DB:", e)

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET", "supersecret123")
app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs("uploads", exist_ok=True)

db = SQLAlchemy(app)
jwt = JWTManager(app)

# -----------------------------
# MODELS
# -----------------------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150))
    email = db.Column(db.String(150), unique=True)
    password_hash = db.Column(db.String(255))
    role = db.Column(db.Enum("student", "faculty", "committee"))
    dept = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))
    description = db.Column(db.Text)
    start_datetime = db.Column(db.DateTime)
    end_datetime = db.Column(db.DateTime)
    venue = db.Column(db.String(200))
    capacity = db.Column(db.Integer)
    price = db.Column(db.Numeric(10, 2))
    status = db.Column(db.Enum("draft", "published", "cancelled"), default="draft")
    image_url = db.Column(db.String(255))
    created_by = db.Column(db.Integer, db.ForeignKey("user.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Enrollment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("event.id"))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum("pending", "approved", "rejected", "cancelled"), default="pending")


class Facility(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150))
    description = db.Column(db.Text)
    capacity = db.Column(db.Integer)
    location = db.Column(db.String(200))


class FacilityBooking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    facility_id = db.Column(db.Integer, db.ForeignKey("facility.id"))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    start_datetime = db.Column(db.DateTime)
    end_datetime = db.Column(db.DateTime)
    status = db.Column(db.Enum("pending", "approved", "rejected", "cancelled"), default="pending")


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    title = db.Column(db.String(200))
    message = db.Column(db.Text)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# -----------------------------
# AUTH ROUTES
# -----------------------------

@app.post("/api/auth/signup")
def signup():
    data = request.get_json(silent=True) or request.form.to_dict()
    if not data:
        return jsonify({"msg": "Invalid payload"}), 400

    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"msg": "Email already exists"}), 400

    user = User(
        name=data["name"],
        email=data["email"],
        password_hash=generate_password_hash(data["password"]),
        role=data["role"],
        dept=data.get("dept"),
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({"msg": "User created"}), 201


@app.post("/api/auth/login")
def login():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"msg": "Invalid payload"}), 400

    user = User.query.filter_by(email=data["email"]).first()
    if not user or not check_password_hash(user.password_hash, data["password"]):
        return jsonify({"msg": "Invalid credentials"}), 401

    token = create_access_token(
        identity={"id": user.id, "role": user.role},
        expires_delta=timedelta(hours=12),
    )

    return jsonify({
        "access_token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    })


@app.get("/api/auth/me")
@jwt_required()
def me():
    identity = get_jwt_identity()
    user = User.query.get(identity["id"])
    return jsonify({"user": {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role
    }})


@app.post("/api/auth/logout")
@jwt_required()
def logout():
    return jsonify({"msg": "Logged out"})


# -----------------------------
# EVENTS
# -----------------------------

@app.get("/api/events")
def get_events():
    events = Event.query.all()
    out = []
    for e in events:
        out.append({
            "id": e.id,
            "title": e.title,
            "description": e.description,
            "start_datetime": e.start_datetime.isoformat(),
            "end_datetime": e.end_datetime.isoformat(),
            "venue": e.venue,
            "capacity": e.capacity,
            "price": str(e.price),
            "status": e.status,
            "image_url": f"/uploads/{e.image_url}" if e.image_url else None,
        })
    return jsonify({"events": out})


@app.post("/api/events")
@jwt_required()
def create_event():
    data = request.get_json(silent=True) or request.form.to_dict()
    f = request.files.get("file")

    filename = None
    if f:
        filename = secure_filename(f.filename)
        f.save(os.path.join("uploads", filename))

    event = Event(
        title=data["title"],
        description=data["description"],
        start_datetime=datetime.fromisoformat(data["start_datetime"]),
        end_datetime=datetime.fromisoformat(data["end_datetime"]),
        venue=data["venue"],
        capacity=data["capacity"],
        price=data["price"],
        status="published",
        image_url=filename,
        created_by=get_jwt_identity()["id"],
    )
    db.session.add(event)
    db.session.commit()
    return jsonify({"msg": "Event created"}), 201


@app.post("/api/events/<int:event_id>/image")
def upload_event_image(event_id):
    f = request.files["file"]
    filename = secure_filename(f.filename)
    f.save(os.path.join("uploads", filename))
    return jsonify({"image_url": filename})


@app.get("/api/events/<int:event_id>")
def get_event(event_id):
    e = Event.query.get_or_404(event_id)
    return jsonify({"event": {
        "id": e.id,
        "title": e.title,
        "description": e.description,
        "start_datetime": e.start_datetime.isoformat(),
        "end_datetime": e.end_datetime.isoformat(),
        "venue": e.venue,
        "capacity": e.capacity,
        "price": str(e.price),
        "status": e.status,
        "image_url": f"/uploads/{e.image_url}" if e.image_url else None,
    }})


# -----------------------------
# ENROLLMENTS
# -----------------------------

@app.post("/api/enrollments")
@jwt_required()
def create_enrollment():
    data = request.get_json()
    enroll = Enrollment(
        event_id=data["event_id"],
        user_id=get_jwt_identity()["id"],
    )
    db.session.add(enroll)
    db.session.commit()
    return jsonify({"msg": "Enrollment created"}), 201


@app.post("/api/enrollments/approve")
@jwt_required()
def approve_enrollment():
    data = request.get_json()
    enroll = Enrollment.query.get(data["enrollment_id"])
    enroll.status = data["status"]
    db.session.commit()
    return jsonify({"msg": "Updated"})


@app.get("/api/enrollments")
def list_enrollments():
    enrolls = Enrollment.query.all()
    out = [{"id": e.id, "event_id": e.event_id, "status": e.status} for e in enrolls]
    return jsonify({"enrollments": out})


# -----------------------------
# FACILITIES
# -----------------------------

@app.get("/api/facilities")
def get_facilities():
    facs = Facility.query.all()
    out = [{"id": f.id, "name": f.name, "location": f.location} for f in facs]
    return jsonify({"facilities": out})


@app.post("/api/facilities")
@jwt_required()
def create_facility():
    data = request.get_json()
    f = Facility(
        name=data["name"],
        description=data["description"],
        capacity=data["capacity"],
        location=data["location"],
    )
    db.session.add(f)
    db.session.commit()
    return jsonify({"msg": "Facility created"}), 201


# -----------------------------
# BOOKINGS
# -----------------------------

@app.post("/api/facility-bookings")
@jwt_required()
def book_facility():
    data = request.get_json()
    b = FacilityBooking(
        facility_id=data["facility_id"],
        user_id=get_jwt_identity()["id"],
        start_datetime=datetime.fromisoformat(data["start_datetime"]),
        end_datetime=datetime.fromisoformat(data["end_datetime"]),
    )
    db.session.add(b)
    db.session.commit()
    return jsonify({"msg": "Booking created"})


# -----------------------------
# NOTIFICATIONS
# -----------------------------

@app.get("/api/notifications")
@jwt_required()
def get_notifications():
    notes = Notification.query.all()
    return jsonify({"notifications": [
        {"id": n.id, "title": n.title, "message": n.message} for n in notes
    ]})


# -----------------------------
# CHATBOT
# -----------------------------

@app.post("/api/chat")
def chat():
    data = request.get_json()
    return jsonify({"reply": f"You said: {data.get('message')}"})

# -----------------------------
# FILE SERVER
# -----------------------------

@app.get("/uploads/<filename>")
def serve_upload(filename):
    return send_from_directory("uploads", filename)


# -----------------------------
# START
# -----------------------------

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(port=5000, debug=True)
