import os
from datetime import datetime, timedelta
from functools import wraps
from io import BytesIO
import json

from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

# Optional external libs for report export if you install them:
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    REPORTLAB_AVAILABLE = True
except Exception:
    REPORTLAB_AVAILABLE = False

# Optional Gemini client (google-generativeai)
GENAI_AVAILABLE = False
try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except Exception:
    GENAI_AVAILABLE = False

load_dotenv()

# App config
app = Flask(__name__, static_folder=None)
CORS(app, supports_credentials=True)

DB_USER = os.getenv("DATABASE_USER", "root")
DB_PASS = os.getenv("DATABASE_PASSWORD", "mysql_password")
DB_HOST = os.getenv("DATABASE_HOST", "localhost")
DB_PORT = os.getenv("DATABASE_PORT", "3306")
DB_NAME = os.getenv("DATABASE_NAME", "college_event_db")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

JWT_SECRET = os.getenv("JWT_SECRET", "supersecret")
app.config["JWT_SECRET_KEY"] = JWT_SECRET

UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "pdf"}

db = SQLAlchemy(app)
jwt = JWTManager(app)

# Configure Gemini if available and key provided
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GENAI_AVAILABLE and GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    # model name may be different in your environment; adjust as needed:
    # model = genai.GenerativeModel("gemini-pro")  # if available
else:
    # No genai available - chatbot will use fallback responses
    pass


# ---------------------
# Database Models
# ---------------------
class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum("student", "faculty", "committee"), nullable=False)
    dept = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    profile = db.relationship("Profile", back_populates="user", uselist=False)
    events = db.relationship("Event", backref="creator", lazy=True)


class Profile(db.Model):
    __tablename__ = "profiles"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    phone = db.Column(db.String(20))
    roll_no = db.Column(db.String(50))
    avatar_url = db.Column(db.String(255))
    bio = db.Column(db.Text)

    user = db.relationship("User", back_populates="profile")


class Event(db.Model):
    __tablename__ = "events"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    start_datetime = db.Column(db.DateTime, nullable=False)
    end_datetime = db.Column(db.DateTime, nullable=False)
    venue = db.Column(db.String(200))
    capacity = db.Column(db.Integer)
    price = db.Column(db.Numeric(10, 2), default=0)
    status = db.Column(db.Enum("draft", "published", "cancelled"), default="draft")
    image_url = db.Column(db.String(255))
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Enrollment(db.Model):
    __tablename__ = "enrollments"
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum("pending", "approved", "rejected", "cancelled"), default="pending")
    ticket_id = db.Column(db.String(100))
    payment_status = db.Column(db.Enum("unpaid", "paid"), default="unpaid")
    approved_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    approval_note = db.Column(db.Text)

    event = db.relationship("Event", backref="enrollments")
    user = db.relationship("User", foreign_keys=[user_id])


class Facility(db.Model):
    __tablename__ = "facilities"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    capacity = db.Column(db.Integer)
    location = db.Column(db.String(200))
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"))

    owner = db.relationship("User", foreign_keys=[owner_id])


class FacilityBooking(db.Model):
    __tablename__ = "facility_bookings"
    id = db.Column(db.Integer, primary_key=True)
    facility_id = db.Column(db.Integer, db.ForeignKey("facilities.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=True)
    start_datetime = db.Column(db.DateTime, nullable=False)
    end_datetime = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.Enum("pending", "approved", "rejected", "cancelled"), default="pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    facility = db.relationship("Facility", backref="bookings")
    user = db.relationship("User", foreign_keys=[user_id])


class Report(db.Model):
    __tablename__ = "reports"
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=True)
    generated_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    report_type = db.Column(db.Enum("attendance", "finance", "feedback", "custom"), nullable=False)
    content = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Payment(db.Model):
    __tablename__ = "payments"
    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey("enrollments.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    amount = db.Column(db.Numeric(10,2), nullable=False)
    gateway = db.Column(db.String(100))
    gateway_payment_id = db.Column(db.String(200))
    status = db.Column(db.Enum("initiated", "success", "failed", "refunded"), default="initiated")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Notification(db.Model):
    __tablename__ = "notifications"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    role = db.Column(db.Enum("student", "faculty", "committee", "all"), nullable=True)
    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean(), default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ---------------------
# Helper utilities
# ---------------------
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def role_required(allowed_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            identity = get_jwt_identity()
            if not identity:
                return jsonify({"msg": "Missing identity"}), 401
            role = identity.get("role")
            if role not in allowed_roles:
                return jsonify({"msg": "Unauthorized"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


# ---------------------
# Auth Routes
# ---------------------
@app.post("/api/auth/signup")
def signup():
    data = request.get_json(force=True)
    if not data:
        return jsonify({"msg": "Invalid payload"}), 400

    email = data.get("email")
    if not email:
        return jsonify({"msg": "Email required"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"msg": "Email already registered"}), 400

    password = data.get("password")
    if not password:
        return jsonify({"msg": "Password required"}), 400

    user = User(
        name=data.get("name", "Unnamed"),
        email=email,
        password_hash=generate_password_hash(password),
        role=data.get("role", "student"),
        dept=data.get("dept")
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({"msg": "User created", "user": {"id": user.id, "email": user.email}}), 201


@app.post("/api/auth/login")
def login():
    data = request.get_json(force=True)
    if not data:
        return jsonify({"msg": "Invalid payload"}), 400

    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify({"msg": "Email and password required"}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"msg": "Invalid credentials"}), 401

    token = create_access_token(identity={"id": user.id, "role": user.role}, expires_delta=timedelta(hours=12))
    user_data = {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "dept": user.dept
    }
    return jsonify({"access_token": token, "user": user_data})


@app.post("/api/auth/logout")
@jwt_required()
def logout():
    # With stateless JWT, frontend just deletes token. Provide endpoint for symmetry.
    return jsonify({"msg": "Logged out"})


@app.get("/api/auth/me")
@jwt_required()
def me():
    identity = get_jwt_identity()
    user = User.query.get(identity["id"])
    if not user:
        return jsonify({"msg": "User not found"}), 404
    user_data = {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "dept": user.dept
    }
    return jsonify({"user": user_data})


# ---------------------
# Event Routes
# ---------------------
@app.get("/api/events")
def get_events():
    # Support filters: status, title, date range, created_by
    args = request.args
    q = Event.query
    if args.get("status"):
        q = q.filter_by(status=args.get("status"))
    if args.get("title"):
        q = q.filter(Event.title.ilike(f"%{args.get('title')}%"))
    if args.get("created_by"):
        q = q.filter_by(created_by=args.get("created_by"))
    # Basic date filtering
    if args.get("start_date"):
        try:
            sd = datetime.fromisoformat(args.get("start_date"))
            q = q.filter(Event.start_datetime >= sd)
        except Exception:
            pass
    events = q.order_by(Event.start_datetime.asc()).all()
    result = []
    for e in events:
        result.append({
            "id": e.id,
            "title": e.title,
            "description": e.description,
            "start_datetime": e.start_datetime.isoformat(),
            "end_datetime": e.end_datetime.isoformat(),
            "venue": e.venue,
            "capacity": e.capacity,
            "price": str(e.price),
            "status": e.status,
            "image_url": f"/api/uploads/{e.image_url}" if e.image_url else None,
            "created_by": e.created_by,
            "created_at": e.created_at.isoformat()
        })
    return jsonify({"events": result})


@app.get("/api/events/<int:event_id>")
def get_event(event_id: int):
    e = Event.query.get_or_404(event_id)
    return jsonify({
        "event": {
            "id": e.id,
            "title": e.title,
            "description": e.description,
            "start_datetime": e.start_datetime.isoformat(),
            "end_datetime": e.end_datetime.isoformat(),
            "venue": e.venue,
            "capacity": e.capacity,
            "price": str(e.price),
            "status": e.status,
            "image_url": f"/api/uploads/{e.image_url}" if e.image_url else None,
            "created_by": e.created_by,
            "created_at": e.created_at.isoformat()
        }
    })


@app.post("/api/events")
@jwt_required()
@role_required(["faculty", "committee"])
def create_event():
    # Accept multipart/form-data (for file) OR JSON
    form = request.form.to_dict()
    data = request.get_json(silent=True) or form
    file = request.files.get("image") or None

    filename = None
    if file and allowed_file(file.filename):
        filename = f"{int(datetime.utcnow().timestamp())}_{secure_filename(file.filename)}"
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

    # parse datetimes
    try:
        start_dt = datetime.fromisoformat(data.get("start_datetime"))
        end_dt = datetime.fromisoformat(data.get("end_datetime"))
    except Exception:
        return jsonify({"msg": "Invalid or missing start_datetime/end_datetime"}), 400

    identity = get_jwt_identity()
    ev = Event(
        title=data.get("title"),
        description=data.get("description"),
        start_datetime=start_dt,
        end_datetime=end_dt,
        venue=data.get("venue"),
        capacity=int(data.get("capacity")) if data.get("capacity") else None,
        price=data.get("price") or 0,
        status=data.get("status") or "published",
        image_url=filename,
        created_by=identity["id"]
    )
    db.session.add(ev)
    db.session.commit()
    return jsonify({"msg": "Event created", "event": {"id": ev.id}}), 201


@app.put("/api/events/<int:event_id>")
@jwt_required()
@role_required(["faculty", "committee"])
def update_event(event_id: int):
    ev = Event.query.get_or_404(event_id)
    identity = get_jwt_identity()
    # Only creator or committee can edit
    if identity["role"] != "committee" and ev.created_by != identity["id"]:
        return jsonify({"msg": "Unauthorized"}), 403

    form = request.form.to_dict()
    data = request.get_json(silent=True) or form
    file = request.files.get("image") or None

    if file and allowed_file(file.filename):
        filename = f"{int(datetime.utcnow().timestamp())}_{secure_filename(file.filename)}"
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
        ev.image_url = filename

    # update fields if present
    for field in ["title", "description", "venue", "status"]:
        if data.get(field) is not None:
            setattr(ev, field, data.get(field))

    if data.get("start_datetime"):
        try:
            ev.start_datetime = datetime.fromisoformat(data.get("start_datetime"))
        except Exception:
            pass
    if data.get("end_datetime"):
        try:
            ev.end_datetime = datetime.fromisoformat(data.get("end_datetime"))
        except Exception:
            pass
    if data.get("capacity"):
        ev.capacity = int(data.get("capacity"))
    if data.get("price"):
        ev.price = data.get("price")

    db.session.commit()
    return jsonify({"msg": "Event updated", "event": {"id": ev.id}})


@app.delete("/api/events/<int:event_id>")
@jwt_required()
@role_required(["faculty", "committee"])
def delete_event(event_id: int):
    ev = Event.query.get_or_404(event_id)
    identity = get_jwt_identity()
    if identity["role"] != "committee" and ev.created_by != identity["id"]:
        return jsonify({"msg": "Unauthorized"}), 403
    db.session.delete(ev)
    db.session.commit()
    return jsonify({"msg": "Event deleted"})


@app.post("/api/events/<int:event_id>/image")
@jwt_required()
def upload_event_image(event_id: int):
    ev = Event.query.get_or_404(event_id)
    identity = get_jwt_identity()
    if identity["role"] not in ["faculty", "committee"] and ev.created_by != identity["id"]:
        return jsonify({"msg": "Unauthorized"}), 403
    file = request.files.get("file") or request.files.get("image")
    if not file or not allowed_file(file.filename):
        return jsonify({"msg": "No valid file provided"}), 400
    filename = f"{int(datetime.utcnow().timestamp())}_{secure_filename(file.filename)}"
    file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
    ev.image_url = filename
    db.session.commit()
    return jsonify({"msg": "Image uploaded", "image_url": f"/api/uploads/{filename}"}), 201


@app.get("/api/events/statistics")
@jwt_required()
def event_statistics():
    # Very simple stats: total events, total enrollments, etc.
    total_events = Event.query.count()
    total_enrollments = Enrollment.query.count()
    upcoming = Event.query.filter(Event.start_datetime >= datetime.utcnow()).count()
    return jsonify({
        "statistics": {
            "total_events": total_events,
            "total_enrollments": total_enrollments,
            "upcoming_events": upcoming
        }
    })


# ---------------------
# Enrollment Routes
# ---------------------
@app.get("/api/enrollments")
@jwt_required()
def list_enrollments():
    args = request.args
    q = Enrollment.query
    if args.get("status"):
        q = q.filter_by(status=args.get("status"))
    if args.get("event_id"):
        q = q.filter_by(event_id=int(args.get("event_id")))
    if args.get("user_id"):
        q = q.filter_by(user_id=int(args.get("user_id")))
    enrolls = q.order_by(Enrollment.applied_at.desc()).all()
    out = []
    for r in enrolls:
        out.append({
            "id": r.id,
            "event_id": r.event_id,
            "user_id": r.user_id,
            "applied_at": r.applied_at.isoformat(),
            "status": r.status,
            "ticket_id": r.ticket_id,
            "payment_status": r.payment_status,
            "approved_by": r.approved_by,
            "approval_note": r.approval_note
        })
    return jsonify({"enrollments": out})


@app.get("/api/enrollments/<int:enroll_id>")
@jwt_required()
def get_enrollment(enroll_id: int):
    r = Enrollment.query.get_or_404(enroll_id)
    return jsonify({"enrollment": {
        "id": r.id,
        "event_id": r.event_id,
        "user_id": r.user_id,
        "applied_at": r.applied_at.isoformat(),
        "status": r.status,
        "ticket_id": r.ticket_id,
        "payment_status": r.payment_status,
        "approved_by": r.approved_by,
        "approval_note": r.approval_note
    }})


@app.post("/api/enrollments")
@jwt_required()
def create_enrollment():
    data = request.get_json(force=True)
    if not data or not data.get("event_id"):
        return jsonify({"msg": "event_id required"}), 400
    identity = get_jwt_identity()
    # prevent double enrollment (optional)
    existing = Enrollment.query.filter_by(event_id=data["event_id"], user_id=identity["id"]).first()
    if existing:
        return jsonify({"msg": "Already applied", "enrollment_id": existing.id}), 200
    enrol = Enrollment(event_id=data["event_id"], user_id=identity["id"])
    db.session.add(enrol)
    db.session.commit()
    return jsonify({"msg": "Enrollment submitted", "enrollment": {"id": enrol.id}}), 201


@app.post("/api/enrollments/approve")
@jwt_required()
@role_required(["faculty", "committee"])
def approve_enrollment():
    data = request.get_json(force=True)
    eid = data.get("id")
    if not eid:
        return jsonify({"msg": "id required"}), 400
    e = Enrollment.query.get_or_404(eid)
    e.status = "approved"
    identity = get_jwt_identity()
    e.approved_by = identity["id"]
    db.session.commit()
    return jsonify({"msg": "Enrollment approved", "enrollment": {"id": e.id, "status": e.status}})


@app.post("/api/enrollments/<int:enrollment_id>/cancel")
@jwt_required()
def cancel_enrollment(enrollment_id: int):
    e = Enrollment.query.get_or_404(enrollment_id)
    identity = get_jwt_identity()
    # allow user or admin to cancel
    if identity["role"] != "committee" and e.user_id != identity["id"]:
        return jsonify({"msg": "Unauthorized"}), 403
    e.status = "cancelled"
    db.session.commit()
    return jsonify({"msg": "Enrollment cancelled", "enrollment": {"id": e.id}})


# ---------------------
# Facilities Routes
# ---------------------
@app.get("/api/facilities")
def list_facilities():
    facs = Facility.query.all()
    out = []
    for f in facs:
        out.append({
            "id": f.id,
            "name": f.name,
            "description": f.description,
            "capacity": f.capacity,
            "location": f.location,
            "owner_id": f.owner_id
        })
    return jsonify({"facilities": out})


@app.get("/api/facilities/<int:facility_id>")
def get_facility(facility_id: int):
    f = Facility.query.get_or_404(facility_id)
    return jsonify({"facility": {
        "id": f.id,
        "name": f.name,
        "description": f.description,
        "capacity": f.capacity,
        "location": f.location,
        "owner_id": f.owner_id
    }})


@app.post("/api/facilities")
@jwt_required()
@role_required(["faculty", "committee"])
def create_facility():
    data = request.get_json(force=True)
    if not data or not data.get("name"):
        return jsonify({"msg": "name required"}), 400
    identity = get_jwt_identity()
    f = Facility(
        name=data["name"],
        description=data.get("description"),
        capacity=data.get("capacity"),
        location=data.get("location"),
        owner_id=identity["id"]
    )
    db.session.add(f)
    db.session.commit()
    return jsonify({"msg": "Facility created", "facility": {"id": f.id}}), 201


@app.put("/api/facilities/<int:facility_id>")
@jwt_required()
@role_required(["faculty", "committee"])
def update_facility(facility_id: int):
    f = Facility.query.get_or_404(facility_id)
    data = request.get_json(force=True)
    for key in ("name", "description", "capacity", "location"):
        if data.get(key) is not None:
            setattr(f, key, data.get(key))
    db.session.commit()
    return jsonify({"msg": "Facility updated", "facility": {"id": f.id}})


@app.delete("/api/facilities/<int:facility_id>")
@jwt_required()
@role_required(["faculty", "committee"])
def delete_facility(facility_id: int):
    f = Facility.query.get_or_404(facility_id)
    db.session.delete(f)
    db.session.commit()
    return jsonify({"msg": "Facility deleted"})


# ---------------------
# Facility Bookings
# ---------------------
@app.get("/api/facility-bookings")
@jwt_required()
def list_bookings():
    args = request.args
    q = FacilityBooking.query
    if args.get("facility_id"):
        q = q.filter_by(facility_id=int(args.get("facility_id")))
    if args.get("status"):
        q = q.filter_by(status=args.get("status"))
    bookings = q.order_by(FacilityBooking.created_at.desc()).all()
    out = []
    for b in bookings:
        out.append({
            "id": b.id,
            "facility_id": b.facility_id,
            "facility": {"id": b.facility.id, "name": b.facility.name} if b.facility else None,
            "user_id": b.user_id,
            "event_id": b.event_id,
            "start_datetime": b.start_datetime.isoformat(),
            "end_datetime": b.end_datetime.isoformat(),
            "status": b.status,
            "created_at": b.created_at.isoformat()
        })
    return jsonify({"bookings": out})


@app.get("/api/facility-bookings/<int:booking_id>")
@jwt_required()
def get_booking(booking_id: int):
    b = FacilityBooking.query.get_or_404(booking_id)
    return jsonify({"booking": {
        "id": b.id,
        "facility_id": b.facility_id,
        "user_id": b.user_id,
        "event_id": b.event_id,
        "start_datetime": b.start_datetime.isoformat(),
        "end_datetime": b.end_datetime.isoformat(),
        "status": b.status
    }})


@app.post("/api/facility-bookings")
@jwt_required()
def create_booking():
    data = request.get_json(force=True)
    required = ("facility_id", "start_datetime", "end_datetime")
    for r in required:
        if not data.get(r):
            return jsonify({"msg": f"{r} required"}), 400
    try:
        sd = datetime.fromisoformat(data["start_datetime"])
        ed = datetime.fromisoformat(data["end_datetime"])
    except Exception:
        return jsonify({"msg": "Invalid datetime format"}), 400
    identity = get_jwt_identity()
    b = FacilityBooking(
        facility_id=int(data["facility_id"]),
        user_id=identity["id"],
        event_id=data.get("event_id"),
        start_datetime=sd,
        end_datetime=ed
    )
    db.session.add(b)
    db.session.commit()
    return jsonify({"msg": "Booking created", "booking": {"id": b.id}}), 201


@app.post("/api/facility-bookings/<int:booking_id>/approve")
@jwt_required()
@role_required(["faculty", "committee"])
def approve_booking(booking_id: int):
    data = request.get_json(force=True) or {}
    approved = data.get("approved", True)
    b = FacilityBooking.query.get_or_404(booking_id)
    b.status = "approved" if approved else "rejected"
    db.session.commit()
    return jsonify({"msg": "Booking updated", "booking": {"id": b.id, "status": b.status}})


@app.post("/api/facility-bookings/<int:booking_id>/cancel")
@jwt_required()
def cancel_booking(booking_id: int):
    b = FacilityBooking.query.get_or_404(booking_id)
    identity = get_jwt_identity()
    if identity["role"] != "committee" and b.user_id != identity["id"]:
        return jsonify({"msg": "Unauthorized"}), 403
    b.status = "cancelled"
    db.session.commit()
    return jsonify({"msg": "Booking cancelled", "booking": {"id": b.id}})


# ---------------------
# Notifications
# ---------------------
@app.get("/api/notifications")
@jwt_required()
def list_notifications():
    args = request.args
    identity = get_jwt_identity()
    user_id = args.get("user_id") or identity["id"]
    # return both user-specific and role/all notifications
    role = identity.get("role")
    notifs = Notification.query.filter(
        (Notification.user_id == user_id) | (Notification.role == role) | (Notification.role == "all")
    ).order_by(Notification.created_at.desc()).all()
    out = []
    for n in notifs:
        out.append({
            "id": n.id,
            "user_id": n.user_id,
            "role": n.role,
            "title": n.title,
            "message": n.message,
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat()
        })
    return jsonify({"notifications": out})


@app.post("/api/notifications/mark-read")
@jwt_required()
def mark_notifications_read():
    data = request.get_json(force=True) or {}
    ids = data.get("ids", [])
    if not isinstance(ids, list):
        return jsonify({"msg": "ids must be a list"}), 400
    Notification.query.filter(Notification.id.in_(ids)).update({"is_read": True}, synchronize_session="fetch")
    db.session.commit()
    return jsonify({"msg": "Marked read"})


# ---------------------
# Payments (stubs)
# ---------------------
@app.get("/api/payments")
@jwt_required()
def list_payments():
    args = request.args
    q = Payment.query
    if args.get("user_id"):
        q = q.filter_by(user_id=int(args.get("user_id")))
    payments = q.order_by(Payment.created_at.desc()).all()
    out = []
    for p in payments:
        out.append({
            "id": p.id,
            "enrollment_id": p.enrollment_id,
            "user_id": p.user_id,
            "amount": str(p.amount),
            "gateway": p.gateway,
            "status": p.status,
            "created_at": p.created_at.isoformat()
        })
    return jsonify({"payments": out})


@app.post("/api/payments")
@jwt_required()
def create_payment():
    data = request.get_json(force=True)
    required = ("enrollment_id", "amount")
    for r in required:
        if not data.get(r):
            return jsonify({"msg": f"{r} required"}), 400
    identity = get_jwt_identity()
    p = Payment(
        enrollment_id=int(data["enrollment_id"]),
        user_id=identity["id"],
        amount=data["amount"],
        gateway=data.get("gateway"),
        gateway_payment_id=data.get("gateway_payment_id"),
        status=data.get("status", "initiated")
    )
    db.session.add(p)
    db.session.commit()
    return jsonify({"msg": "Payment created", "payment": {"id": p.id}}), 201


# ---------------------
# Reports (simple / export)
# ---------------------
@app.get("/api/reports")
@jwt_required()
def list_reports():
    args = request.args
    q = Report.query
    if args.get("event_id"):
        q = q.filter_by(event_id=int(args.get("event_id")))
    reports = q.order_by(Report.created_at.desc()).all()
    out = []
    for r in reports:
        out.append({
            "id": r.id,
            "event_id": r.event_id,
            "generated_by": r.generated_by,
            "report_type": r.report_type,
            "content": r.content,
            "created_at": r.created_at.isoformat()
        })
    return jsonify({"reports": out})


@app.post("/api/reports/export")
@jwt_required()
def export_report():
    data = request.get_json(force=True) or {}
    export_type = data.get("type", "txt")  # 'txt', 'pdf', 'doc' -- doc requires python-docx
    content = data.get("content", "No content provided")
    filename_base = data.get("filename", f"report_{int(datetime.utcnow().timestamp())}")
    if export_type == "txt":
        bio = BytesIO()
        bio.write(content.encode("utf-8"))
        bio.seek(0)
        return send_file(bio, download_name=f"{filename_base}.txt", as_attachment=True)
    elif export_type == "pdf":
        if not REPORTLAB_AVAILABLE:
            return jsonify({"msg": "PDF export not available, reportlab missing"}), 500
        bio = BytesIO()
        c = canvas.Canvas(bio, pagesize=letter)
        # very simple layout
        width, height = letter
        c.setFont("Helvetica", 12)
        y = height - 50
        for line in content.splitlines():
            c.drawString(40, y, line[:1000])
            y -= 16
            if y < 40:
                c.showPage()
                y = height - 50
        c.save()
        bio.seek(0)
        return send_file(bio, download_name=f"{filename_base}.pdf", as_attachment=True)
    else:
        return jsonify({"msg": f"Export type {export_type} not supported"}), 400


# ---------------------
# AI Chatbot route (Gemini or fallback)
# ---------------------
@app.post("/api/chat")
def chat():
    data = request.get_json(force=True) or {}
    message = data.get("message", "")
    if not message:
        return jsonify({"reply": "Please provide a message"}), 400

    # Try real generative API if available
    if GENAI_AVAILABLE and GEMINI_API_KEY:
        try:
            # Example usage - adjust to the actual client usage in your environment
            # This code depends on google-generativeai version and available functions.
            response = genai.generate_text(model="models/text-bison-001", input=message)
            # response structure may vary: adjust if needed
            reply = response.text if hasattr(response, "text") else str(response)
            return jsonify({"reply": reply})
        except Exception as ex:
            # Fallback to simple reply
            return jsonify({"reply": f"[gemini error fallback] I heard: {message}"}), 200
    # Fallback simple bot
    reply = f"I heard: {message}. (This is a fallback response from the backend. Configure GEMINI_API_KEY for real AI replies.)"
    return jsonify({"reply": reply})


# ---------------------
# Serve uploaded files
# ---------------------
@app.get("/api/uploads/<path:filename>")
def serve_uploads(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename, as_attachment=False)


# ---------------------
# Health / debug helpers
# ---------------------
@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()})


# ---------------------
# Create DB + run
# ---------------------
if __name__ == "__main__":
    # Create DB tables (only for dev). For prod use migrations (Flask-Migrate/Alembic)
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=True)
