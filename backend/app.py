import os
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import pymysql

# -------------------------------------------------------
# INITIAL SETUP
# -------------------------------------------------------
load_dotenv()

app = Flask(__name__)
CORS(app, supports_credentials=True)

DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "mysql_password"
DB_NAME = "event_management"

# Auto-create database
try:
    conn = pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS)
    with conn.cursor() as cur:
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    conn.commit()
    conn.close()
except Exception as e:
    print("DB creation error:", e)

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = "supersecret123"

db = SQLAlchemy(app)
jwt = JWTManager(app)

# -------------------------------------------------------
# MODELS
# -------------------------------------------------------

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
    price = db.Column(db.Numeric(10,2))
    status = db.Column(db.Enum("draft", "published", "cancelled"), default="draft")
    created_by = db.Column(db.Integer, db.ForeignKey("user.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Enrollment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("event.id"))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum("pending","approved","rejected","cancelled"), default="pending")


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
    status = db.Column(db.Enum("pending","approved","rejected","cancelled"), default="pending")


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    title = db.Column(db.String(150))
    message = db.Column(db.Text)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# -------------------------------------------------------
# AUTH ROUTES
# -------------------------------------------------------

@app.post("/api/auth/signup")
def signup():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "Invalid JSON"}), 400

    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"msg": "Email already exists"}), 400

    user = User(
        name=data["name"],
        email=data["email"],
        password_hash=generate_password_hash(data["password"]),
        role=data["role"],
        dept=data.get("dept")
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({"msg": "User created"}), 201


@app.post("/api/auth/login")
def login():
    data = request.get_json()
    if not data:
        return jsonify({"msg": "Invalid JSON"}), 400

    user = User.query.filter_by(email=data["email"]).first()
    if not user or not check_password_hash(user.password_hash, data["password"]):
        return jsonify({"msg": "Invalid credentials"}), 401

    token = create_access_token(identity={"id": user.id, "role": user.role},
                                expires_delta=timedelta(hours=12))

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


# -------------------------------------------------------
# EVENTS (JSON ONLY)
# -------------------------------------------------------

@app.post("/api/events")
@jwt_required()
def create_event():
    data = request.get_json()

    if not data:
        return jsonify({"msg": "Invalid JSON"}), 400

    required = [
        "title", "description",
        "startDateTime", "endDateTime",
        "venue", "capacity", "price", "status"
    ]

    for field in required:
        if field not in data:
            return jsonify({"msg": f"Missing field: {field}"}), 422

    try:
        e = Event(
            title=data["title"],
            description=data["description"],
            start_datetime=datetime.fromisoformat(data["startDateTime"]),
            end_datetime=datetime.fromisoformat(data["endDateTime"]),
            venue=data["venue"],
            capacity=int(data["capacity"]),
            price=float(data["price"]),
            status=data["status"].lower(),
            created_by=get_jwt_identity()["id"],
        )
        db.session.add(e)
        db.session.commit()

        return jsonify({"msg": "Event created", "event_id": e.id}), 201

    except Exception as ex:
        print("EVENT ERROR:", ex)
        return jsonify({"msg": "Server error creating event"}), 500


@app.get("/api/events")
def list_events():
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
            "price": float(e.price),
            "status": e.status,
            "created_by": e.created_by
        })
    return jsonify({"events": out})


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
        "price": float(e.price),
        "status": e.status
    }})


# -------------------------------------------------------
# ENROLLMENTS
# -------------------------------------------------------

@app.post("/api/enrollments")
@jwt_required()
def create_enrollment():
    data = request.get_json()
    e = Enrollment(
        event_id=data["event_id"],
        user_id=get_jwt_identity()["id"]
    )
    db.session.add(e)
    db.session.commit()
    return jsonify({"msg": "Enrollment created"}), 201


@app.get("/api/enrollments")
def get_enrollments():
    enrolls = Enrollment.query.all()
    return jsonify({"enrollments": [
        {"id": e.id, "event_id": e.event_id, "status": e.status}
        for e in enrolls
    ]})


# -------------------------------------------------------
# FACILITIES
# -------------------------------------------------------

@app.get("/api/facilities")
def list_facilities():
    facs = Facility.query.all()
    return jsonify({"facilities": [
        {"id": f.id, "name": f.name, "location": f.location}
        for f in facs
    ]})


@app.post("/api/facilities")
@jwt_required()
def create_facility():
    data = request.get_json()
    f = Facility(
        name=data["name"],
        description=data.get("description"),
        capacity=data["capacity"],
        location=data["location"]
    )
    db.session.add(f)
    db.session.commit()
    return jsonify({"msg": "Facility created"}), 201


# -------------------------------------------------------
# BOOKINGS (JSON ONLY)
# -------------------------------------------------------

@app.post("/api/facility-bookings")
@jwt_required()
def create_booking():
    data = request.get_json()
    booking = FacilityBooking(
        facility_id=data["facility_id"],
        user_id=get_jwt_identity()["id"],
        start_datetime=datetime.fromisoformat(data["startDateTime"]),
        end_datetime=datetime.fromisoformat(data["endDateTime"]),
    )
    db.session.add(booking)
    db.session.commit()
    return jsonify({"msg": "Booking created"}), 201


# -------------------------------------------------------
# NOTIFICATIONS
# -------------------------------------------------------

@app.get("/api/notifications")
@jwt_required()
def list_notifications():
    notes = Notification.query.all()
    return jsonify({"notifications": [
        {"id": n.id, "title": n.title, "message": n.message} for n in notes
    ]})


# -------------------------------------------------------
# CHATBOT (placeholder)
# -------------------------------------------------------

@app.post("/api/chat")
def chat():
    data = request.get_json()
    return jsonify({"reply": f"You said: {data.get('message')}"})

# -------------------------------------------------------
# START SERVER
# -------------------------------------------------------

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(port=5000, debug=True)
