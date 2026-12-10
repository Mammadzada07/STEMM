import os, random, json, io, math, uuid, re, secrets, hashlib, smtplib, shutil, csv
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime, timedelta, date
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event, inspect, text, TypeDecorator
from werkzeug.security import check_password_hash as werkzeug_check_password_hash
from werkzeug.utils import secure_filename
from werkzeug.middleware.proxy_fix import ProxyFix
from functools import wraps
import bcrypt

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    import pandas as pd
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
IS_VERCEL = bool(os.environ.get("VERCEL"))
UPLOAD_FOLDER = "/tmp/uploads" if IS_VERCEL else os.path.join(BASE_DIR, "instance", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

DEFAULT_PASSWORD = "Test@1234"
ADMIN_SEED_PASSWORD = "Admin@1234"
DEFAULT_PASSWORDS = (DEFAULT_PASSWORD, ADMIN_SEED_PASSWORD)  # every known initial password
ADMIN_LEGACY_PASSWORD = "123456789"  # initial password baked into the bundled admin row (admin only)
ADMIN_DEFAULT_PASSWORDS = DEFAULT_PASSWORDS + (ADMIN_LEGACY_PASSWORD,)


def default_passwords_for_role(role):
    """Known initial passwords for a role. Admin additionally includes its legacy bundled password."""
    return ADMIN_DEFAULT_PASSWORDS if str(role or "").lower() == "admin" else DEFAULT_PASSWORDS


def validate_password_policy(password, user=None, disallow_current=True):
    """Enforce password complexity and anti-reuse security policy."""
    pw = str(password or "")
    if len(pw) < 8:
        return False, "Password must be at least 8 characters long."
    if len(pw.encode("utf-8")) > 72:
        return False, "Password must be at most 72 bytes long."
    if re.search(r"\s", pw):
        return False, "Password must not contain spaces."
    if not re.search(r"[A-Z]", pw):
        return False, "Password must include at least one uppercase letter (A-Z)."
    if not re.search(r"[a-z]", pw):
        return False, "Password must include at least one lowercase letter (a-z)."
    if not re.search(r"[0-9]", pw):
        return False, "Password must include at least one number (0-9)."
    if not re.search(r"[^A-Za-z0-9\s]", pw):
        return False, "Password must include at least one special character (e.g. !@#$%^&*)."

    if user is not None:
        if pw in default_passwords_for_role(user.role):
            return False, "Password cannot be a default system password."
        if disallow_current and user.password_hash and check_password_hash(user.password_hash, pw):
            return False, "New password must be different from your current password."
        email_local = (user.email or "").split("@")[0].strip().lower()
        if len(email_local) >= 3 and email_local in pw.lower():
            return False, "Password must not contain your email username."

    return True, None
PREDEFINED_ROLE_EMAILS = (
    "admin@karabakh.edu.az",
    "m100224@teacher.test.edu.az",
    "s109727@student.test.edu.az",
)
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
AZ_TO_EN_DAY = {
    "bazar ertəsi": "Monday",
    "çərşənbə axşamı": "Tuesday",
    "çərşənbə": "Wednesday",
    "cümə axşamı": "Thursday",
    "cümə": "Friday",
    "şənbə": "Saturday",
    "bazar": "Sunday",
}


# ─────────────── PASSWORD HASHING (BCRYPT + SCRYPT/WERKZEUG COMPATIBILITY) ───────────────
def generate_password_hash(password: str) -> str:
    """Hashes all newly created or reset passwords using bcrypt ($2b$...)."""
    raw = str(password or "").encode("utf-8")
    return bcrypt.hashpw(raw, bcrypt.gensalt()).decode("utf-8")


def check_password_hash(pwhash: str, password: str) -> bool:
    """Seamlessly verifies BOTH bcrypt ($2b$/$2a$/$2y$) and Werkzeug (scrypt:/pbkdf2:) hashes."""
    if not pwhash or password is None:
        return False
    pwhash_str = str(pwhash)
    raw_pw = str(password)
    if pwhash_str.startswith(("$2b$", "$2a$", "$2y$")):
        try:
            return bcrypt.checkpw(raw_pw.encode("utf-8"), pwhash_str.encode("utf-8"))
        except Exception:
            return False
    try:
        return werkzeug_check_password_hash(pwhash_str, raw_pw)
    except Exception:
        return False


def split_atomic_name(full_name="", first_name="", last_name=""):
    """Splits a full name into atomic (first_name, last_name, full_name) components."""
    fn = str(first_name or "").strip()
    ln = str(last_name or "").strip()
    full = str(full_name or "").strip()
    if fn or ln:
        if not ln and " " in fn:
            parts = fn.split()
            fn = " ".join(parts[:-1])
            ln = parts[-1]
        elif not ln:
            ln = "-"
        full = f"{fn} {ln}".strip() if ln != "-" else fn
        return fn, ln, full
    if not full:
        return "User", "-", "User"
    parts = full.split()
    if len(parts) == 1:
        return parts[0], "-", parts[0]
    if parts[0].lower() in ("dr.", "prof.", "assoc.", "assist.") and len(parts) >= 3:
        return " ".join(parts[:-1]), parts[-1], full
    return parts[0], " ".join(parts[1:]), full


def probe_postgres_reachable(pg_uri: str) -> bool:
    """Quickly checks whether the configured PostgreSQL server is reachable."""
    try:
        import psycopg2
        conn = psycopg2.connect(pg_uri, connect_timeout=3)
        conn.close()
        return True
    except Exception:
        return False


ACTIVE_DB_ENGINE = "sqlite"
BUNDLED_SQLITE_DB_PATH = os.path.join(BASE_DIR, "instance", "smart_timetable.db")
SQLITE_DB_PATH = "/tmp/smart_timetable.db" if IS_VERCEL else BUNDLED_SQLITE_DB_PATH


DB_URL_ENV_VARS = ("DATABASE_URL", "POSTGRES_URL", "POSTGRES_PRISMA_URL", "POSTGRES_URL_NON_POOLING", "NEON_DATABASE_URL")
DB_ENV_VAR_USED = None
IS_PRODUCTION_HOST = bool(os.environ.get("VERCEL") or os.environ.get("RENDER"))


def resolve_database_uri() -> str:
    """
    DB configuration (first configured variable wins):
      DATABASE_URL -> POSTGRES_URL -> POSTGRES_URL_NON_POOLING -> NEON_DATABASE_URL  (postgres:// -> postgresql://)
    - Production hosts (Vercel/Render) with a PostgreSQL URL: ALWAYS PostgreSQL. No reachability probe and
      no SQLite fallback, so the ephemeral /tmp SQLite copy is never used (it would silently lose data).
    - Local dev: PostgreSQL if reachable, otherwise instance/smart_timetable.db.
    - No URL at all: SQLite (/tmp copy of the bundled DB on Vercel; ephemeral - data will not persist).
    """
    global ACTIVE_DB_ENGINE, DB_ENV_VAR_USED
    for var in DB_URL_ENV_VARS:
        raw_url = os.environ.get(var, "").strip()
        if not raw_url:
            continue
        if raw_url.startswith("postgres://") or raw_url.startswith("postgres+"):
            raw_url = re.sub(r"^postgres(?:\+[a-z0-9_]+)?://", "postgresql+psycopg2://", raw_url)
        elif raw_url.startswith("postgresql://") or raw_url.startswith("postgresql+"):
            raw_url = re.sub(r"^postgresql(?:\+[a-z0-9_]+)?://", "postgresql+psycopg2://", raw_url)
        if raw_url.startswith("postgresql+psycopg2://"):
            # psycopg2 rejects Vercel's extra "supa" query parameter
            raw_url = re.sub(r"([?&])(?:supa|pgbouncer)=[^&]*&?", r"\1", raw_url)
            raw_url = re.sub(r"([?&])(?:supa|pgbouncer)=[^&]*&?", r"\1", raw_url).rstrip("?&")
            probe_uri = re.sub(r"^postgresql\+[a-z0-9_]+://", "postgresql://", raw_url)
            if IS_PRODUCTION_HOST or probe_postgres_reachable(probe_uri):
                ACTIVE_DB_ENGINE = "postgresql"
                DB_ENV_VAR_USED = var
                return raw_url
            print(f"[DB][WARN] PostgreSQL from {var} is NOT reachable; falling back to local SQLite.")
        elif raw_url.startswith("sqlite:"):
            ACTIVE_DB_ENGINE = "sqlite"
            DB_ENV_VAR_USED = var
            return raw_url
    ACTIVE_DB_ENGINE = "sqlite"
    if IS_VERCEL:
        print("[DB][WARN] No PostgreSQL URL configured on Vercel: using ephemeral /tmp SQLite. Data (incl. password changes) will NOT persist.")
        os.makedirs("/tmp", exist_ok=True)
        if not os.path.exists(SQLITE_DB_PATH) and os.path.exists(BUNDLED_SQLITE_DB_PATH):
            shutil.copy2(BUNDLED_SQLITE_DB_PATH, SQLITE_DB_PATH)
        return "sqlite:////tmp/smart_timetable.db"
    os.makedirs(os.path.dirname(SQLITE_DB_PATH), exist_ok=True)
    return f"sqlite:///{SQLITE_DB_PATH}"

app = Flask(__name__, instance_path="/tmp" if IS_VERCEL else None)
SECRET_KEY_FROM_ENV = bool(os.environ.get("SECRET_KEY"))
app.secret_key = os.environ.get("SECRET_KEY") or "stemm-fixed-production-secret-key-2026"
app.config["SECRET_KEY"] = app.secret_key
app.config["SQLALCHEMY_DATABASE_URI"] = resolve_database_uri()
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True, "pool_recycle": 300}
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = bool(os.environ.get("VERCEL") or os.environ.get("RENDER"))
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=7)
# Trust the reverse proxy (Vercel/Render) so request.scheme/host reflect HTTPS and cookies are accepted
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

db = SQLAlchemy(app)

with app.app_context():
    if db.engine.dialect.name == "sqlite":
        @event.listens_for(db.engine, "connect")
        def _set_sqlite_pragma(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()


class FlexibleDateType(TypeDecorator):
    """
    Dialect-safe DATE column type:
    - Sends native datetime.date objects to PostgreSQL / SQLite (accepting either date or 'YYYY-MM-DD' strings).
    - Returns ISO 'YYYY-MM-DD' strings to Python/Jinja for consistent display and comparison.
    """
    impl = db.Date
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None or value == "":
            return None
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        s = str(value).strip()[:10]
        try:
            return datetime.strptime(s, "%Y-%m-%d").date()
        except ValueError:
            return None

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if hasattr(value, "isoformat"):
            return value.isoformat()[:10]
        return str(value)[:10]


# ─────────────── UNIFIED RELATIONAL MODELS (SQL DUMP + MILESTONE 1 & 2) ───────────────
class University(db.Model):
    __tablename__ = "university"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    domain = db.Column(db.String(100), unique=True, nullable=False)
    address = db.Column(db.String(300))
    founded = db.Column(db.Integer)


class Faculty(db.Model):
    __tablename__ = "faculty"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), unique=True, nullable=False)
    code = db.Column(db.String(30), nullable=True)
    university_id = db.Column(db.Integer, db.ForeignKey("university.id"), nullable=True)


class Major(db.Model):
    __tablename__ = "major"
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(10), unique=True, nullable=True)  # NULL for majors that have no group yet
    name = db.Column(db.String(150), nullable=False)
    faculty = db.Column(db.String(100), nullable=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id"), nullable=True)
    faculty_obj = db.relationship("Faculty", foreign_keys=[faculty_id], lazy="joined")


class Group(db.Model):
    """Academic Group entity synced with smart_timetable_postgres.sql ("group")."""
    __tablename__ = "group"
    __table_args__ = (
        db.CheckConstraint("size > 0", name="ck_group_size_positive"),
    )
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.synonym("id")
    name = db.Column(db.String(50), nullable=False)
    group_name = db.synonym("name")
    year = db.Column(db.Integer, default=1)
    academic_year = db.synonym("year")
    size = db.Column(db.Integer, default=25)
    student_count = db.synonym("size")
    university_id = db.Column(db.Integer, db.ForeignKey("university.id"))
    major_id = db.Column(db.Integer, db.ForeignKey("major.id"), nullable=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id"), nullable=True)
    major = db.Column(db.String(100), nullable=True, default="Kompüter elmləri")
    shift = db.Column(db.String(50), nullable=True, default="Səhər")
    faculty_name = db.Column(db.String(200), nullable=True)
    major_rel = db.relationship("Major", foreign_keys=[major_id], lazy="joined")
    faculty = db.relationship("Faculty", foreign_keys=[faculty_id], lazy="joined")

    def __init__(self, **kwargs):
        if kwargs.get("major_id") and not kwargs.get("major"):
            try:
                m_obj = db.session.get(Major, int(kwargs["major_id"]))
                if m_obj:
                    kwargs["major"] = m_obj.name
                    if not kwargs.get("faculty_id") and m_obj.faculty_id:
                        kwargs["faculty_id"] = m_obj.faculty_id
            except Exception:
                pass
        if kwargs.get("faculty_id") and not kwargs.get("faculty_name"):
            try:
                f_obj = db.session.get(Faculty, int(kwargs["faculty_id"]))
                if f_obj:
                    kwargs["faculty_name"] = f_obj.name
            except Exception:
                pass
        super().__init__(**kwargs)


AcademicGroup = Group


class User(db.Model):
    """User entity synced with smart_timetable_postgres.sql ("user")."""
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.synonym("id")
    full_name = db.Column(db.String(200), nullable=False, default="User")
    email = db.Column(db.String(200), unique=True, nullable=False)
    password_hash = db.Column(db.String(300), nullable=False)
    password = db.synonym("password_hash")
    role = db.Column(db.String(20), nullable=False)  # student / teacher / admin
    university_id = db.Column(db.Integer, db.ForeignKey("university.id"))
    department = db.Column(db.String(100))
    year = db.Column(db.Integer)
    avatar_initials = db.Column(db.String(5))
    group_id = db.Column(db.Integer, db.ForeignKey("group.id", ondelete="SET NULL"), nullable=True)
    code = db.Column(db.String(10), unique=True, nullable=True)
    father_name = db.Column(db.String(100), nullable=True)
    gender = db.Column(db.String(1), nullable=True)
    birth_date = db.Column(FlexibleDateType(), nullable=True)
    phone = db.Column(db.String(30), nullable=True)
    major_id = db.Column(db.Integer, db.ForeignKey("major.id"), nullable=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=True)
    first_name = db.Column(db.String(100), nullable=True, default="User")
    last_name = db.Column(db.String(100), nullable=True, default="-")
    max_hours = db.Column(db.Integer, default=18)
    employment_type = db.Column(db.String(20), nullable=True)   # full_time / part_time (teachers only)
    academic_title = db.Column(db.String(50), nullable=True)    # Adi müəllim / Baş müəllim / Dosent / Professor
    specialty = db.Column(db.String(100), nullable=True)        # ixtisas / subject area (teachers only)
    must_change_password = db.Column(db.Boolean, default=False, nullable=False)  # forced change after default/reset password
    major_rel = db.relationship("Major", foreign_keys=[major_id], lazy="joined")
    faculty = db.relationship("Faculty", foreign_keys=[faculty_id], lazy="joined")
    group = db.relationship("Group", foreign_keys=[group_id], lazy="joined")

    def __init__(self, **kwargs):
        fn, ln, full = split_atomic_name(
            full_name=kwargs.get("full_name", ""),
            first_name=kwargs.get("first_name", ""),
            last_name=kwargs.get("last_name", ""),
        )
        kwargs["first_name"] = fn
        kwargs["last_name"] = ln
        kwargs["full_name"] = full
        if "role" in kwargs and kwargs["role"]:
            kwargs["role"] = str(kwargs["role"]).strip().lower()
        super().__init__(**kwargs)

    def sync_name_fields(self, full_name=None, first_name=None, last_name=None):
        fn, ln, full = split_atomic_name(
            full_name=full_name if full_name is not None else self.full_name,
            first_name=first_name if first_name is not None else "",
            last_name=last_name if last_name is not None else "",
        )
        self.first_name = fn
        self.last_name = ln
        self.full_name = full


class Course(db.Model):
    """Course entity synced with smart_timetable_postgres.sql (non-unique code for teacher sections)."""
    __tablename__ = "course"
    __table_args__ = (
        db.CheckConstraint("credits > 0", name="ck_course_credits_positive"),
    )
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.synonym("id")
    code = db.Column(db.String(20), nullable=False)
    course_code = db.synonym("code")
    name = db.Column(db.String(200), nullable=False)
    course_name = db.synonym("name")
    credits = db.Column(db.Integer, nullable=False, default=3)
    is_lab = db.Column(db.Boolean, default=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    university_id = db.Column(db.Integer, db.ForeignKey("university.id"))
    color = db.Column(db.String(20), default="#0f8f5f")
    faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id"), nullable=True)
    department = db.Column(db.String(120), nullable=True, default="Kompüter elmləri")
    lecture_hours = db.Column(db.Integer, default=2)
    lab_hours = db.Column(db.Integer, default=2)
    lab_teacher_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    provider_faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id"), nullable=True)
    subject_specialty = db.Column(db.String(100), nullable=True)
    faculty = db.relationship("Faculty", foreign_keys=[faculty_id], lazy="joined")
    provider_faculty = db.relationship("Faculty", foreign_keys=[provider_faculty_id], lazy="joined")
    teacher = db.relationship("User", foreign_keys=[teacher_id], lazy="joined")


class TeacherFaculty(db.Model):
    """Which faculty/faculties a teacher teaches at (table teacher_faculty)."""
    __tablename__ = "teacher_faculty"
    teacher_id = db.Column(db.Integer, db.ForeignKey("user.id"), primary_key=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id"), primary_key=True)
    teacher = db.relationship("User", foreign_keys=[teacher_id], lazy="select")
    faculty = db.relationship("Faculty", foreign_keys=[faculty_id], lazy="joined")


class TeachingAssignment(db.Model):
    """Teacher - course - group link (table teaching_assignment). group_id NULL = group not specified."""
    __tablename__ = "teaching_assignment"
    __table_args__ = (
        db.Index("ix_ta_teacher", "teacher_id"),
        db.Index("ix_ta_group", "group_id"),
    )
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)
    group_id = db.Column(db.Integer, db.ForeignKey("group.id"), nullable=True)
    faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id"), nullable=False)
    teacher = db.relationship("User", foreign_keys=[teacher_id], lazy="select")
    course = db.relationship("Course", foreign_keys=[course_id], lazy="joined")
    group = db.relationship("Group", foreign_keys=[group_id], lazy="joined")
    faculty = db.relationship("Faculty", foreign_keys=[faculty_id], lazy="joined")


class Room(db.Model):
    """Room entity synced with smart_timetable_postgres.sql."""
    __tablename__ = "room"
    __table_args__ = (
        db.CheckConstraint("capacity > 0", name="ck_room_capacity_positive"),
    )
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.synonym("id")
    name = db.Column(db.String(50), nullable=False)
    room_number = db.synonym("name")
    capacity = db.Column(db.Integer, nullable=False, default=30)
    is_lab = db.Column(db.Boolean, default=False)
    university_id = db.Column(db.Integer, db.ForeignKey("university.id"))
    building = db.Column(db.String(100), nullable=True, default="Main Building")
    room_type = db.Column(db.String(50), nullable=True, default="Mühazirə")
    faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id"), nullable=True)
    faculty = db.relationship("Faculty", foreign_keys=[faculty_id], lazy="joined")

    def __init__(self, **kwargs):
        if not kwargs.get("building"):
            r_num = str(kwargs.get("name") or kwargs.get("room_number") or "")
            if "-" in r_num and r_num.split("-")[0].isalpha():
                kwargs["building"] = f"Building {r_num.split('-')[0].upper()}"
            elif "lab" in r_num.lower():
                kwargs["building"] = "Laboratory Block"
            else:
                kwargs["building"] = "Main Building"
        super().__init__(**kwargs)


class Timeslot(db.Model):
    """Normalized TIMESLOT entity seeded with the 6 dataset lesson slots."""
    __tablename__ = "timeslot"
    __table_args__ = (
        db.UniqueConstraint("start_time", "end_time", name="uq_timeslot_start_end"),
    )
    id = db.Column(db.Integer, primary_key=True)
    timeslot_id = db.synonym("id")
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10), nullable=False)
    slot_label = db.Column(db.String(80), nullable=False)


DEFAULT_TIMESLOTS = [
    ("08:30", "09:50", "Slot 1 (08:30–09:50)"),
    ("10:00", "11:20", "Slot 2 (10:00–11:20)"),
    ("11:30", "12:50", "Slot 3 (11:30–12:50)"),
    ("13:30", "14:50", "Slot 4 (13:30–14:50)"),
    ("15:00", "16:20", "Slot 5 (15:00–16:20)"),
    ("16:30", "17:50", "Slot 6 (16:30–17:50)"),
]


def get_or_create_timeslot(start_time: str, end_time: str, slot_label: str = None) -> Timeslot:
    st = str(start_time or "08:30").strip()[:5]
    et = str(end_time or "09:50").strip()[:5]
    ts = Timeslot.query.filter_by(start_time=st, end_time=et).first()
    if not ts:
        label = (slot_label or "").strip() or f"Slot ({st}–{et})"
        ts = Timeslot(start_time=st, end_time=et, slot_label=label)
        db.session.add(ts)
        db.session.flush()
    return ts


class TeacherAvailability(db.Model):
    """TEACHER_AVAILABILITY entity linked to user and timeslot."""
    __tablename__ = "teacher_availability"
    __table_args__ = (
        db.UniqueConstraint("teacher_id", "day", "start_time", "end_time", name="uq_teacher_availability_day_time"),
    )
    id = db.Column(db.Integer, primary_key=True)
    availability_id = db.synonym("id")
    teacher_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    day = db.Column(db.String(20), nullable=False)
    day_of_week = db.synonym("day")
    timeslot_id = db.Column(db.Integer, db.ForeignKey("timeslot.id", ondelete="SET NULL"), nullable=True)
    start_time = db.Column(db.String(10), nullable=False, default="08:30")
    end_time = db.Column(db.String(10), nullable=False, default="17:50")
    availability_status = db.Column(db.String(20), default="available")
    notes = db.Column(db.String(300), nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    timeslot = db.relationship("Timeslot", foreign_keys=[timeslot_id], lazy="joined")

    def __init__(self, **kwargs):
        ts_id = kwargs.get("timeslot_id")
        st = kwargs.get("start_time")
        et = kwargs.get("end_time")
        if ts_id and (not st or not et):
            ts_obj = db.session.get(Timeslot, int(ts_id))
            if ts_obj:
                kwargs["start_time"] = ts_obj.start_time
                kwargs["end_time"] = ts_obj.end_time
        elif not ts_id and st and et:
            ts_obj = Timeslot.query.filter_by(start_time=str(st)[:5], end_time=str(et)[:5]).first()
            if ts_obj:
                kwargs["timeslot_id"] = ts_obj.id
        super().__init__(**kwargs)


class TeacherCompetency(db.Model):
    """TEACHER_COMPETENCY entity enforcing BR3 (teacher-course qualification)."""
    __tablename__ = "teacher_competency"
    __table_args__ = (
        db.UniqueConstraint("teacher_id", "course_id", name="uq_teacher_competency_teacher_course"),
    )
    id = db.Column(db.Integer, primary_key=True)
    competency_id = db.synonym("id")
    teacher_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id", ondelete="CASCADE"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    teacher = db.relationship("User", foreign_keys=[teacher_id], lazy="joined")
    course = db.relationship("Course", foreign_keys=[course_id], lazy="joined")


EMPLOYMENT_TYPES = ("full_time", "part_time")
ACADEMIC_TITLES = ("Adi müəllim", "Baş müəllim", "Dosent", "Professor")
COURSE_LIMIT_REACHED_MSG = "Siz limitə çatmısınız"


LIMIT_RULE_SCOPE = "all"  # legacy column kept for schema compatibility; limits are per academic_title only


class CourseLimitRule(db.Model):
    """Configurable course limits per academic_title. NULL base_limit = unconfigured."""
    __tablename__ = "course_limit_rules"
    __table_args__ = (
        db.UniqueConstraint("academic_title", "employment_type", name="uq_course_limit_title_employment"),
    )
    id = db.Column(db.Integer, primary_key=True)
    academic_title = db.Column(db.String(50), nullable=False)
    employment_type = db.Column(db.String(20), nullable=False)
    base_limit = db.Column(db.Integer, nullable=True)
    max_extra_limit = db.Column(db.Integer, nullable=True)


def dedupe_course_limit_rules():
    """
    Collapses legacy (title, full_time/part_time) rows into one row per academic title.
    Keeps filled values (prefers the full_time row, then any filled row), deletes the rest.
    Idempotent and safe to run on every start.
    """
    rows = CourseLimitRule.query.order_by(CourseLimitRule.id).all()
    by_title = {}
    for r in rows:
        by_title.setdefault(r.academic_title, []).append(r)
    changed = False
    for title, group in by_title.items():
        if len(group) == 1 and group[0].employment_type == LIMIT_RULE_SCOPE:
            continue
        filled = [r for r in group if r.base_limit is not None]
        pool = filled or group
        keep = next((r for r in pool if r.employment_type == "full_time"), pool[0])
        for r in group:
            if r is not keep:
                db.session.delete(r)
        db.session.flush()
        keep.employment_type = LIMIT_RULE_SCOPE
        changed = True
    if changed:
        db.session.commit()


def seed_course_limit_rules():
    """Cleans legacy duplicates, then inserts any missing title row. Never overwrites admin-edited values."""
    dedupe_course_limit_rules()
    existing = {r.academic_title for r in CourseLimitRule.query.all()}
    added = False
    for title in ACADEMIC_TITLES:
        if title in existing:
            continue
        if title == "Adi müəllim":
            rule = CourseLimitRule(academic_title=title, employment_type=LIMIT_RULE_SCOPE, base_limit=8, max_extra_limit=3)
        else:
            rule = CourseLimitRule(academic_title=title, employment_type=LIMIT_RULE_SCOPE)
        db.session.add(rule)
        added = True
    if added:
        db.session.commit()


def get_course_limit_info(teacher, count=None):
    """Returns limit info dict for a teacher. configured=False when the rule is NULL/missing."""
    if count is None:
        count = teacher_course_count(teacher.id)
    rule = None
    if teacher.academic_title:
        rule = CourseLimitRule.query.filter_by(academic_title=teacher.academic_title).first()
    if not rule or rule.base_limit is None:
        return {"configured": False, "count": count, "base": None, "max_extra": None,
                "hard_max": None, "extra_used": 0}
    base = int(rule.base_limit)
    extra = int(rule.max_extra_limit or 0)
    return {"configured": True, "count": count, "base": base, "max_extra": extra,
            "hard_max": base + extra, "extra_used": max(0, count - base)}


def teacher_course_codes(teacher_id):
    """Distinct course codes a teacher is authorised for (a code may have several section rows)."""
    rows = (db.session.query(Course.code)
            .join(TeacherCompetency, TeacherCompetency.course_id == Course.id)
            .filter(TeacherCompetency.teacher_id == teacher_id).distinct().all())
    return {r[0] for r in rows}


def teacher_course_count(teacher_id):
    return len(teacher_course_codes(teacher_id))


def course_sections_by_code():
    """code -> [Course, ...] ordered by id. The first element is the canonical representative."""
    groups = {}
    for c in Course.query.order_by(Course.id.asc()).all():
        groups.setdefault(c.code, []).append(c)
    return groups


def eligible_courses_for_teacher(teacher):
    """Distinct courses (one per code) from the teacher's own faculty plus any code already assigned
    to them (e.g. admin-assigned or claimed cross-faculty courses). Never a global list."""
    held = teacher_course_codes(teacher.id)
    result = []
    for code, sections in sorted(course_sections_by_code().items()):
        if code in held or (teacher.faculty_id and any(s.faculty_id == teacher.faculty_id for s in sections)):
            result.append(sections[0])
    return result


def set_teacher_course_codes(teacher_id, codes, mode="replace"):
    """Applies add/remove/replace by course code, writing competency rows for every section."""
    groups = course_sections_by_code()
    codes = {c for c in codes if c in groups}
    current = teacher_course_codes(teacher_id)
    to_add = codes - current if mode in ("add", "replace") else set()
    to_remove = (codes if mode == "remove" else (current - codes if mode == "replace" else set()))
    for code in to_remove:
        ids = [s.id for s in groups.get(code, [])]
        TeacherCompetency.query.filter(TeacherCompetency.teacher_id == teacher_id,
                                       TeacherCompetency.course_id.in_(ids)).delete(synchronize_session=False)
    for code in to_add:
        for s in groups[code]:
            if not TeacherCompetency.query.filter_by(teacher_id=teacher_id, course_id=s.id).first():
                db.session.add(TeacherCompetency(teacher_id=teacher_id, course_id=s.id))
    db.session.flush()


class CrossFacultyAnnouncement(db.Model):
    """Open course announcement sent to a provider faculty when the host faculty has no eligible teacher."""
    __tablename__ = "cross_faculty_announcements"
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id", ondelete="CASCADE"), nullable=False)
    host_faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id"), nullable=True)
    target_faculty_id = db.Column(db.Integer, db.ForeignKey("faculty.id"), nullable=False)
    required_specialty = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(30), nullable=False, default="open")  # open/claimed/auto_assigned/unassigned_overflow
    assigned_teacher_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    deadline = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    course = db.relationship("Course", foreign_keys=[course_id], lazy="joined")
    host_faculty = db.relationship("Faculty", foreign_keys=[host_faculty_id], lazy="joined")
    target_faculty = db.relationship("Faculty", foreign_keys=[target_faculty_id], lazy="joined")
    assigned_teacher = db.relationship("User", foreign_keys=[assigned_teacher_id], lazy="joined")


def generate_cross_faculty_announcements():
    """Creates an 'open' announcement for every provider-faculty course whose host faculty has no
    eligible teacher (nobody holds the course and no host-faculty teacher has the required specialty)."""
    created = 0
    for code, sections in course_sections_by_code().items():
        src = next((s for s in sections if s.provider_faculty_id and s.provider_faculty_id != s.faculty_id), None)
        if not src:
            continue
        ids = [s.id for s in sections]
        if TeacherCompetency.query.filter(TeacherCompetency.course_id.in_(ids)).first():
            continue
        if CrossFacultyAnnouncement.query.filter(
                CrossFacultyAnnouncement.course_id.in_(ids),
                CrossFacultyAnnouncement.status.in_(["open", "unassigned_overflow"])).first():
            continue
        spec = (src.subject_specialty or "").strip()
        host_teachers = User.query.filter_by(role="teacher", faculty_id=src.faculty_id).all()
        if any((t.specialty or "").strip().lower() == spec.lower() for t in host_teachers if spec):
            continue
        db.session.add(CrossFacultyAnnouncement(
            course_id=sections[0].id, host_faculty_id=src.faculty_id, target_faculty_id=src.provider_faculty_id,
            required_specialty=spec or None, status="open"))
        created += 1
    if created:
        db.session.commit()
    return created


def teacher_matches_announcement(teacher, ann):
    if not teacher.faculty_id or teacher.faculty_id != ann.target_faculty_id:
        return False
    req = (ann.required_specialty or "").strip().lower()
    spec = (teacher.specialty or "").strip().lower()
    return not req or not spec or req == spec


def claim_cross_faculty_announcement(teacher, ann_id):
    """Atomic claim. Returns (ok, status_code, message, error_code)."""
    ann = db.session.get(CrossFacultyAnnouncement, ann_id)
    if not ann or ann.status != "open":
        return False, 409, "Bu elan artıq götürülüb", "already_claimed"
    if not teacher_matches_announcement(teacher, ann):
        return False, 403, "Bu elan sizin fakültə/ixtisas üçün deyil", "not_eligible"
    code = ann.course.code
    held = teacher_course_codes(teacher.id)
    if code not in held:
        li = get_course_limit_info(teacher, len(held) + 1)
        if li["configured"] and len(held) >= li["hard_max"]:
            return False, 400, COURSE_LIMIT_REACHED_MSG, "course_limit_reached"
    # Conditional UPDATE: only one concurrent transaction can flip open -> claimed.
    updated = (CrossFacultyAnnouncement.query
               .filter(CrossFacultyAnnouncement.id == ann_id, CrossFacultyAnnouncement.status == "open")
               .update({"status": "claimed", "assigned_teacher_id": teacher.id}, synchronize_session=False))
    if updated != 1:
        db.session.rollback()
        return False, 409, "Bu elan artıq götürülüb", "already_claimed"
    _assign_course_to_teacher(teacher, ann.course)
    db.session.commit()
    return True, 200, "OK", None


def _assign_course_to_teacher(teacher, course):
    set_teacher_course_codes(teacher.id, {course.code}, mode="add")
    for s in Course.query.filter_by(code=course.code).all():
        if s.teacher_id is None:
            s.teacher_id = teacher.id


def auto_assign_open_announcements(force=False):
    """Fallback assignment. Processes open announcements whose deadline (own, else the global
    availability deadline) expired, or all open/overflow ones when force=True."""
    now = datetime.now()
    global_deadline = get_availability_deadline()
    statuses = ["open", "unassigned_overflow"] if force else ["open"]
    result = {"assigned": 0, "overflow": 0}
    for ann in CrossFacultyAnnouncement.query.filter(CrossFacultyAnnouncement.status.in_(statuses)).all():
        if not force:
            dl = ann.deadline or global_deadline
            if not dl or now <= dl.replace(tzinfo=None):
                continue
        code = ann.course.code
        req = (ann.required_specialty or "").strip().lower()
        candidates = []
        for t in User.query.filter_by(role="teacher", faculty_id=ann.target_faculty_id).all():
            if req and (t.specialty or "").strip().lower() != req:
                continue
            held = teacher_course_codes(t.id)
            if code in held:
                continue
            li = get_course_limit_info(t, len(held))
            if li["configured"] and len(held) >= li["hard_max"]:
                continue
            below_base = (not li["configured"]) or len(held) < li["base"]
            candidates.append((0 if below_base else 1, len(held), t.id, t))
        if not candidates:
            if ann.status != "unassigned_overflow":
                ann.status = "unassigned_overflow"
                result["overflow"] += 1
            continue
        candidates.sort(key=lambda x: x[:3])
        teacher = candidates[0][3]
        _assign_course_to_teacher(teacher, ann.course)
        ann.status = "auto_assigned"
        ann.assigned_teacher_id = teacher.id
        db.session.add(Announcement(
            title=f"Avtomatik təyinat: {ann.course.code} — {ann.course.name} → {teacher.full_name}",
            announcement_type="info", audience="admin", source_type="cross_faculty_auto", source_id=ann.id))
        result["assigned"] += 1
    db.session.commit()
    return result


def distribute_teacher_courses():
    """One-time, idempotent seed fix: while every teacher still holds <=1 course code, give each teacher a
    distinct 2-course subset from their own faculty/department (rotating), without touching existing rows."""
    return 0  # DISABLED: must not fabricate course assignments on top of the imported teaching_assignment data
    teachers = User.query.filter_by(role="teacher").order_by(User.id.asc()).all()
    if not teachers or any(len(teacher_course_codes(t.id)) > 1 for t in teachers):
        return 0
    groups = course_sections_by_code()
    by_dept = {}
    for code, secs in sorted(groups.items()):
        by_dept.setdefault((secs[0].faculty_id, secs[0].department), []).append(code)
    idx = {}
    changed = 0
    for t in teachers:
        key = (t.faculty_id, t.department)
        pool = by_dept.get(key) or [c for (f, _d), cs in by_dept.items() if f == t.faculty_id for c in cs]
        held = teacher_course_codes(t.id)
        if len(pool) < 2 or not held:
            continue
        i = idx.get(key, 0)
        idx[key] = i + 1
        for step in range(len(pool)):
            extra = pool[(i + step) % len(pool)]
            if extra not in held:
                set_teacher_course_codes(t.id, {extra}, mode="add")
                changed += 1
                break
    db.session.commit()
    return changed


def normalize_subgroup_pair(raw_subgroup=None, raw_subgroup_no=None):
    """Returns (subgroup_no: int [0,1,2], subgroup_label: str|None ['Subgroup 1', 'Subgroup 2', None])."""
    if raw_subgroup_no is not None and str(raw_subgroup_no).isdigit():
        no_val = int(raw_subgroup_no)
        if no_val == 1:
            return 1, "Subgroup 1"
        if no_val == 2:
            return 2, "Subgroup 2"
        if no_val == 0 and raw_subgroup is None:
            return 0, None
    if raw_subgroup in (0, "0", None, "", "none", "null"):
        return 0, None
    s_str = str(raw_subgroup).strip()
    if s_str == "1" or "1" in s_str:
        return 1, "Subgroup 1"
    if s_str == "2" or "2" in s_str:
        return 2, "Subgroup 2"
    return 0, None


class ScheduleEntry(db.Model):
    """SCHEDULE_ENTRY entity synced with smart_timetable_postgres.sql + DB-level conflict constraints."""
    __tablename__ = "schedule_entry"
    __table_args__ = (
        db.UniqueConstraint("teacher_id", "day", "time_start", name="uq_schedule_teacher_day_time"),
        db.UniqueConstraint("room_id", "day", "time_start", name="uq_schedule_room_day_time"),
        db.UniqueConstraint("group_id", "subgroup", "day", "time_start", name="uq_schedule_group_subgroup_day_time"),
    )
    id = db.Column(db.Integer, primary_key=True)
    schedule_id = db.synonym("id")
    course_id = db.Column(db.Integer, db.ForeignKey("course.id", ondelete="CASCADE"))
    teacher_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"))
    room_id = db.Column(db.Integer, db.ForeignKey("room.id", ondelete="CASCADE"))
    group_id = db.Column(db.Integer, db.ForeignKey("group.id", ondelete="CASCADE"))
    day = db.Column(db.String(20))
    day_of_week = db.synonym("day")
    time_start = db.Column(db.String(10))
    time_end = db.Column(db.String(10))
    semester = db.Column(db.String(20), default="Fall 2026")
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)
    timeslot_id = db.Column(db.Integer, db.ForeignKey("timeslot.id", ondelete="SET NULL"), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="confirmed")  # draft / confirmed
    subgroup = db.Column(db.Integer, nullable=False, default=0)  # 0 = full group, 1 = Lab Subgroup 1, 2 = Lab Subgroup 2
    subgroup_no = db.synonym("subgroup")
    subgroup_size = db.Column(db.Integer, nullable=True)
    class_type = db.Column(db.String(50), default="Mühazirə")
    timeslot = db.relationship("Timeslot", foreign_keys=[timeslot_id], lazy="joined")

    @property
    def subgroup_label(self):
        if int(self.subgroup or 0) == 1:
            return "Subgroup 1"
        if int(self.subgroup or 0) == 2:
            return "Subgroup 2"
        return None

    def __init__(self, **kwargs):
        ts_id = kwargs.get("timeslot_id")
        st = kwargs.get("time_start") or kwargs.get("start_time")
        et = kwargs.get("time_end") or kwargs.get("end_time")
        kwargs.pop("start_time", None)
        kwargs.pop("end_time", None)
        if ts_id and (not st or not et):
            ts_obj = db.session.get(Timeslot, int(ts_id))
            if ts_obj:
                kwargs["time_start"] = ts_obj.start_time
                kwargs["time_end"] = ts_obj.end_time
        elif not ts_id and st and et:
            ts_obj = get_or_create_timeslot(str(st)[:5], str(et)[:5])
            kwargs["timeslot_id"] = ts_obj.id
            kwargs["time_start"] = ts_obj.start_time
            kwargs["time_end"] = ts_obj.end_time
        elif st and et:
            kwargs["time_start"] = str(st)[:5]
            kwargs["time_end"] = str(et)[:5]

        sg_no, _sg_lbl = normalize_subgroup_pair(kwargs.get("subgroup"), kwargs.pop("subgroup_no", None))
        kwargs["subgroup"] = sg_no
        if not kwargs.get("status"):
            kwargs["status"] = "confirmed"
        super().__init__(**kwargs)


Schedule = ScheduleEntry


class AuditLog(db.Model):
    """AUDIT_LOG entity preserving history even after schedule deletion (ON DELETE SET NULL)."""
    __tablename__ = "audit_log"
    id = db.Column(db.Integer, primary_key=True)
    log_id = db.synonym("id")
    schedule_id = db.Column(db.Integer, db.ForeignKey("schedule_entry.id", ondelete="SET NULL"), nullable=True)
    action_type = db.Column(db.String(30), nullable=False)  # CREATE, UPDATE, DELETE, CONFIRM
    performed_by = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    details = db.Column(db.Text, nullable=False)
    actor = db.relationship("User", foreign_keys=[performed_by], lazy="joined")


class Enrollment(db.Model):
    __tablename__ = "enrollment"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"))
    course_id = db.Column(db.Integer, db.ForeignKey("course.id", ondelete="CASCADE"))
    grade = db.Column(db.Float)
    attendance = db.Column(db.Float, default=100.0)
    status = db.Column(db.String(20), default="active")


class GeneratedTimetable(db.Model):
    __tablename__ = "generated_timetable"
    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.String(20))
    start_time = db.Column(db.String(10))
    end_time = db.Column(db.String(10))
    course_id = db.Column(db.String(20))
    course_name = db.Column(db.String(200))
    teacher_name = db.Column(db.String(200))
    room_name = db.Column(db.String(50))
    group_name = db.Column(db.String(50))
    course_type = db.Column(db.String(20))
    status = db.Column(db.String(20), default='scheduled')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    credits = db.Column(db.Integer, nullable=True)
    faculty_id = db.Column(db.Integer, nullable=True)
    subgroup = db.Column(db.String(30), nullable=True)
    subgroup_size = db.Column(db.Integer, nullable=True)


class Exam(db.Model):
    """Exam entity synced with smart_timetable_postgres.sql ('exam')."""
    __tablename__ = "exam"
    __table_args__ = (
        db.Index("ix_exam_group_date", "group_id", "exam_date"),
    )
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id", ondelete="CASCADE"), nullable=False)
    group_id = db.Column(db.Integer, db.ForeignKey("group.id", ondelete="CASCADE"), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("room.id", ondelete="CASCADE"), nullable=False)
    exam_date = db.Column(FlexibleDateType(), nullable=False)
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10), nullable=False)
    exam_type = db.Column(db.String(30), default="Final")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    mode = db.Column(db.String(20), nullable=True, default="smart")
    notes = db.Column(db.String(500), nullable=True)

    course_rel = db.relationship("Course", foreign_keys=[course_id], lazy="joined")
    group_rel = db.relationship("Group", foreign_keys=[group_id], lazy="joined")
    teacher_rel = db.relationship("User", foreign_keys=[teacher_id], lazy="joined")
    room_rel = db.relationship("Room", foreign_keys=[room_id], lazy="joined")

    @property
    def course_code(self):
        return self.course_rel.code if self.course_rel else "EXAM"

    @property
    def course_name(self):
        return self.course_rel.name if self.course_rel else "Course"

    @property
    def group_name(self):
        return self.group_rel.name if self.group_rel else "Group"

    @property
    def group_size(self):
        return self.group_rel.size if self.group_rel else 25

    @property
    def teacher_name(self):
        return self.teacher_rel.full_name if self.teacher_rel else "TBA"

    @property
    def room_name(self):
        return self.room_rel.name if self.room_rel else "Room"

    @property
    def room_capacity(self):
        return self.room_rel.capacity if self.room_rel else 30

    @property
    def day(self):
        if not self.exam_date:
            return ""
        try:
            return datetime.strptime(str(self.exam_date)[:10], "%Y-%m-%d").strftime("%A")
        except ValueError:
            return ""

    @property
    def status(self):
        return "scheduled"


ExamSchedule = Exam


class UploadedTimetableFile(db.Model):
    __tablename__ = "uploaded_timetable_file"
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(300))
    uploaded_by = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"))
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    analysis_status = db.Column(db.String(20), default='pending')


class SystemSettings(db.Model):
    __tablename__ = "system_settings"
    id = db.Column(db.Integer, primary_key=True)
    is_timetable_published = db.Column(db.Boolean, default=False)
    is_exam_published = db.Column(db.Boolean, default=False)
    availability_deadline = db.Column(db.DateTime, nullable=True)


class CourseMaterial(db.Model):
    __tablename__ = "course_material"
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id", ondelete="CASCADE"), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.String(500))
    file_type = db.Column(db.String(20), default="pdf")
    file_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ExtraLessonRequest(db.Model):
    __tablename__ = "extra_lesson_request"
    id = db.Column(db.Integer, primary_key=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id", ondelete="CASCADE"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("room.id", ondelete="CASCADE"), nullable=False)
    lesson_date = db.Column(FlexibleDateType(), nullable=False)
    day = db.Column(db.String(20), nullable=False)
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10), nullable=False)
    message = db.Column(db.String(500))
    status = db.Column(db.String(20), default="notified")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Announcement(db.Model):
    __tablename__ = "announcement"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False)
    announcement_type = db.Column(db.String(20), default="info")
    audience = db.Column(db.String(20), default="all")
    source_type = db.Column(db.String(50))
    source_id = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class PasswordResetToken(db.Model):
    """Stores SHA-256 hashes of single-use password-reset tokens."""
    __tablename__ = "password_reset_token"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    token_hash = db.Column(db.String(255), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, nullable=False)
    used_at = db.Column(db.DateTime, nullable=True)


# ─────────────── SETTINGS, DEADLINE, SUBGROUP & DB MIGRATION ───────────────
def get_or_create_settings():
    settings = SystemSettings.query.first()
    if not settings:
        settings = SystemSettings(is_timetable_published=False, is_exam_published=False)
        db.session.add(settings)
        db.session.flush()
    return settings

def get_publish_status():
    settings = SystemSettings.query.first()
    if not settings:
        settings = SystemSettings(is_timetable_published=False, is_exam_published=True)
        db.session.add(settings)
        db.session.commit()
    return settings.is_timetable_published

def get_exam_publish_status():
    settings = get_or_create_settings()
    if getattr(settings, "is_exam_published", None) is None:
        settings.is_exam_published = True
        db.session.commit()
    return bool(settings.is_exam_published)

def parse_deadline_datetime(raw_value):
    """Parses datetime-local / ISO deadline string into a naive datetime object."""
    if raw_value is None:
        return None
    if isinstance(raw_value, datetime):
        return raw_value.replace(tzinfo=None)
    text = str(raw_value).strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1]
    for fmt in (
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
    ):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    try:
        d = datetime.strptime(text, "%Y-%m-%d")
        return d.replace(hour=23, minute=59, second=59)
    except ValueError:
        pass
    try:
        return datetime.fromisoformat(text).replace(tzinfo=None)
    except ValueError:
        return None

def get_availability_deadline():
    settings = get_or_create_settings()
    return getattr(settings, "availability_deadline", None)

def is_availability_deadline_expired(now=None):
    deadline = get_availability_deadline()
    if not deadline:
        return False
    current_dt = (now or datetime.now()).replace(tzinfo=None)
    deadline_dt = deadline.replace(tzinfo=None) if hasattr(deadline, "replace") else parse_deadline_datetime(deadline)
    if not deadline_dt:
        return False
    return current_dt > deadline_dt

def format_deadline_display(dt=None):
    dt = dt if dt is not None else get_availability_deadline()
    if not dt:
        return ""
    if hasattr(dt, "strftime"):
        return dt.strftime("%Y-%m-%d %H:%M")
    return str(dt)

def format_deadline_input(dt=None):
    dt = dt if dt is not None else get_availability_deadline()
    if not dt:
        return ""
    if hasattr(dt, "strftime"):
        return dt.strftime("%Y-%m-%dT%H:%M")
    return str(dt)

def calculate_lab_subgroups(group_size):
    """
    Splits a group of size N into 2 subgroups for laboratory sessions:
      Subgroup 1 size = ceil(N / 2)
      Subgroup 2 size = floor(N / 2)
    """
    n = max(0, int(group_size or 0))
    s1 = int(math.ceil(n / 2.0))
    s2 = int(math.floor(n / 2.0))
    return [
        {"index": 1, "label": "Subgroup 1", "size": s1},
        {"index": 2, "label": "Subgroup 2", "size": s2},
    ]

def is_laboratory_room(room):
    if not room:
        return False
    if isinstance(room, dict):
        return bool(room.get("is_lab")) or str(room.get("type") or room.get("room_type") or "").strip().lower() in ("lab", "laboratory", "laboratoriya", "computer_lab")
    return bool(getattr(room, "is_lab", False)) or "lab" in str(getattr(room, "room_type", "") or "").lower()

def validate_lab_room_capacity(room, subgroup_size, group_name="", subgroup_label=""):
    """
    Enforces the strict hard constraint that a lab subgroup must ONLY be assigned
    to a laboratory-type room where room.capacity >= subgroup_size.
    """
    req_size = max(1, int(subgroup_size or 0))
    if not room:
        return False, "Selected room does not exist."
    r_name = room["name"] if isinstance(room, dict) else room.name
    r_cap = int((room.get("capacity") if isinstance(room, dict) else room.capacity) or 0)
    if not is_laboratory_room(room):
        return False, f"Room '{r_name}' is not a laboratory room. Laboratory sessions require a laboratory-type room."
    if r_cap < req_size:
        target_label = f"{group_name} ({subgroup_label})" if (group_name and subgroup_label) else (group_name or subgroup_label or "subgroup")
        return False, (
            f"Insufficient laboratory room capacity: room '{r_name}' has capacity {r_cap}, "
            f"which is less than required subgroup size {req_size} for {target_label}."
        )
    return True, None

def split_group_and_subgroup_label(raw_group_name, explicit_subgroup=None):
    """Extracts base group name and optional Subgroup 1 / Subgroup 2 label."""
    text = str(raw_group_name or "").strip()
    sg = str(explicit_subgroup or "").strip() or None
    m = re.match(r"^(.*?)\s*(?:\(|\[|-\s*)(Subgroup\s*[12]|Altqrup\s*[12])(?:\)|\])?$", text, flags=re.IGNORECASE)
    if m:
        base_name = m.group(1).strip()
        parsed_sg = m.group(2).strip()
        if "1" in parsed_sg:
            parsed_sg = "Subgroup 1"
        elif "2" in parsed_sg:
            parsed_sg = "Subgroup 2"
        return base_name, (sg or parsed_sg)
    if sg:
        if "1" in sg:
            sg = "Subgroup 1"
        elif "2" in sg:
            sg = "Subgroup 2"
    return text, sg

def get_form_redirect_target(default_endpoint):
    next_url = (request.form.get("next") or "").strip()
    if next_url.startswith("/") and not next_url.startswith("//"):
        return next_url
    return url_for(default_endpoint)

def clear_generated_timetable():
    GeneratedTimetable.query.delete()
    settings = get_or_create_settings()
    settings.is_timetable_published = False

def apply_qarabag_sql_script():
    """Executes Qarabag_Uni_Timetable_DB.sql into the SQLite database so the seed source tables exist."""
    return  # DISABLED: legacy demo seed; the real dataset lives in database/smart_timetable_postgres.sql
    if db.engine.dialect.name != "sqlite":
        return
    sql_paths = [
        os.path.join(BASE_DIR, "Qarabag_Uni_Timetable_DB.sql"),
        os.path.join(BASE_DIR, "instance", "Qarabag_Uni_Timetable_DB.sql"),
    ]
    sql_script = None
    for p in sql_paths:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                sql_script = f.read()
            break

    if not sql_script:
        return

    idempotent_sql = re.sub(r"CREATE\s+TABLE\s+(?!IF\s+NOT\s+EXISTS\s+)", "CREATE TABLE IF NOT EXISTS ", sql_script, flags=re.IGNORECASE)
    idempotent_sql = re.sub(r"INSERT\s+INTO\s+", "INSERT OR REPLACE INTO ", idempotent_sql, flags=re.IGNORECASE)

    raw_conn = db.engine.raw_connection()
    try:
        cursor = raw_conn.cursor()
        cursor.executescript(idempotent_sql)
        raw_conn.commit()
    except Exception as exc:
        print(f"[WARN] Could not execute Qarabag_Uni_Timetable_DB.sql: {exc}")
    finally:
        raw_conn.close()


def ensure_default_timeslots():
    """Ensures standard university TIMESLOT rows exist in the 3NF timeslot table."""
    existing = {(t.start_time, t.end_time): t for t in Timeslot.query.all()}
    added = False
    for st, et, label in DEFAULT_TIMESLOTS:
        if (st, et) not in existing:
            db.session.add(Timeslot(start_time=st, end_time=et, slot_label=label))
            added = True
    if added:
        db.session.commit()


def ensure_teacher_competency(teacher_id, course_id):
    """Ensures (teacher_id, course_id) exists in TEACHER_COMPETENCY without duplicates."""
    if not teacher_id or not course_id:
        return None
    tid = int(teacher_id)
    cid = int(course_id)
    comp = TeacherCompetency.query.filter_by(teacher_id=tid, course_id=cid).first()
    if not comp:
        comp = TeacherCompetency(teacher_id=tid, course_id=cid)
        db.session.add(comp)
        db.session.flush()
    return comp


def is_teacher_competent(teacher_id, course_id) -> bool:
    """BR3: Returns True iff (teacher_id, course_id) exists in TEACHER_COMPETENCY."""
    if not teacher_id or not course_id:
        return False
    return TeacherCompetency.query.filter_by(teacher_id=int(teacher_id), course_id=int(course_id)).first() is not None


def serialize_schedule_entry(se: ScheduleEntry) -> dict:
    """Builds a human-readable snapshot dictionary of a ScheduleEntry for AUDIT_LOG."""
    if not se:
        return {}
    c = db.session.get(Course, se.course_id) if se.course_id else None
    t = db.session.get(User, se.teacher_id) if se.teacher_id else None
    g = db.session.get(Group, se.group_id) if se.group_id else None
    r = db.session.get(Room, se.room_id) if se.room_id else None
    ts = db.session.get(Timeslot, se.timeslot_id) if se.timeslot_id else None
    return {
        "schedule_id": se.id,
        "course_id": se.course_id,
        "course_code": c.code if c else None,
        "course_name": c.name if c else None,
        "teacher_id": se.teacher_id,
        "teacher_name": t.full_name if t else None,
        "group_id": se.group_id,
        "group_name": g.name if g else None,
        "subgroup_no": int(se.subgroup or 0),
        "subgroup": se.subgroup_label or "Full Group",
        "room_id": se.room_id,
        "room_number": r.name if r else None,
        "building": r.building if r else None,
        "day_of_week": se.day,
        "timeslot_id": se.timeslot_id,
        "time_start": se.time_start or (ts.start_time if ts else None),
        "time_end": se.time_end or (ts.end_time if ts else None),
        "class_type": se.class_type,
        "status": se.status,
    }


def record_schedule_audit_log(action_type: str, schedule_id=None, performed_by=None, before_dict=None, after_dict=None, summary: str = ""):
    """Inserts a structured record into AUDIT_LOG (BR10, FR9)."""
    actor_id = performed_by if performed_by is not None else session.get("user_id")
    payload = {
        "summary": summary or f"Schedule {action_type}",
        "before": before_dict,
        "after": after_dict,
    }
    log_row = AuditLog(
        schedule_id=schedule_id,
        action_type=str(action_type or "UPDATE").upper(),
        performed_by=actor_id,
        timestamp=datetime.utcnow(),
        details=json.dumps(payload, ensure_ascii=False),
    )
    db.session.add(log_row)
    return log_row


POSTGRES_DUMP_PATH = os.path.join(BASE_DIR, "database", "smart_timetable_postgres.sql")
SQLITE_DUMP_PATH = "/tmp/smart_timetable_sqlite.sql" if IS_VERCEL else os.path.join(BASE_DIR, "database", "smart_timetable_sqlite.sql")


def _replace_unquoted_sql_booleans(sql_line: str) -> str:
    """Replaces unquoted SQL TRUE/FALSE literals with 1/0 while preserving single-quoted strings."""
    parts = re.split(r"('(?:''|[^'])*')", sql_line)
    for idx in range(0, len(parts), 2):
        parts[idx] = re.sub(r"\bTRUE\b", "1", parts[idx], flags=re.IGNORECASE)
        parts[idx] = re.sub(r"\bFALSE\b", "0", parts[idx], flags=re.IGNORECASE)
    return "".join(parts)


def convert_postgres_sql_to_sqlite(pg_sql: str) -> str:
    """
    Translates database/smart_timetable_postgres.sql into a clean UTF-8 SQLite script:
    - Removes SET client_encoding and SELECT setval(...)
    - Expands multi-table DROP TABLE ... CASCADE into individual SQLite DROP TABLE statements
    - Converts SERIAL PRIMARY KEY, DOUBLE PRECISION, TIMESTAMP DEFAULT (now() at time zone 'utc'),
      and BOOLEAN TRUE/FALSE literals cleanly
    - Adds CHECK constraints for credits > 0, capacity > 0, and size > 0
    """
    out_lines = [
        "-- Auto-generated SQLite adaptation of database/smart_timetable_postgres.sql",
        "PRAGMA foreign_keys = OFF;",
    ]
    raw_lines = pg_sql.splitlines()
    i = 0
    while i < len(raw_lines):
        line = raw_lines[i]
        stripped = line.strip()

        if re.match(r"^SET\s+client_encoding\b", stripped, flags=re.IGNORECASE):
            i += 1
            continue

        if re.match(r"^SELECT\s+setval\s*\(", stripped, flags=re.IGNORECASE):
            i += 1
            continue

        if re.match(r"^DROP\s+TABLE\s+IF\s+EXISTS\b", stripped, flags=re.IGNORECASE):
            drop_stmt = stripped
            while not drop_stmt.rstrip().endswith(";") and (i + 1) < len(raw_lines):
                i += 1
                drop_stmt += " " + raw_lines[i].strip()
            drop_body = re.sub(r"^DROP\s+TABLE\s+IF\s+EXISTS\s+", "", drop_stmt, flags=re.IGNORECASE)
            drop_body = re.sub(r"\s+CASCADE\s*;?\s*$", "", drop_body, flags=re.IGNORECASE).rstrip(";")
            tables = [t.strip() for t in drop_body.split(",") if t.strip()]
            extra_milestone = [
                "audit_log", "teacher_competency", "teacher_availability", "timeslot", "faculty", "cross_faculty_announcements",
                "schedule", "users", "academic_group", "exam_schedule",
                "Timetable", "Teachers", "Courses", "Rooms", "Groups",
            ]
            for tbl in extra_milestone + tables:
                out_lines.append(f"DROP TABLE IF EXISTS {tbl};")
            i += 1
            continue

        converted = line
        if re.match(r"^INSERT\s+INTO\b", stripped, flags=re.IGNORECASE):
            converted = _replace_unquoted_sql_booleans(converted)
        else:
            converted = re.sub(r"\bSERIAL\s+PRIMARY\s+KEY\b", "INTEGER PRIMARY KEY AUTOINCREMENT", converted, flags=re.IGNORECASE)
            converted = re.sub(r"\bDOUBLE\s+PRECISION\b", "REAL", converted, flags=re.IGNORECASE)
            converted = re.sub(
                r"\bTIMESTAMP\s+DEFAULT\s*\(\s*now\(\)\s+at\s+time\s+zone\s+'utc'\s*\)",
                "DATETIME DEFAULT CURRENT_TIMESTAMP",
                converted,
                flags=re.IGNORECASE,
            )
            converted = re.sub(r"\bTIMESTAMP\b", "DATETIME", converted, flags=re.IGNORECASE)
            converted = re.sub(r"\bBOOLEAN\s+DEFAULT\s+FALSE\b", "INTEGER DEFAULT 0", converted, flags=re.IGNORECASE)
            converted = re.sub(r"\bBOOLEAN\s+DEFAULT\s+TRUE\b", "INTEGER DEFAULT 1", converted, flags=re.IGNORECASE)
            converted = re.sub(r"\bBOOLEAN\b", "INTEGER", converted, flags=re.IGNORECASE)
            # Enforce positive CHECK constraints directly in SQLite DDL
            converted = re.sub(r"\bsize\s+INTEGER\s+DEFAULT\s+25\b", "size INTEGER DEFAULT 25 CHECK (size > 0)", converted)
            converted = re.sub(r"\bcredits\s+INTEGER\s+DEFAULT\s+3\b", "credits INTEGER DEFAULT 3 CHECK (credits > 0)", converted)
            converted = re.sub(r"\bcapacity\s+INTEGER\s+DEFAULT\s+30\b", "capacity INTEGER DEFAULT 30 CHECK (capacity > 0)", converted)

        out_lines.append(converted)
        i += 1

    out_lines.append("PRAGMA foreign_keys = ON;")
    return "\n".join(out_lines) + "\n"


def _derive_faculty_code(faculty_name: str, existing_codes: set) -> str:
    n = (faculty_name or "").lower()
    preferred = None
    if "informasiya" in n or "kompüter" in n or "texnologiya" in n:
        preferred = "IT"
    elif "iqtisad" in n or "idarəetmə" in n:
        preferred = "ECON"
    elif "hüquq" in n or "law" in n:
        preferred = "LAW"
    elif "təbiət" in n or "dəqiq" in n or "fizika" in n or "riyaziyyat" in n:
        preferred = "SCI"
    elif "beynəlxalq" in n or "münasibət" in n:
        preferred = "IR"
    elif "mühəndis" in n:
        preferred = "ENG"
    else:
        letters = [w[0].upper() for w in re.findall(r"[A-Za-zƏəÖöÜüĞğÇçŞşİı]+", faculty_name or "") if w]
        preferred = "".join(letters[:4]) or "FAC"
    code = preferred
    suffix = 2
    while code in existing_codes:
        code = f"{preferred}{suffix}"
        suffix += 1
    existing_codes.add(code)
    return code


def migrate_db():
    """
    Dialect-safe schema migration for BOTH PostgreSQL and SQLite:
    - Uses sqlalchemy.inspect(db.engine) and properly quoted identifiers ("user", "group").
    - Creates any missing Milestone 1 & 2 tables via db.create_all().
    - Adds extension columns cleanly without dropping or overwriting existing imported rows.
    - Ensures conflict-free unique indexes on schedule_entry.
    """
    db.create_all()
    insp = inspect(db.engine)
    dialect = db.engine.dialect.name
    existing_tables = {t.lower(): t for t in insp.get_table_names()}

    def ensure_columns(table_name: str, col_specs: list):
        if table_name.lower() not in existing_tables:
            return
        actual_tbl = existing_tables[table_name.lower()]
        existing_cols = {c["name"].lower() for c in insp.get_columns(actual_tbl)}
        quoted_tbl = f'"{actual_tbl}"'
        with db.engine.begin() as conn:
            for col_name, pg_type, sqlite_type in col_specs:
                if col_name.lower() not in existing_cols:
                    ddl_type = pg_type if dialect == "postgresql" else sqlite_type
                    if_not_exists = "IF NOT EXISTS " if dialect == "postgresql" else ""
                    conn.execute(text(f'ALTER TABLE {quoted_tbl} ADD COLUMN {if_not_exists}"{col_name}" {ddl_type}'))

    ensure_columns("faculty", [
        ("code", "VARCHAR(30)", "VARCHAR(30)"),
        ("university_id", "INTEGER", "INTEGER"),
    ])
    ensure_columns("major", [
        ("faculty_id", "INTEGER", "INTEGER"),
    ])
    ensure_columns("major", [
        ("faculty", "VARCHAR(100)", "VARCHAR(100)"),
    ])
    ensure_columns("group", [
        ("major_id", "INTEGER", "INTEGER"),
        ("faculty_id", "INTEGER", "INTEGER"),
        ("major", "VARCHAR(100)", "VARCHAR(100)"),
        ("shift", "VARCHAR(50) DEFAULT 'Səhər'", "VARCHAR(50) DEFAULT 'Səhər'"),
        ("faculty_name", "VARCHAR(200)", "VARCHAR(200)"),
    ])
    ensure_columns("user", [
        ("code", "VARCHAR(10)", "VARCHAR(10)"),
        ("father_name", "VARCHAR(100)", "VARCHAR(100)"),
        ("gender", "VARCHAR(1)", "VARCHAR(1)"),
        ("birth_date", "DATE", "DATE"),
        ("phone", "VARCHAR(30)", "VARCHAR(30)"),
        ("major_id", "INTEGER", "INTEGER"),
        ("faculty_id", "INTEGER", "INTEGER"),
        ("created_at", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP", "DATETIME"),
        ("first_name", "VARCHAR(100)", "VARCHAR(100)"),
        ("last_name", "VARCHAR(100)", "VARCHAR(100)"),
        ("max_hours", "INTEGER DEFAULT 18", "INTEGER DEFAULT 18"),
        ("employment_type", "VARCHAR(20)", "VARCHAR(20)"),
        ("academic_title", "VARCHAR(50)", "VARCHAR(50)"),
        ("specialty", "VARCHAR(100)", "VARCHAR(100)"),
        ("must_change_password", "BOOLEAN NOT NULL DEFAULT FALSE", "BOOLEAN NOT NULL DEFAULT 0"),
    ])
    ensure_columns("course", [
        ("provider_faculty_id", "INTEGER", "INTEGER"),
        ("subject_specialty", "VARCHAR(100)", "VARCHAR(100)"),
        ("faculty_id", "INTEGER", "INTEGER"),
        ("department", "VARCHAR(120)", "VARCHAR(120)"),
        ("lecture_hours", "INTEGER DEFAULT 2", "INTEGER DEFAULT 2"),
        ("lab_hours", "INTEGER DEFAULT 2", "INTEGER DEFAULT 2"),
        ("lab_teacher_id", "INTEGER", "INTEGER"),
    ])
    # Teacher specialty defaults to the department (ixtisas) when not set
    with db.engine.begin() as conn:
        if "user" in existing_tables:
            conn.execute(text("UPDATE \"user\" SET specialty = department WHERE role = 'teacher' AND specialty IS NULL AND department IS NOT NULL"))
    # Backfill sensible defaults for existing teachers only (admins/students stay NULL)
    with db.engine.begin() as conn:
        if "user" in existing_tables:
            conn.execute(text("UPDATE \"user\" SET employment_type = 'full_time' WHERE role = 'teacher' AND employment_type IS NULL"))
            conn.execute(text("UPDATE \"user\" SET academic_title = 'Adi müəllim' WHERE role = 'teacher' AND academic_title IS NULL"))
    seed_course_limit_rules()
    distribute_teacher_courses()
    generate_cross_faculty_announcements()
    ensure_columns("room", [
        ("building", "VARCHAR(100) DEFAULT 'Main Building'", "VARCHAR(100) DEFAULT 'Main Building'"),
        ("room_type", "VARCHAR(50) DEFAULT 'Mühazirə'", "VARCHAR(50) DEFAULT 'Mühazirə'"),
        ("faculty_id", "INTEGER", "INTEGER"),
    ])
    ensure_columns("system_settings", [
        ("is_exam_published", "BOOLEAN DEFAULT FALSE", "INTEGER DEFAULT 0"),
        ("availability_deadline", "TIMESTAMP", "DATETIME"),
    ])
    ensure_columns("schedule_entry", [
        ("timeslot_id", "INTEGER", "INTEGER"),
        ("status", "VARCHAR(20) DEFAULT 'confirmed'", "VARCHAR(20) DEFAULT 'confirmed'"),
        ("subgroup", "INTEGER NOT NULL DEFAULT 0", "INTEGER NOT NULL DEFAULT 0"),
        ("subgroup_size", "INTEGER", "INTEGER"),
        ("class_type", "VARCHAR(50) DEFAULT 'Mühazirə'", "VARCHAR(50) DEFAULT 'Mühazirə'"),
    ])
    ensure_columns("generated_timetable", [
        ("credits", "INTEGER", "INTEGER"),
        ("faculty_id", "INTEGER", "INTEGER"),
        ("subgroup", "VARCHAR(30)", "VARCHAR(30)"),
        ("subgroup_size", "INTEGER", "INTEGER"),
    ])
    ensure_columns("exam", [
        ("mode", "VARCHAR(20) DEFAULT 'smart'", "VARCHAR(20) DEFAULT 'smart'"),
        ("notes", "VARCHAR(500)", "VARCHAR(500)"),
    ])
    ensure_columns("teacher_availability", [
        ("timeslot_id", "INTEGER", "INTEGER"),
        ("availability_status", "VARCHAR(20) DEFAULT 'available'", "VARCHAR(20) DEFAULT 'available'"),
        ("notes", "VARCHAR(300)", "VARCHAR(300)"),
        ("updated_at", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP", "DATETIME"),
    ])

    # Enforce DB-level unique conflict-prevention indexes on schedule_entry & positive checks
    with db.engine.begin() as conn:
        if "schedule_entry" in existing_tables:
            conn.execute(text("UPDATE schedule_entry SET subgroup = 0 WHERE subgroup IS NULL"))
            conn.execute(text("UPDATE schedule_entry SET status = 'confirmed' WHERE status IS NULL OR status = ''"))
            for idx_sql in (
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_schedule_teacher_day_time ON schedule_entry (teacher_id, day, time_start)",
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_schedule_room_day_time ON schedule_entry (room_id, day, time_start)",
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_schedule_group_subgroup_day_time ON schedule_entry (group_id, subgroup, day, time_start)",
            ):
                try:
                    conn.execute(text(idx_sql))
                except Exception as exc:
                    print(f"[WARN] Could not create unique index: {exc}")
        if dialect == "postgresql":
            for chk_sql in (
                "ALTER TABLE course DROP CONSTRAINT IF EXISTS ck_course_credits_positive",
                "ALTER TABLE course ADD CONSTRAINT ck_course_credits_positive CHECK (credits > 0)",
                "ALTER TABLE room DROP CONSTRAINT IF EXISTS ck_room_capacity_positive",
                "ALTER TABLE room ADD CONSTRAINT ck_room_capacity_positive CHECK (capacity > 0)",
                'ALTER TABLE "group" DROP CONSTRAINT IF EXISTS ck_group_size_positive',
                'ALTER TABLE "group" ADD CONSTRAINT ck_group_size_positive CHECK (size > 0)',
            ):
                try:
                    conn.execute(text(chk_sql))
                except Exception:
                    pass


def sync_post_import_schema_and_data():
    """
    Idempotently populates and synchronizes Milestone 1 & 2 tables and foreign keys
    after importing smart_timetable_postgres.sql (never overwrites or duplicates imported rows).
    """
    migrate_db()
    ensure_default_timeslots()

    uni = University.query.first()
    uni_id = uni.id if uni else None

    # 1. Populate Faculty from distinct major.faculty values
    existing_facs = Faculty.query.all()
    fac_by_name = {f.name.strip().lower(): f for f in existing_facs if f.name}
    existing_codes = {(f.code or "").upper() for f in existing_facs if f.code}

    majors = Major.query.order_by(Major.id.asc()).all()
    for m in majors:
        f_name = (m.faculty or "").strip()
        if f_name:
            key = f_name.lower()
            fac = fac_by_name.get(key)
            if not fac:
                f_code = _derive_faculty_code(f_name, existing_codes)
                fac = Faculty(name=f_name, code=f_code, university_id=uni_id)
                db.session.add(fac)
                db.session.flush()
                fac_by_name[key] = fac
            if not m.faculty_id:
                m.faculty_id = fac.id

    if not fac_by_name:
        for f_code, f_name in (
            ("IT", "İnformasiya Texnologiyaları fakültəsi"),
            ("ECON", "İqtisadiyyat və İdarəetmə fakültəsi"),
            ("LAW", "Hüquq fakültəsi"),
            ("SCI", "Təbiət elmləri fakültəsi"),
            ("IR", "Beynəlxalq münasibətlər fakültəsi"),
        ):
            fac = Faculty(name=f_name, code=f_code, university_id=uni_id)
            db.session.add(fac)
            db.session.flush()
            fac_by_name[f_name.lower()] = fac

    # Faculty rows imported from SQL carry only (id, name): backfill code / university_id, mirror name onto major.faculty
    for f in Faculty.query.order_by(Faculty.id.asc()).all():
        if not f.code:
            f.code = _derive_faculty_code(f.name, existing_codes)
        if not f.university_id:
            f.university_id = uni_id
    db.session.flush()
    fac_name_by_id = {f.id: f.name for f in Faculty.query.all()}
    for m in majors:
        if not m.faculty and m.faculty_id in fac_name_by_id:
            m.faculty = fac_name_by_id[m.faculty_id]

    default_fac = next(iter(fac_by_name.values()), None)
    it_fac = next((f for f in fac_by_name.values() if (f.code or "").upper() == "IT"), default_fac)
    major_by_id = {m.id: m for m in majors}
    major_by_name = {m.name.strip().lower(): m for m in majors if m.name}

    # 2. Backfill Group (faculty_id, major string, faculty_name)
    groups = Group.query.all()
    group_by_id = {g.id: g for g in groups}
    for g in groups:
        m = major_by_id.get(g.major_id) if g.major_id else None
        if m:
            if not g.major:
                g.major = m.name
            if not g.faculty_id and m.faculty_id:
                g.faculty_id = m.faculty_id
        if not g.faculty_id and default_fac:
            g.faculty_id = default_fac.id
        if g.faculty_id and not g.faculty_name:
            f_obj = db.session.get(Faculty, g.faculty_id)
            if f_obj:
                g.faculty_name = f_obj.name
        if not g.shift:
            g.shift = "Səhər"

    # 3. Backfill User (first_name, last_name, faculty_id, created_at, max_hours)
    users = User.query.all()
    user_by_id = {u.id: u for u in users}
    first_fac_by_teacher = {}
    for tf in TeacherFaculty.query.order_by(TeacherFaculty.teacher_id.asc(), TeacherFaculty.faculty_id.asc()).all():
        first_fac_by_teacher.setdefault(tf.teacher_id, tf.faculty_id)
    for u in users:
        if not u.first_name or not u.last_name:
            fn, ln, _ = split_atomic_name(full_name=u.full_name)
            u.first_name = fn
            u.last_name = ln
        if not u.created_at:
            u.created_at = datetime.utcnow()
        if u.role == "teacher" and not u.max_hours:
            u.max_hours = 18
        if not u.faculty_id:
            if u.role == "teacher" and u.id in first_fac_by_teacher:
                u.faculty_id = first_fac_by_teacher[u.id]
            elif u.major_id and u.major_id in major_by_id and major_by_id[u.major_id].faculty_id:
                u.faculty_id = major_by_id[u.major_id].faculty_id
            elif u.group_id and u.group_id in group_by_id and group_by_id[u.group_id].faculty_id:
                u.faculty_id = group_by_id[u.group_id].faculty_id
            elif u.department and u.department.strip().lower() in major_by_name:
                u.faculty_id = major_by_name[u.department.strip().lower()].faculty_id
            elif default_fac:
                u.faculty_id = default_fac.id

    # 4. Backfill Room (building, room_type, faculty_id)
    for r in Room.query.all():
        if not r.building:
            if "-" in (r.name or "") and r.name.split("-")[0].isalpha():
                r.building = f"Building {r.name.split('-')[0].upper()}"
            elif r.is_lab or "lab" in (r.name or "").lower():
                r.building = "Laboratory Block"
            else:
                r.building = "Main Building"
        if not r.room_type:
            r.room_type = "Laboratoriya" if r.is_lab else "Mühazirə"
        if not r.faculty_id:
            r.faculty_id = (it_fac.id if (r.is_lab and it_fac) else (default_fac.id if default_fac else None))

    # 5. Backfill Course (faculty_id, department, lecture_hours, lab_hours) & TeacherCompetency
    courses = Course.query.all()
    course_by_id = {c.id: c for c in courses}
    existing_comp_pairs = {(tc.teacher_id, tc.course_id) for tc in TeacherCompetency.query.all()}

    ta_rows = TeachingAssignment.query.order_by(TeachingAssignment.id.asc()).all()
    ta_fac_by_course = {}
    for ta in ta_rows:
        ta_fac_by_course.setdefault(ta.course_id, ta.faculty_id)
    for ta in ta_rows:
        if (ta.teacher_id, ta.course_id) not in existing_comp_pairs:
            db.session.add(TeacherCompetency(teacher_id=ta.teacher_id, course_id=ta.course_id))
            existing_comp_pairs.add((ta.teacher_id, ta.course_id))
    for c in courses:
        t_obj = user_by_id.get(c.teacher_id) if c.teacher_id else None
        if not c.faculty_id and c.id in ta_fac_by_course:
            c.faculty_id = ta_fac_by_course[c.id]
        if not c.faculty_id:
            c.faculty_id = (t_obj.faculty_id if (t_obj and t_obj.faculty_id) else (default_fac.id if default_fac else None))
        if not c.department:
            c.department = (t_obj.department if (t_obj and t_obj.department) else (c.faculty.name if c.faculty else "Kompüter elmləri"))
        if c.lecture_hours is None:
            c.lecture_hours = 2
        if c.lab_hours is None:
            c.lab_hours = 2 if c.is_lab else 0
        if c.teacher_id and (c.teacher_id, c.id) not in existing_comp_pairs:
            db.session.add(TeacherCompetency(teacher_id=c.teacher_id, course_id=c.id))
            existing_comp_pairs.add((c.teacher_id, c.id))
        if c.lab_teacher_id and (c.lab_teacher_id, c.id) not in existing_comp_pairs:
            db.session.add(TeacherCompetency(teacher_id=c.lab_teacher_id, course_id=c.id))
            existing_comp_pairs.add((c.lab_teacher_id, c.id))

    # 6. Backfill ScheduleEntry (timeslot_id, status, subgroup, class_type) & TeacherCompetency from schedule_entry
    ts_map = {(t.start_time, t.end_time): t for t in Timeslot.query.all()}
    for se in ScheduleEntry.query.all():
        st = str(se.time_start or "08:30").strip()[:5]
        et = str(se.time_end or "09:50").strip()[:5]
        if not se.timeslot_id:
            ts_obj = ts_map.get((st, et))
            if not ts_obj:
                ts_obj = get_or_create_timeslot(st, et)
                ts_map[(st, et)] = ts_obj
            se.timeslot_id = ts_obj.id
        if not se.status:
            se.status = "confirmed"
        if se.subgroup is None:
            se.subgroup = 0
        if not se.class_type:
            c_obj = course_by_id.get(se.course_id)
            se.class_type = "Laboratoriya" if (c_obj and c_obj.is_lab) else "Mühazirə"
        if se.teacher_id and se.course_id and (se.teacher_id, se.course_id) not in existing_comp_pairs:
            db.session.add(TeacherCompetency(teacher_id=se.teacher_id, course_id=se.course_id))
            existing_comp_pairs.add((se.teacher_id, se.course_id))

    # Also ensure Exam teacher competencies
    for ex in Exam.query.all():
        if ex.teacher_id and ex.course_id and (ex.teacher_id, ex.course_id) not in existing_comp_pairs:
            db.session.add(TeacherCompetency(teacher_id=ex.teacher_id, course_id=ex.course_id))
            existing_comp_pairs.add((ex.teacher_id, ex.course_id))

    # 7. Auto-seed standard weekday TeacherAvailability if empty
    if TeacherAvailability.query.count() == 0:
        for teacher in User.query.filter_by(role="teacher").all():
            for day in WEEKDAYS:
                db.session.add(TeacherAvailability(
                    teacher_id=teacher.id,
                    day=day,
                    timeslot_id=None,
                    start_time="08:30",
                    end_time="17:50",
                    availability_status="available",
                    notes="Standard academic availability",
                ))

    db.session.commit()


def flag_default_password_users():
    """
    Forces a password change for every existing user whose hash still matches a known initial password.
    Race-safe: the slow bcrypt checks run on a snapshot, and each flag is written with a compare-and-set
    (UPDATE ... WHERE password_hash = <hash that was checked>), so a password the user changed meanwhile
    is never overwritten or re-flagged.
    """
    snapshot = db.session.query(User.id, User.password_hash, User.role).filter(User.must_change_password.is_(False)).all()
    db.session.rollback()  # release the read snapshot before the long bcrypt loop
    for uid, pwhash, urole in snapshot:
        try:
            if not any(check_password_hash(pwhash, p) for p in default_passwords_for_role(urole)):
                continue
            db.session.execute(
                text('UPDATE "user" SET must_change_password = :f WHERE id = :id AND password_hash = :h'),
                {"f": True, "id": uid, "h": pwhash},
            )
            db.session.commit()
        except Exception:
            db.session.rollback()

def _capture_rooms():
    """Reads existing rooms (all columns) before a dump import; the new dump ships an empty room table."""
    try:
        rows = db.session.execute(text("SELECT * FROM room")).mappings().all()
        out = [dict(r) for r in rows]
    except Exception:
        out = []
    db.session.rollback()
    return out


def _restore_rooms(saved_rooms):
    """Re-inserts previously existing rooms after the import (ids kept; faculty_id reset, re-derived by sync)."""
    if not saved_rooms:
        return
    migrate_db()
    cols = {c["name"] for c in inspect(db.engine).get_columns("room")}
    with db.engine.begin() as conn:
        if conn.execute(text("SELECT COUNT(*) FROM room")).scalar():
            return
        uni_id = conn.execute(text("SELECT MIN(id) FROM university")).scalar()
        for r in saved_rooms:
            row = {k: v for k, v in r.items() if k in cols}
            row["faculty_id"] = None if "faculty_id" in cols else None
            row["university_id"] = uni_id
            row = {k: v for k, v in row.items() if k in cols}
            names = ", ".join(f'"{k}"' for k in row)
            params = ", ".join(f":{k}" for k in row)
            conn.execute(text(f"INSERT INTO room ({names}) VALUES ({params})"), row)
        if conn.dialect.name == "postgresql":
            conn.execute(text("SELECT setval(pg_get_serial_sequence('room','id'), (SELECT MAX(id) FROM room))"))


def load_postgres_dump_into_db(force_reload: bool = False) -> str:
    """
    Loads database/smart_timetable_postgres.sql into the active engine:
    - PostgreSQL mode: executes database/smart_timetable_postgres.sql directly via psycopg2 (UTF-8).
    - SQLite mode: translates database/smart_timetable_postgres.sql into database/smart_timetable_sqlite.sql,
      loads it into SQLite with UTF-8 encoding.
    Then runs sync_post_import_schema_and_data() to create & populate Milestone 1/2 tables.
    Returns engine mode ('postgresql' or 'sqlite').
    """
    if not os.path.exists(POSTGRES_DUMP_PATH):
        raise FileNotFoundError(f"SQL dump not found at {POSTGRES_DUMP_PATH}")

    with open(POSTGRES_DUMP_PATH, "r", encoding="utf-8") as f:
        pg_sql = f.read()

    dialect = db.engine.dialect.name
    saved_rooms = _capture_rooms()
    if dialect == "postgresql":
        import psycopg2
        raw_uri = app.config["SQLALCHEMY_DATABASE_URI"]
        pg_uri = re.sub(r"^postgresql\+[a-z0-9_]+://", "postgresql://", raw_uri)
        conn = psycopg2.connect(pg_uri)
        conn.set_client_encoding("UTF8")
        conn.autocommit = True
        try:
            with conn.cursor() as cur:
                for extra_tbl in ("audit_log", "teacher_competency", "teacher_availability", "timeslot", "cross_faculty_announcements", "faculty"):
                    cur.execute(f'DROP TABLE IF EXISTS "{extra_tbl}" CASCADE;')
                cur.execute(pg_sql)
        finally:
            conn.close()
        db.session.remove()
        db.engine.dispose()
        _restore_rooms(saved_rooms)
        sync_post_import_schema_and_data()
        flag_default_password_users()
        return "postgresql"

    # SQLite Auto-Adaptation Mode
    sqlite_sql = convert_postgres_sql_to_sqlite(pg_sql)
    os.makedirs(os.path.dirname(SQLITE_DUMP_PATH), exist_ok=True)
    with open(SQLITE_DUMP_PATH, "w", encoding="utf-8") as f:
        f.write(sqlite_sql)

    db.session.remove()
    db.engine.dispose()
    raw_conn = db.engine.raw_connection()
    try:
        raw_conn.executescript(sqlite_sql)
        raw_conn.commit()
    finally:
        raw_conn.close()

    _restore_rooms(saved_rooms)
    sync_post_import_schema_and_data()
    flag_default_password_users()
    return "sqlite"


def seed_database(force_reload_sql: bool = False):
    """
    Non-destructive database initializer:
    - NEVER overwrites or duplicates imported records if University or User already has rows
      (unless force_reload_sql=True).
    - If empty and database/smart_timetable_postgres.sql exists, automatically imports it and syncs
      all Milestone 1 & 2 tables.
    """
    insp = inspect(db.engine)
    existing_tables = {t.lower() for t in insp.get_table_names()}

    # Clean up any obsolete legacy pre-unification tables in SQLite if present
    if db.engine.dialect.name == "sqlite":
        legacy_obsolete = {"users", "academic_group", "schedule", "exam_schedule", "timetable", "teachers", "courses", "rooms", "groups"}
        found_obsolete = [t for t in insp.get_table_names() if t.lower() in legacy_obsolete]
        if found_obsolete:
            with db.engine.begin() as conn:
                conn.execute(text("PRAGMA foreign_keys=OFF"))
                for t in found_obsolete:
                    conn.execute(text(f'DROP TABLE IF EXISTS "{t}"'))
                conn.execute(text("PRAGMA foreign_keys=ON"))
            insp = inspect(db.engine)
            existing_tables = {t.lower() for t in insp.get_table_names()}

    # SAFETY: the SQL dump is only ever auto-loaded into a database that is PROVABLY empty
    # (tables missing, or both counts == 0). Any error while checking is treated as "has data",
    # so a transient DB hiccup / cold start can never DROP or reset existing users and passwords.
    has_data = False
    if not force_reload_sql and "user" in existing_tables:
        try:
            with db.engine.connect() as conn:
                u_cnt = conn.execute(text('SELECT COUNT(*) FROM "user"')).scalar() or 0
                uni_cnt = (conn.execute(text("SELECT COUNT(*) FROM university")).scalar() or 0) if "university" in existing_tables else 0
                has_data = (u_cnt > 0 or uni_cnt > 0)
        except Exception as exc:
            print(f"[DB][WARN] could not count existing rows ({exc}); assuming data exists, NOT reloading.")
            has_data = True

    if has_data and not force_reload_sql:
        sync_post_import_schema_and_data()
        return

    if os.path.exists(POSTGRES_DUMP_PATH):
        load_postgres_dump_into_db(force_reload=force_reload_sql)
        return

    # Minimal fallback if SQL dump is absent
    migrate_db()
    ensure_default_timeslots()
    if University.query.count() == 0:
        uni = University(name="EMM", domain="karabakh.edu.az", address="Baku, Azerbaijan", founded=2021)
        db.session.add(uni)
        db.session.flush()
    # Create the admin ONLY if no admin exists; an existing admin (hash / must_change_password) is never touched.
    if User.query.filter_by(role="admin").first() is None:
        uni = University.query.first()
        admin = User(
            full_name="University Admin",
            email="admin@karabakh.edu.az",
            password_hash=generate_password_hash(ADMIN_SEED_PASSWORD),
            role="admin",
            university_id=uni.id,
            department="Administration",
            avatar_initials="UA",
            code="a000001",
            must_change_password=True,
        )
        db.session.add(admin)
        db.session.commit()
    sync_post_import_schema_and_data()


def ensure_default_passwords():
    """Preserves all imported scrypt and bcrypt password hashes without overwriting user credentials."""
    return



# ─────────────── PASSWORD-RESET HELPERS ───────────────
def _hash_reset_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode()).hexdigest()

def _generate_reset_token(user) -> str:
    PasswordResetToken.query.filter_by(user_id=user.id, used_at=None).delete()
    raw_token = secrets.token_urlsafe(32)
    token_row = PasswordResetToken(
        user_id=user.id,
        token_hash=_hash_reset_token(raw_token),
        expires_at=datetime.utcnow() + timedelta(hours=1),
    )
    db.session.add(token_row)
    db.session.commit()
    return raw_token

def _get_valid_reset_token(raw_token: str):
    token_hash = _hash_reset_token(raw_token)
    row = PasswordResetToken.query.filter_by(token_hash=token_hash).first()
    if row is None or row.used_at is not None or datetime.utcnow() > row.expires_at:
        return None
    return row

def _send_password_reset_email(user, reset_url: str) -> bool:
    mail_server = os.environ.get("MAIL_SERVER", "")
    mail_port = int(os.environ.get("MAIL_PORT", 587))
    mail_use_tls = os.environ.get("MAIL_USE_TLS", "true").lower() == "true"
    mail_username = os.environ.get("MAIL_USERNAME", "")
    mail_password = os.environ.get("MAIL_PASSWORD", "")
    mail_sender = os.environ.get("MAIL_DEFAULT_SENDER", mail_username)

    name = user.full_name or "User"
    subject = "Password Reset Request – Smart Timetable System"
    html_body = f"""
    <html><body style="font-family:Arial,sans-serif;color:#222;">
      <div style="max-width:560px;margin:0 auto;padding:32px 24px;">
        <h2 style="color:#0f8f5f;">Smart Timetable System</h2>
        <p>Hello <strong>{name}</strong>,</p>
        <p>We received a request to reset your password.
           Click the button below to set a new password:</p>
        <p style="margin:28px 0;">
          <a href="{reset_url}"
             style="background:#0f8f5f;color:#fff;padding:12px 28px;
                    border-radius:6px;text-decoration:none;font-weight:600;">
            Reset Password
          </a>
        </p>
        <p style="font-size:13px;color:#666;">
          Or copy this link into your browser:<br>
          <a href="{reset_url}" style="color:#0f8f5f;">{reset_url}</a>
        </p>
      </div>
    </body></html>
    """
    plain_body = f"Hello {name},\n\nOpen the link below to set a new password:\n{reset_url}\n"

    if not mail_server or not mail_username or not mail_password:
        print("\n" + "=" * 60)
        print("[DEV] SMTP not configured – password reset link:")
        print(reset_url)
        print("=" * 60 + "\n")
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = mail_sender
        msg["To"] = user.email
        msg.attach(MIMEText(plain_body, "plain"))
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(mail_server, mail_port, timeout=15) as smtp:
            if mail_use_tls:
                smtp.starttls()
            smtp.login(mail_username, mail_password)
            smtp.sendmail(mail_sender, user.email, msg.as_string())
        return True
    except Exception as exc:
        print(f"[WARN] Failed to send reset email: {exc}")
        print(f"[DEV] Reset link: {reset_url}")
        return False


# ─────────────── STRICT RBAC & AUTH DECORATORS (FR1, BR9) ───────────────
def render_forbidden_response(message="Access denied (403 Forbidden): insufficient permissions for your role."):
    if request.path.startswith("/api/") or request.is_json:
        return jsonify({"success": False, "error": message}), 403
    flash(message, "error")
    html = (
        '{% extends "base.html" %}'
        '{% block title %}403 Access Denied - Smart Timetable System{% endblock %}'
        '{% block page_title %}<span>Access Denied (403)</span>{% endblock %}'
        '{% block content %}'
        '<div class="panel" style="padding: 48px 24px; text-align: center;">'
        '<i class="fa-solid fa-shield-halved text-danger" style="font-size: 42px; margin-bottom: 14px; display: block;"></i>'
        '<h2 style="font-size: 20px; margin-bottom: 10px;" data-i18n="access_denied_title">403 — Access Denied</h2>'
        f'<p class="text-muted" style="max-width: 520px; margin: 0 auto 20px;">{message}</p>'
        '<a href="{{ url_for(\'index\') }}" class="btn btn-primary"><i class="fa-solid fa-house"></i> Return to Dashboard</a>'
        '</div>'
        '{% endblock %}'
    )
    from flask import render_template_string
    return render_template_string(html), 403


@app.before_request
def enforce_student_read_only_rbac():
    """
    FR1: Students are strictly Read-Only across scheduling, availability, competency, and admin endpoints.
    Any POST/PUT/DELETE/PATCH request by a student (except logout) is rejected with HTTP 403.
    """
    if "user_id" in session and str(session.get("role", "")).lower() == "student":
        if request.method in ("POST", "PUT", "DELETE", "PATCH"):
            allowed_student_posts = {"/logout", "/force-change-password"}
            if request.path not in allowed_student_posts:
                return render_forbidden_response("Access denied (403): Student accounts have strictly Read-Only access.")


FORCE_PW_ALLOWED_PATHS = {"/force-change-password", "/logout"}


@app.before_request
def enforce_first_login_password_change():
    """Blocks every page/API for users flagged must_change_password until they set a new password."""
    if "user_id" not in session:
        return None
    path = request.path
    if path in FORCE_PW_ALLOWED_PATHS or path.startswith("/static/") or "lang" in path.lower():
        return None
    try:
        row = db.session.query(User.must_change_password).filter(User.id == session["user_id"]).first()
    except Exception as exc:
        db.session.rollback()
        app.logger.exception("before_request: could not read must_change_password for user_id=%s: %s", session.get("user_id"), exc)
        return None  # never log the user out because of a transient DB error
    if row is None:
        # account no longer exists in THIS database -> stale session
        app.logger.warning("before_request: session user_id=%s not found in DB; clearing session", session.get("user_id"))
        session.clear()
        return redirect(url_for("login"))
    flagged = row[0]
    if flagged:
        return redirect(url_for("force_change_password"))
    return None


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            if request.path.startswith("/api/") or request.is_json:
                return jsonify({"success": False, "error": "Authentication required."}), 401
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def role_required(*roles):
    allowed_roles = {str(r).strip().lower() for r in roles}
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if "user_id" not in session:
                if request.path.startswith("/api/") or request.is_json:
                    return jsonify({"success": False, "error": "Authentication required."}), 401
                return redirect(url_for("login"))
            current_role = str(session.get("role", "")).strip().lower()
            if current_role not in allowed_roles:
                return render_forbidden_response(
                    f"Access denied (403): Role '{current_role}' is not authorized for this resource."
                )
            return f(*args, **kwargs)
        return decorated
    return decorator


# ─────────────── AUTH & PASSWORD RESET ROUTES ───────────────
@app.route("/")
@app.route("/dashboard")
def index():
    if "user_id" in session:
        role = str(session.get("role", "")).lower()
        if role == "student": return redirect(url_for("student_dashboard"))
        if role == "teacher": return redirect(url_for("teacher_dashboard"))
        if role == "admin": return redirect(url_for("admin_dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("index"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            uni = db.session.get(University, user.university_id) if user.university_id else University.query.first()
            session.permanent = True
            session["user_id"] = user.id
            session["role"] = str(user.role).lower()
            session["full_name"] = user.full_name
            session["university_name"] = uni.name if uni else "University"
            session["avatar"] = user.avatar_initials
            if password in default_passwords_for_role(user.role) and not user.must_change_password:
                user.must_change_password = True
                db.session.commit()
            if user.must_change_password:
                return redirect(url_for("force_change_password"))
            if session["role"] == "student": return redirect(url_for("student_dashboard"))
            if session["role"] == "teacher": return redirect(url_for("teacher_dashboard"))
            if session["role"] == "admin": return redirect(url_for("admin_dashboard"))
        flash("Invalid email or password. Please check your credentials and try again.", "error")
    return render_template("login.html", default_password=DEFAULT_PASSWORD)

@app.route("/api/health-db")
def health_db():
    """Safe diagnostics: no URLs, passwords or user data are exposed."""
    info = {
        "dialect": db.engine.dialect.name,
        "db_env_var": DB_ENV_VAR_USED or "NONE",
        "secret_key_from_env": SECRET_KEY_FROM_ENV,
        "user_count": None,
        "has_must_change_col": False,
        "is_vercel": IS_VERCEL,
    }
    try:
        info["user_count"] = db.session.execute(text('SELECT COUNT(*) FROM "user"')).scalar()
        info["has_must_change_col"] = any(c["name"] == "must_change_password" for c in inspect(db.engine).get_columns("user"))
    except Exception:
        db.session.rollback()
    return jsonify(info)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    """
    Full Password Reset flow:
    - Generates a secure token & reset URL
    - Sends email if SMTP is configured
    - Provides direct in-browser reset link + one-click reset to default (123456789)
    """
    generated_reset_url = None
    target_user = None
    reset_mode = None

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        action = request.form.get("action", "link").strip()
        user = User.query.filter_by(email=email).first()

        if not user:
            flash(
                f"No account found for '{email}'. Predefined accounts: student@karabakh.edu.az, teacher@karabakh.edu.az, admin@karabakh.edu.az.",
                "error",
            )
            return render_template("forgot_password.html", default_password=DEFAULT_PASSWORD)

        if action == "quick_default":
            user.password_hash = generate_password_hash(DEFAULT_PASSWORD)
            user.must_change_password = True
            PasswordResetToken.query.filter_by(user_id=user.id, used_at=None).delete()
            db.session.commit()
            flash(
                f"Password for {user.email} ({user.role.capitalize()}) has been reset to default: {DEFAULT_PASSWORD}. You can now sign in.",
                "success",
            )
            return redirect(url_for("login"))

        raw_token = _generate_reset_token(user)
        base_url = os.environ.get("BASE_URL", "").rstrip("/") or request.host_url.rstrip("/")
        reset_url = f"{base_url}/reset-password/{raw_token}"
        email_sent = _send_password_reset_email(user, reset_url)

        generated_reset_url = url_for("reset_password", token=raw_token)
        target_user = user
        reset_mode = "email" if email_sent else "direct"

        if email_sent:
            flash(f"A password reset link has been sent to {user.email}.", "success")
        else:
            flash("Password reset token generated! Click 'Continue to Set New Password' below to reset immediately.", "success")

    return render_template(
        "forgot_password.html",
        generated_reset_url=generated_reset_url,
        target_user=target_user,
        reset_mode=reset_mode,
        default_password=DEFAULT_PASSWORD,
    )

@app.route("/force-change-password", methods=["GET", "POST"])
def force_change_password():
    if "user_id" not in session:
        return redirect(url_for("login"))
    user = db.session.get(User, session["user_id"])
    if user is None:
        session.clear()
        return redirect(url_for("login"))
    if not user.must_change_password:
        return redirect(url_for("index"))

    if request.method == "POST":
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")
        error = None
        if new_password != confirm_password:
            error = "Passwords do not match."
        else:
            ok, policy_err = validate_password_policy(new_password, user=user, disallow_current=True)
            if not ok:
                error = policy_err
        if error:
            flash(error, "error")
            return render_template("force_change_password.html", user=user)

        try:
            user.password_hash = generate_password_hash(new_password)
            user.must_change_password = False
            db.session.commit()
            # Re-read from the database to prove the new hash really persisted
            db.session.expire_all()
            fresh = db.session.get(User, user.id)
            if fresh is None or fresh.must_change_password or not check_password_hash(fresh.password_hash, new_password):
                raise RuntimeError("password change was not persisted")
            app.logger.info("Password change persisted for user_id=%s", user.id)
        except Exception as exc:
            db.session.rollback()
            app.logger.exception("force_change_password commit failed: %s", exc)
            flash(f"Could not save the new password: {type(exc).__name__}: {exc}", "error")
            return render_template("force_change_password.html", user=user)
        # Keep the authenticated session alive (refresh identity keys; never clear)
        session["user_id"] = user.id
        session["role"] = str(user.role).lower()
        session["full_name"] = user.full_name
        session.permanent = True
        session.modified = True
        flash("Your password has been updated.", "success")
        return redirect(url_for("index"))

    return render_template("force_change_password.html", user=user)


@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    token_row = _get_valid_reset_token(token)
    if token_row is None:
        flash(
            "This password reset link is invalid, has expired, or has already been used. Please request a new one.",
            "error",
        )
        return redirect(url_for("forgot_password"))

    user = db.session.get(User, token_row.user_id)
    if user is None:
        flash("User not found.", "error")
        return redirect(url_for("login"))

    if request.method == "POST":
        token_row = _get_valid_reset_token(token)
        if token_row is None:
            flash("This link is no longer valid. Please request a new reset link.", "error")
            return redirect(url_for("forgot_password"))

        action = request.form.get("action", "custom")
        if action == "reset_default":
            new_password = DEFAULT_PASSWORD
            confirm_password = DEFAULT_PASSWORD
        else:
            new_password = request.form.get("new_password", "")
            confirm_password = request.form.get("confirm_password", "")

        if new_password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("reset_password.html", token=token, user=user, default_password=DEFAULT_PASSWORD)

        if action != "reset_default":
            ok, policy_err = validate_password_policy(new_password, user=user, disallow_current=True)
            if not ok:
                flash(policy_err, "error")
                return render_template("reset_password.html", token=token, user=user, default_password=DEFAULT_PASSWORD)

        user.password_hash = generate_password_hash(new_password)
        user.must_change_password = (new_password in default_passwords_for_role(user.role))
        token_row.used_at = datetime.utcnow()
        db.session.commit()

        flash("Your password has been updated! Please log in with your new password.", "success")
        return redirect(url_for("login"))

    return render_template("reset_password.html", token=token, user=user, default_password=DEFAULT_PASSWORD)


# ─────────────── STUDENT PORTAL ROUTES (BR9, FR7) ───────────────
@app.route("/student/dashboard")
@role_required("student")
def student_dashboard():
    user = db.session.get(User, session["user_id"])
    enrollments = Enrollment.query.filter_by(student_id=user.id).all()
    courses, grades_list = [], []
    avg_grade, avg_att = 0, 0
    for e in enrollments:
        c = db.session.get(Course, e.course_id)
        t = db.session.get(User, c.teacher_id) if c else None
        courses.append({"course": c, "teacher": t, "enrollment": e})
        if e.grade: grades_list.append(e.grade)
        if e.attendance: avg_att += e.attendance
    avg_grade = round(sum(grades_list) / len(grades_list), 1) if grades_list else 0
    avg_att = round(avg_att / len(enrollments), 1) if enrollments else 0

    is_published = get_publish_status()
    if is_published:
        if user.group_id:
            schedule = ScheduleEntry.query.filter_by(group_id=user.group_id).all()
        else:
            student_course_ids = [e.course_id for e in enrollments]
            schedule = ScheduleEntry.query.filter(ScheduleEntry.course_id.in_(student_course_ids)).all() if student_course_ids else []
    else:
        schedule = []

    entries = build_timetable_context(schedule)
    announcements = build_recent_announcements("student") + [
        {"title": "Midterm & Final Exam Schedule available in Exam Portal", "date": "May 15, 2026", "type": "important"},
        {"title": "Lab sessions moved to Lab-2 this week", "date": "May 12, 2026", "type": "info"},
    ]
    user_group = db.session.get(Group, user.group_id) if user.group_id else None
    classmates_count = User.query.filter_by(role="student", group_id=user.group_id).count() if user.group_id else 0

    upcoming_exams = []
    if get_exam_publish_status() and user.group_id:
        upcoming_exams = (
            Exam.query
            .filter_by(group_id=user.group_id)
            .order_by(Exam.exam_date.asc(), Exam.start_time.asc())
            .limit(5)
            .all()
        )

    return render_template("student_dashboard.html", user=user, courses=courses,
                           avg_grade=avg_grade, avg_att=avg_att,
                           timetable=entries, announcements=announcements,
                           upcoming_exams=upcoming_exams,
                           is_published=is_published, user_group=user_group,
                           classmates_count=classmates_count)


@app.route("/student/timetable")
@role_required("student")
def student_timetable():
    user = db.session.get(User, session["user_id"])
    req_gid = request.args.get("group_id")
    if req_gid is not None and str(req_gid).strip() != "":
        if not str(req_gid).isdigit() or int(req_gid) != (user.group_id or -1):
            return render_forbidden_response(
                "Access denied (BR9): Students are strictly isolated to their own academic group's timetable."
            )

    is_published = get_publish_status()
    user_group = db.session.get(Group, user.group_id) if user.group_id else None
    if is_published:
        if user.group_id:
            schedule = ScheduleEntry.query.filter_by(group_id=user.group_id).order_by(ScheduleEntry.day, ScheduleEntry.time_start).all()
        else:
            enrollments = Enrollment.query.filter_by(student_id=user.id).all()
            ids = [e.course_id for e in enrollments]
            schedule = ScheduleEntry.query.filter(ScheduleEntry.course_id.in_(ids)).order_by(ScheduleEntry.day, ScheduleEntry.time_start).all() if ids else []
    else:
        schedule = []
    entries = build_timetable_context(schedule)
    days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    timetable_by_day = {day: [] for day in days_order}
    for item in entries:
        day = item["entry"].day
        if day in timetable_by_day:
            timetable_by_day[day].append(item)
    return render_template("student_timetable.html", user=user,
                           timetable_by_day=timetable_by_day, days_order=days_order,
                           is_published=is_published, total=len(entries), user_group=user_group)


@app.route("/student/group")
@app.route("/student/classmates")
@app.route("/student/classmates/<int:group_id>")
@role_required("student")
def student_classmates(group_id=None):
    """BR9 & FR7: Displays the student's own academic group overview and classmates list."""
    user = db.session.get(User, session["user_id"])
    req_gid = group_id if group_id is not None else request.args.get("group_id")
    if req_gid is not None and str(req_gid).strip() != "":
        if not str(req_gid).isdigit() or int(req_gid) != (user.group_id or -1):
            return render_forbidden_response(
                "Access denied (BR9): You can only view classmates belonging to your own academic group."
            )

    user_group = db.session.get(Group, user.group_id) if user.group_id else None
    classmates = (
        User.query.filter_by(role="student", group_id=user.group_id)
        .order_by(User.last_name.asc(), User.first_name.asc())
        .all()
        if user.group_id else [user]
    )
    subgroups = calculate_lab_subgroups(user_group.student_count if user_group else len(classmates))
    return render_template(
        "student_classmates.html",
        user=user,
        user_group=user_group,
        classmates=classmates,
        subgroups=subgroups,
    )


@app.route("/api/student/classmates")
@app.route("/api/student/classmates/<int:group_id>")
@role_required("student")
def api_student_classmates(group_id=None):
    user = db.session.get(User, session["user_id"])
    req_gid = group_id if group_id is not None else request.args.get("group_id")
    if req_gid is not None and str(req_gid).strip() != "":
        if not str(req_gid).isdigit() or int(req_gid) != (user.group_id or -1):
            return jsonify({
                "success": False,
                "error": "Access denied (BR9): Students can only view classmates in their own academic group.",
            }), 403

    user_group = db.session.get(Group, user.group_id) if user.group_id else None
    classmates = (
        User.query.filter_by(role="student", group_id=user.group_id)
        .order_by(User.last_name.asc(), User.first_name.asc())
        .all()
        if user.group_id else [user]
    )
    return jsonify({
        "success": True,
        "group": {
            "group_id": user_group.group_id if user_group else None,
            "group_name": user_group.group_name if user_group else None,
            "student_count": user_group.student_count if user_group else len(classmates),
            "faculty_name": (user_group.faculty.name if user_group and user_group.faculty else (user_group.faculty_name if user_group else None)),
            "academic_year": user_group.academic_year if user_group else user.year,
        },
        "classmates": [
            {
                "user_id": s.user_id,
                "first_name": s.first_name,
                "last_name": s.last_name,
                "full_name": s.full_name,
                "email": s.email,
                "department": s.department,
                "academic_year": s.year,
            }
            for s in classmates
        ],
    })


# ─────────────── TEACHER PORTAL ROUTES (BR3, BR4, FR3, FR4) ───────────────
@app.route("/teacher/dashboard")
@role_required("teacher")
def teacher_dashboard():
    user = db.session.get(User, session["user_id"])
    assigned_ids = {r[0] for r in db.session.query(TeachingAssignment.course_id)
                    .filter(TeachingAssignment.teacher_id == user.id).all()}
    my_courses = Course.query.filter(
        db.or_(Course.teacher_id == user.id, Course.id.in_(assigned_ids) if assigned_ids else db.false())
    ).order_by(Course.id.asc()).all()
    my_groups = (Group.query.join(TeachingAssignment, TeachingAssignment.group_id == Group.id)
                 .filter(TeachingAssignment.teacher_id == user.id).order_by(Group.name.asc()).all())

    is_published = get_publish_status()
    if is_published:
        schedule = ScheduleEntry.query.filter_by(teacher_id=user.id).all()
    else:
        schedule = []

    entries = build_timetable_context(schedule)
    student_count = 0
    course_details = []
    for c in my_courses:
        enrolled = Enrollment.query.filter_by(course_id=c.id).count()
        student_count += enrolled
        course_details.append({"course": c, "students": enrolled})
    grade_data = []
    for c in my_courses:
        enrollments = Enrollment.query.filter_by(course_id=c.id).all()
        for e in enrollments:
            s = db.session.get(User, e.student_id)
            if s:
                grade_data.append({"student": s, "course": c, "grade": e.grade,
                                   "attendance": e.attendance})
    weekly_hours = len(schedule) * 1.5 if is_published else 0
    pending = sum(1 for e in Enrollment.query.all() if not e.grade)

    upcoming_exams = []
    if get_exam_publish_status():
        upcoming_exams = (
            Exam.query
            .filter(Exam.teacher_id == user.id)
            .order_by(Exam.exam_date.asc(), Exam.start_time.asc())
            .limit(5)
            .all()
        )

    process_announcement_lifecycle()
    all_courses = eligible_courses_for_teacher(user)
    held_codes = teacher_course_codes(user.id)
    competent_course_ids = {c.id for c in all_courses if c.code in held_codes}
    open_anns = [a for a in CrossFacultyAnnouncement.query.filter_by(status="open")
                 .order_by(CrossFacultyAnnouncement.created_at.desc()).all()
                 if teacher_matches_announcement(user, a) and a.course.code not in held_codes]
    auto_notices = (CrossFacultyAnnouncement.query
                    .filter_by(status="auto_assigned", assigned_teacher_id=user.id)
                    .order_by(CrossFacultyAnnouncement.created_at.desc()).limit(3).all())
    return render_template("teacher_dashboard.html", user=user, courses=course_details, my_groups=my_groups,
                           timetable=entries, grade_data=grade_data,
                           student_count=student_count, weekly_hours=weekly_hours,
                           upcoming_exams=upcoming_exams,
                           pending=pending, is_published=is_published,
                           all_courses=all_courses,
                           competent_course_ids=competent_course_ids,
                           open_announcements=open_anns, auto_notices=auto_notices,
                           limit_info=get_course_limit_info(user, len(held_codes)),
                           limit_reached_msg=COURSE_LIMIT_REACHED_MSG)


def process_announcement_lifecycle():
    """Generates missing cross-faculty announcements and runs deadline-based fallback assignment."""
    try:
        generate_cross_faculty_announcements()
        auto_assign_open_announcements(force=False)
    except Exception:
        db.session.rollback()


@app.route("/teacher/announcements/<int:ann_id>/claim", methods=["POST"])
@role_required("teacher")
def claim_announcement(ann_id):
    user = db.session.get(User, session["user_id"])
    ok, status, msg, code = claim_cross_faculty_announcement(user, ann_id)
    wants_json = request.is_json or request.headers.get("X-Requested-With") == "fetch"
    if wants_json:
        return jsonify({"success": ok, "error": None if ok else msg, "error_code": code}), status
    flash("Fənn sizə təyin edildi" if ok else msg, "success" if ok else "error")
    return redirect(url_for("teacher_dashboard"))


def _update_teacher_competencies(actor_user, data):
    """
    Updates TEACHER_COMPETENCY records for a teacher (BR3, FR4).
    Teachers can only modify their own competencies; Admins can modify any teacher's competencies.
    Returns: (ok: bool, status_code: int, message: str, payload: dict, target_tid: int)
    """
    req_tid = data.get("teacher_id")
    if req_tid is not None and str(req_tid).strip() != "":
        if not str(req_tid).isdigit():
            return False, 400, "Invalid teacher_id.", {"success": False, "error": "Invalid teacher_id."}, actor_user.id
        target_tid = int(req_tid)
        if actor_user.role != "admin" and target_tid != actor_user.id:
            err_msg = "Access denied (403): Teachers can only update their own course competencies."
            return False, 403, err_msg, {"success": False, "error": err_msg}, actor_user.id
    else:
        target_tid = actor_user.id

    target_teacher = db.session.get(User, target_tid)
    if not target_teacher or target_teacher.role != "teacher":
        err_msg = "Target teacher account was not found."
        return False, 404, err_msg, {"success": False, "error": err_msg}, target_tid

    raw_cids = []
    if hasattr(data, "getlist"):
        raw_cids = data.getlist("course_ids") or data.getlist("course_id")
    elif isinstance(data, dict):
        val = data.get("course_ids") if "course_ids" in data else data.get("course_id")
        if isinstance(val, list):
            raw_cids = val
        elif val not in (None, ""):
            raw_cids = [val]

    valid_cids = set()
    for raw_c in raw_cids:
        if str(raw_c).isdigit():
            c_obj = db.session.get(Course, int(raw_c))
            if c_obj:
                valid_cids.add(c_obj.course_id)
        else:
            c_obj = Course.query.filter(db.func.upper(Course.course_code) == str(raw_c).strip().upper()).first()
            if c_obj:
                valid_cids.add(c_obj.course_id)

    action = str(data.get("action") or "replace").strip().lower()

    # Work by distinct course code (a code can have several section rows).
    req_codes = {db.session.get(Course, cid).code for cid in valid_cids}
    current_codes = teacher_course_codes(target_teacher.id)

    # Faculty separation: teachers may only add courses of their own faculty (admins may assign anything).
    if actor_user.role != "admin" and action != "remove":
        groups = course_sections_by_code()
        for code in req_codes - current_codes:
            if not any(s.faculty_id == target_teacher.faculty_id for s in groups.get(code, [])):
                err_msg = "Bu fənn sizin fakültəyə aid deyil"
                return False, 403, err_msg, {"success": False, "error": err_msg, "error_code": "wrong_faculty"}, target_teacher.id

    # Course limit enforcement (hard cap = base_limit + max_extra_limit). NULL rule = no blocking.
    if action == "add":
        resulting = current_codes | req_codes
    elif action == "remove":
        resulting = current_codes - req_codes
    else:
        resulting = set(req_codes)
    limit_info = get_course_limit_info(target_teacher, len(resulting))
    if limit_info["configured"] and len(resulting) > limit_info["hard_max"] and len(resulting) > len(current_codes):
        payload = {
            "success": False,
            "error": COURSE_LIMIT_REACHED_MSG,
            "error_code": "course_limit_reached",
            "limit": get_course_limit_info(target_teacher, len(current_codes)),
        }
        return False, 400, COURSE_LIMIT_REACHED_MSG, payload, target_teacher.id

    set_teacher_course_codes(target_teacher.id, req_codes, mode=("add" if action == "add" else "remove" if action == "remove" else "replace"))

    db.session.commit()
    updated_comps = TeacherCompetency.query.filter_by(teacher_id=target_teacher.id).all()
    msg = f"Updated course competencies for {target_teacher.full_name} ({teacher_course_count(target_teacher.id)} course(s) qualified)."
    payload = {
        "success": True,
        "message": msg,
        "teacher_id": target_teacher.id,
        "course_ids": [c.course_id for c in updated_comps],
        "limit": get_course_limit_info(target_teacher),
        "competencies": [
            {
                "competency_id": c.competency_id,
                "teacher_id": c.teacher_id,
                "course_id": c.course_id,
                "course_code": c.course.course_code if c.course else None,
                "course_name": c.course.course_name if c.course else None,
            }
            for c in updated_comps
        ],
    }
    return True, 200, msg, payload, target_teacher.id


@app.route("/teacher/competencies", methods=["GET", "POST"])
@role_required("teacher", "admin")
def teacher_competencies():
    user = db.session.get(User, session["user_id"])
    if request.method == "GET":
        if user.role == "admin":
            return redirect(url_for("admin_teachers"))
        return redirect(url_for("teacher_dashboard"))

    data = request.form if request.form else (request.get_json(silent=True) or {})
    ok, status_code, msg, _payload, _tid = _update_teacher_competencies(user, data)
    if not ok and status_code == 403:
        return render_forbidden_response(msg)
    flash(msg, "success" if ok else "error")
    default_ep = "admin_teachers" if user.role == "admin" else "teacher_dashboard"
    return redirect(get_form_redirect_target(default_ep))


@app.route("/api/teacher/competencies", methods=["GET", "POST", "PUT", "DELETE"])
@role_required("teacher", "admin")
def api_teacher_competencies():
    user = db.session.get(User, session["user_id"])
    if request.method == "GET":
        req_tid = request.args.get("teacher_id")
        if req_tid and str(req_tid).isdigit():
            target_tid = int(req_tid)
            if user.role != "admin" and target_tid != user.id:
                return jsonify({"success": False, "error": "Access denied (403)."}), 403
        else:
            target_tid = user.id
        comps = TeacherCompetency.query.filter_by(teacher_id=target_tid).all()
        return jsonify({
            "success": True,
            "teacher_id": target_tid,
            "course_ids": [c.course_id for c in comps],
            "competencies": [
                {
                    "competency_id": c.competency_id,
                    "teacher_id": c.teacher_id,
                    "course_id": c.course_id,
                    "course_code": c.course.course_code if c.course else None,
                    "course_name": c.course.course_name if c.course else None,
                }
                for c in comps
            ],
        })

    data = dict(request.get_json(silent=True) or request.form or {})
    if request.method == "DELETE" and "action" not in data:
        data["action"] = "remove"
    _ok, status_code, _msg, payload, _tid = _update_teacher_competencies(user, data)
    return jsonify(payload), status_code


@app.route("/teacher/timetable")
@role_required("teacher")
def teacher_timetable():
    user = db.session.get(User, session["user_id"])
    return render_template("teacher_timetable.html", **build_teacher_timetable_context(user))


def build_teacher_availability_context(user, target_teacher_id=None):
    ensure_default_timeslots()
    all_teachers = User.query.filter_by(role="teacher").order_by(User.full_name.asc()).all()
    if user.role == "admin":
        req_tid = target_teacher_id or request.args.get("teacher_id", type=int) or request.form.get("teacher_id", type=int)
        target_teacher = db.session.get(User, req_tid) if req_tid else (all_teachers[0] if all_teachers else user)
        if not target_teacher or target_teacher.role != "teacher":
            target_teacher = all_teachers[0] if all_teachers else user
    else:
        target_teacher = user

    avail_rows = (
        TeacherAvailability.query
        .filter_by(teacher_id=target_teacher.id)
        .order_by(TeacherAvailability.id.asc())
        .all()
        if target_teacher else []
    )
    day_order = {d: i for i, d in enumerate(WEEKDAYS + ["Saturday", "Sunday"])}
    avail_rows.sort(key=lambda r: (day_order.get(r.day, 99), r.start_time, r.end_time))

    timeslots = Timeslot.query.order_by(Timeslot.start_time.asc(), Timeslot.end_time.asc()).all()
    available_keys = {
        f"{r.day_of_week}::{r.timeslot_id}"
        for r in avail_rows
        if (r.availability_status or "available") == "available" and r.timeslot_id
    }
    all_courses = Course.query.order_by(Course.code.asc()).all()
    competent_course_ids = {
        comp.course_id for comp in TeacherCompetency.query.filter_by(teacher_id=target_teacher.id).all()
    } if target_teacher else set()

    deadline = get_availability_deadline()
    expired = is_availability_deadline_expired()
    is_locked = bool(expired and user.role != "admin")

    return {
        "user": user,
        "availability_unlocked": bool(competent_course_ids) or user.role == "admin",
        "competency_count": len(competent_course_ids),
        "target_teacher": target_teacher,
        "all_teachers": all_teachers,
        "availability_rows": avail_rows,
        "timeslots": timeslots,
        "available_matrix_keys": available_keys,
        "all_courses": all_courses,
        "competent_course_ids": competent_course_ids,
        "availability_deadline": deadline,
        "availability_deadline_display": format_deadline_display(deadline),
        "availability_deadline_input": format_deadline_input(deadline),
        "is_deadline_expired": expired,
        "is_availability_locked": is_locked,
        "weekdays": WEEKDAYS,
    }


def _save_or_update_teacher_availability(user, data):
    """
    Shared business logic for creating, updating, or deleting teacher availability slots.
    Supports both 3NF timeslot_id / matrix_slots and custom start_time/end_time.
    Enforces availability_deadline and teacher isolation for non-admin users.
    Returns: (ok: bool, status_code: int, message: str, payload: dict, target_tid: int)
    """
    if user.role != "admin" and is_availability_deadline_expired():
        err_msg = (
            f"The teacher availability submission deadline ({format_deadline_display()}) has passed. "
            "Creating or editing availability is locked."
        )
        return False, 403, err_msg, {"success": False, "error": err_msg, "deadline_expired": True}, user.id

    target_tid = user.id
    if data.get("teacher_id") not in (None, ""):
        try:
            req_tid = int(data.get("teacher_id"))
        except (TypeError, ValueError):
            req_tid = user.id
        if user.role != "admin" and req_tid != user.id:
            err_msg = "Access denied (403): You can only modify your own availability."
            return False, 403, err_msg, {"success": False, "error": err_msg}, user.id
        target_tid = req_tid

    target_teacher = db.session.get(User, target_tid)
    if not target_teacher or target_teacher.role not in ("teacher", "admin"):
        err_msg = "Target teacher account was not found."
        return False, 400, err_msg, {"success": False, "error": err_msg}, target_tid

    action = str(data.get("action") or "save").strip().lower()
    if (user.role != "admin" and action != "delete"
            and not TeacherCompetency.query.filter_by(teacher_id=target_teacher.id).first()):
        err_msg = "Uyğunluq saatlarını təyin etmək üçün əvvəlcə tədris edəcəyiniz fənləri əlavə edin"
        return False, 400, err_msg, {"success": False, "error": err_msg, "error_code": "no_courses_selected"}, target_tid
    if action == "delete":
        avail_id = data.get("avail_id") or data.get("id")
        row = db.session.get(TeacherAvailability, int(avail_id)) if avail_id and str(avail_id).isdigit() else None
        if not row or (user.role != "admin" and row.teacher_id != user.id):
            err_msg = "Availability entry not found."
            return False, 404, err_msg, {"success": False, "error": err_msg}, target_tid
        db.session.delete(row)
        db.session.commit()
        msg = "Availability slot removed."
        return True, 200, msg, {"success": True, "message": msg}, target_tid

    # Support 3NF Day x Timeslot matrix submission
    if action == "matrix":
        raw_pairs = data.getlist("matrix_slots") if hasattr(data, "getlist") else (data.get("matrix_slots") or [])
        TeacherAvailability.query.filter_by(teacher_id=target_teacher.id).delete()
        saved_count = 0
        seen_pairs = set()
        for pair_str in raw_pairs:
            if "::" not in str(pair_str):
                continue
            d_part, ts_part = str(pair_str).split("::", 1)
            d_norm = normalize_day(d_part)
            if not d_norm or not ts_part.isdigit():
                continue
            ts_obj = db.session.get(Timeslot, int(ts_part))
            if not ts_obj or (d_norm, ts_obj.timeslot_id) in seen_pairs:
                continue
            seen_pairs.add((d_norm, ts_obj.timeslot_id))
            db.session.add(TeacherAvailability(
                teacher_id=target_teacher.id,
                day=d_norm,
                timeslot_id=ts_obj.timeslot_id,
                start_time=ts_obj.start_time,
                end_time=ts_obj.end_time,
                availability_status="available",
                notes=f"Timeslot: {ts_obj.slot_label}",
            ))
            saved_count += 1
        db.session.commit()
        msg = f"Saved {saved_count} weekly timeslot availability window(s) for {target_teacher.full_name}."
        return True, 200, msg, {"success": True, "message": msg, "count": saved_count}, target_tid

    slots_payload = data.get("slots") if isinstance(data, dict) and isinstance(data.get("slots"), list) else None
    if slots_payload is not None:
        if data.get("replace_all", True):
            TeacherAvailability.query.filter_by(teacher_id=target_teacher.id).delete()
        saved_rows = []
        for s_item in slots_payload:
            d_val = normalize_day(s_item.get("day") or s_item.get("day_of_week"))
            ts_id_item = s_item.get("timeslot_id")
            ts_obj = db.session.get(Timeslot, int(ts_id_item)) if str(ts_id_item or "").isdigit() else None
            if ts_obj:
                st_str, et_str = ts_obj.start_time, ts_obj.end_time
            else:
                st_min = parse_time_value(s_item.get("start_time"))
                et_min = parse_time_value(s_item.get("end_time"))
                if not d_val or st_min is None or et_min is None or st_min >= et_min:
                    db.session.rollback()
                    err_msg = "Invalid day or time range in availability slots."
                    return False, 400, err_msg, {"success": False, "error": err_msg}, target_tid
                st_str, et_str = format_time_minutes(st_min), format_time_minutes(et_min)
                ts_obj = get_or_create_timeslot(st_str, et_str)
            status_val = str(s_item.get("availability_status") or "available").strip().lower()
            if status_val not in ("available", "unavailable"):
                status_val = "available"
            new_row = TeacherAvailability(
                teacher_id=target_teacher.id,
                day=d_val,
                timeslot_id=ts_obj.timeslot_id,
                start_time=st_str,
                end_time=et_str,
                availability_status=status_val,
                notes=str(s_item.get("notes") or "")[:300],
            )
            db.session.add(new_row)
            saved_rows.append(new_row)
        db.session.commit()
        msg = "Teacher availability updated successfully."
        return True, 200, msg, {"success": True, "message": msg, "count": len(saved_rows)}, target_tid

    day = normalize_day(data.get("day") or data.get("day_of_week"))
    raw_ts_id = data.get("timeslot_id")
    ts_obj = db.session.get(Timeslot, int(raw_ts_id)) if str(raw_ts_id or "").isdigit() else None

    if ts_obj and not (data.get("use_custom_time") in ("1", "true", "on")):
        st_str, et_str = ts_obj.start_time, ts_obj.end_time
        start_min, end_min = parse_time_value(st_str), parse_time_value(et_str)
    else:
        start_min = parse_time_value(data.get("start_time"))
        end_min = parse_time_value(data.get("end_time"))
        st_str = format_time_minutes(start_min) if start_min is not None else ""
        et_str = format_time_minutes(end_min) if end_min is not None else ""
        if start_min is not None and end_min is not None and start_min < end_min:
            ts_obj = get_or_create_timeslot(st_str, et_str)

    status_val = str(data.get("availability_status") or "available").strip().lower()
    if status_val not in ("available", "unavailable"):
        status_val = "available"
    notes = str(data.get("notes") or "").strip()[:300]
    avail_id = data.get("avail_id") or data.get("id")

    if not day or day not in (WEEKDAYS + ["Saturday", "Sunday"]):
        err_msg = "Please select a valid day of the week."
        return False, 400, err_msg, {"success": False, "error": err_msg}, target_tid

    if start_min is None or end_min is None or start_min >= end_min or not ts_obj:
        err_msg = "End time must be after start time."
        return False, 400, err_msg, {"success": False, "error": err_msg}, target_tid

    if avail_id and str(avail_id).isdigit():
        row = db.session.get(TeacherAvailability, int(avail_id))
        if not row or (user.role != "admin" and row.teacher_id != user.id):
            err_msg = "Availability slot not found."
            return False, 404, err_msg, {"success": False, "error": err_msg}, target_tid
        row.day = day
        row.timeslot_id = ts_obj.timeslot_id
        row.start_time = st_str
        row.end_time = et_str
        row.availability_status = status_val
        row.notes = notes
        row.updated_at = datetime.utcnow()
    else:
        existing = TeacherAvailability.query.filter_by(
            teacher_id=target_teacher.id, day=day, start_time=st_str, end_time=et_str
        ).first()
        if existing:
            existing.timeslot_id = ts_obj.id if ts_obj else existing.timeslot_id
            existing.availability_status = status_val
            existing.notes = notes
            existing.updated_at = datetime.utcnow()
            row = existing
        else:
            row = TeacherAvailability(
                teacher_id=target_teacher.id,
                day=day,
                timeslot_id=ts_obj.timeslot_id,
                start_time=st_str,
                end_time=et_str,
                availability_status=status_val,
                notes=notes,
            )
            db.session.add(row)

    db.session.commit()
    msg = f"Availability for {day} ({st_str} - {et_str}) saved successfully."
    payload = {
        "success": True,
        "message": msg,
        "availability": {
            "id": row.id,
            "availability_id": row.availability_id,
            "teacher_id": row.teacher_id,
            "day": row.day,
            "day_of_week": row.day_of_week,
            "timeslot_id": row.timeslot_id,
            "start_time": row.start_time,
            "end_time": row.end_time,
            "availability_status": row.availability_status,
            "notes": row.notes or "",
        },
    }
    return True, 200, msg, payload, target_teacher.id


@app.route("/teacher/availability", methods=["GET", "POST"])
@role_required("teacher", "admin")
def teacher_availability():
    user = db.session.get(User, session["user_id"])
    if request.method == "GET":
        req_tid = request.args.get("teacher_id", type=int)
        if user.role != "admin" and req_tid is not None and int(req_tid) != int(user.id):
            return render_forbidden_response(
                "Access denied: Teachers can only view and manage their own availability."
            )
        ctx = build_teacher_availability_context(user)
        return render_template("teacher_availability.html", **ctx)

    data = request.form if request.form else (request.get_json(silent=True) or {})
    ok, status_code, msg, _payload, target_tid = _save_or_update_teacher_availability(user, data)
    if not ok:
        flash(msg, "error")
        return render_template("teacher_availability.html", **build_teacher_availability_context(user, target_tid)), status_code

    flash(msg, "success")
    redirect_target = get_form_redirect_target("teacher_availability")
    if user.role == "admin" and "teacher_id=" not in redirect_target:
        return redirect(url_for("teacher_availability", teacher_id=target_tid))
    return redirect(redirect_target)


@app.route("/teacher/availability/save", methods=["POST"])
@role_required("teacher", "admin")
def save_teacher_availability():
    return teacher_availability()


@app.route("/api/teacher/availability", methods=["GET", "POST", "PUT"])
@role_required("teacher", "admin")
def api_teacher_availability():
    user = db.session.get(User, session["user_id"])
    if request.method == "GET":
        req_tid = request.args.get("teacher_id", type=int)
        if user.role != "admin" and req_tid is not None and int(req_tid) != int(user.id):
            return jsonify({
                "success": False,
                "error": "Access denied: Teachers can only view and manage their own availability.",
            }), 403
        ctx = build_teacher_availability_context(user)
        return jsonify({
            "success": True,
            "teacher_id": ctx["target_teacher"].id if ctx["target_teacher"] else None,
            "availability_deadline": ctx["availability_deadline_display"] or None,
            "is_deadline_expired": ctx["is_deadline_expired"],
            "is_locked": ctx["is_availability_locked"],
            "availability": [
                {
                    "id": r.id,
                    "teacher_id": r.teacher_id,
                    "day": r.day,
                    "start_time": r.start_time,
                    "end_time": r.end_time,
                    "availability_status": r.availability_status,
                    "notes": r.notes or "",
                }
                for r in ctx["availability_rows"]
            ],
        })

    data = request.get_json(silent=True) or request.form or {}
    ok, status_code, _msg, payload, _target_tid = _save_or_update_teacher_availability(user, data)
    return jsonify(payload), status_code


@app.route("/teacher/availability/delete/<int:avail_id>", methods=["POST"])
@role_required("teacher", "admin")
def delete_teacher_availability(avail_id):
    user = db.session.get(User, session["user_id"])
    if user.role != "admin" and is_availability_deadline_expired():
        err_msg = (
            f"The teacher availability submission deadline ({format_deadline_display()}) has passed. "
            "Deleting availability is locked."
        )
        flash(err_msg, "error")
        return render_template("teacher_availability.html", **build_teacher_availability_context(user)), 403

    row = db.session.get(TeacherAvailability, avail_id)
    if not row or (user.role != "admin" and row.teacher_id != user.id):
        flash("Availability entry not found.", "error")
        return redirect(url_for("teacher_availability"))

    target_tid = row.teacher_id
    db.session.delete(row)
    db.session.commit()
    flash("Availability entry deleted.", "success")
    if user.role == "admin":
        return redirect(url_for("teacher_availability", teacher_id=target_tid))
    return redirect(get_form_redirect_target("teacher_availability"))


@app.route("/api/teacher/availability/<int:avail_id>", methods=["DELETE", "POST"])
@role_required("teacher", "admin")
def api_delete_teacher_availability(avail_id):
    user = db.session.get(User, session["user_id"])
    if user.role != "admin" and is_availability_deadline_expired():
        err_msg = (
            f"The teacher availability submission deadline ({format_deadline_display()}) has passed. "
            "Deleting availability is locked."
        )
        return jsonify({"success": False, "error": err_msg, "deadline_expired": True}), 403

    row = db.session.get(TeacherAvailability, avail_id)
    if not row or (user.role != "admin" and row.teacher_id != user.id):
        return jsonify({"success": False, "error": "Availability entry not found."}), 404

    db.session.delete(row)
    db.session.commit()
    return jsonify({"success": True, "message": "Availability entry deleted."})

@app.route("/teacher/extra-lesson", methods=["POST"])
@role_required("teacher")
def teacher_extra_lesson():
    user = db.session.get(User, session["user_id"])
    action = request.form.get("action", "check")
    require_room = action == "request"
    form_data, errors = parse_extra_lesson_form(user, require_room=require_room)

    if errors:
        for error in errors:
            flash(error, "error")
        return render_template("teacher_timetable.html", **build_teacher_timetable_context(user, extra_lesson_form=form_data))

    if teacher_has_slot_conflict(user, form_data["day"], form_data["lesson_date"], form_data["start_min"], form_data["end_min"]):
        flash("You already have a teaching session during that time.", "error")
        return render_template("teacher_timetable.html", **build_teacher_timetable_context(user, extra_lesson_form=form_data))

    available_rooms = find_available_extra_lesson_rooms(
        form_data["course"],
        form_data["day"],
        form_data["lesson_date"],
        form_data["start_min"],
        form_data["end_min"],
    )

    if action == "check":
        if not available_rooms:
            flash("No rooms are available for that date and time.", "error")
        return render_template("teacher_timetable.html", **build_teacher_timetable_context(
            user,
            extra_lesson_form=form_data,
            available_rooms=available_rooms,
        ))

    selected_room = db.session.get(Room, form_data["room_id"])
    if not selected_room or selected_room.id not in {room["id"] for room in available_rooms}:
        flash("That room is no longer available for the selected time.", "error")
        return render_template("teacher_timetable.html", **build_teacher_timetable_context(
            user,
            extra_lesson_form=form_data,
            available_rooms=available_rooms,
        ))

    request_row = ExtraLessonRequest(
        teacher_id=user.id,
        course_id=form_data["course"].id,
        room_id=selected_room.id,
        lesson_date=form_data["lesson_date"],
        day=form_data["day"],
        start_time=form_data["start_time"],
        end_time=form_data["end_time"],
        message=form_data["message"],
        status="notified",
    )
    db.session.add(request_row)
    db.session.flush()
    db.session.add(build_extra_lesson_announcement(request_row))
    db.session.commit()
    flash(f"Admin has been notified that you will teach in room {selected_room.name}.", "success")
    return redirect(url_for("teacher_timetable"))


# ─────────────── ADMIN DASHBOARD & DB TIMETABLE GENERATOR ───────────────
def build_course_limit_rule_rows():
    """Ordered rule rows (one per academic title) for admin display."""
    seed_course_limit_rules()
    existing = {r.academic_title: r for r in CourseLimitRule.query.all()}
    return [existing[t] for t in ACADEMIC_TITLES if t in existing]


def _update_course_limit_rules(data):
    """Applies rule_<id>_base / rule_<id>_extra fields. Blank = NULL (unconfigured). Returns (ok, msg)."""
    updates = []
    for rule in CourseLimitRule.query.all():
        if f"rule_{rule.id}_base" not in data and f"rule_{rule.id}_extra" not in data:
            continue
        vals = []
        for suffix in ("base", "extra"):
            raw = str(data.get(f"rule_{rule.id}_{suffix}") if data.get(f"rule_{rule.id}_{suffix}") is not None else "").strip()
            if raw == "":
                vals.append(None)
            elif raw.isdigit() and int(raw) <= 999:
                vals.append(int(raw))
            else:
                return False, "Limit values must be whole numbers (0-999) or empty."
        base, extra = vals
        if base is None:
            extra = None
        updates.append((rule, base, extra))
    for rule, base, extra in updates:
        rule.base_limit = base
        rule.max_extra_limit = extra
    db.session.commit()
    return True, "Course limits updated."


@app.route("/admin/announcements/auto-assign", methods=["POST"])
@role_required("admin")
def admin_auto_assign_announcements():
    generate_cross_faculty_announcements()
    res = auto_assign_open_announcements(force=True)
    flash(f"Avtomatik təyin edildi: {res['assigned']}, limit dolu: {res['overflow']}",
          "success" if not res["overflow"] else "error")
    return redirect(get_form_redirect_target("admin_dashboard"))


@app.route("/admin/db-status")
@role_required("admin")
def admin_db_status():
    """Admin-only diagnostic: which database the live site actually writes to (no URL/credentials exposed)."""
    return jsonify({"dialect": db.engine.dialect.name, "env_var_used": DB_ENV_VAR_USED})

@app.route("/admin/course-limits", methods=["POST"])
@role_required("admin")
def admin_course_limits():
    data = request.form if request.form else (request.get_json(silent=True) or {})
    ok, msg = _update_course_limit_rules(data)
    flash(msg, "success" if ok else "error")
    return redirect(get_form_redirect_target("admin_dashboard"))


@app.route("/api/admin/course-limits", methods=["GET", "POST", "PUT"])
@role_required("admin")
def api_admin_course_limits():
    if request.method == "GET":
        return jsonify({"success": True, "rules": [
            {"id": r.id, "academic_title": r.academic_title,
             "base_limit": r.base_limit, "max_extra_limit": r.max_extra_limit}
            for r in build_course_limit_rule_rows()]})
    ok, msg = _update_course_limit_rules(request.get_json(silent=True) or request.form or {})
    return jsonify({"success": ok, "message": msg}), (200 if ok else 400)


@app.route("/admin/dashboard")
@role_required("admin")
def admin_dashboard():
    user = db.session.get(User, session["user_id"])
    course_limit_rules = build_course_limit_rule_rows()
    process_announcement_lifecycle()
    cf_rows = (CrossFacultyAnnouncement.query
               .order_by(CrossFacultyAnnouncement.created_at.desc()).limit(15).all())
    cf_overflow = [a for a in cf_rows if a.status == "unassigned_overflow"]
    stats = {
        "students": User.query.filter_by(role="student").count(),
        "teachers": User.query.filter_by(role="teacher").count(),
        "courses": Course.query.count(),
        "rooms": Room.query.count(),
        "groups": Group.query.count(),
        "faculties": Faculty.query.count(),
        "schedule_entries": ScheduleEntry.query.count(),
        "exams": ExamSchedule.query.count(),
    }
    all_students = User.query.filter_by(role="student").all()
    all_teachers = User.query.filter_by(role="teacher").all()
    all_courses = Course.query.all()
    announcements = build_recent_announcements("admin")
    extra_lesson_rows = build_extra_lesson_request_rows(
        ExtraLessonRequest.query.order_by(ExtraLessonRequest.created_at.desc()).limit(10).all()
    )
    return render_template("admin_dashboard.html", user=user, stats=stats,
                           all_students=all_students, all_teachers=all_teachers,
                           all_courses=all_courses,
                           course_limit_rules=course_limit_rules,
                           cf_rows=cf_rows, cf_overflow=cf_overflow,
                           announcements=announcements,
                           extra_lesson_rows=extra_lesson_rows)

@app.route("/timetable")
@app.route("/admin/builder")
@app.route("/admin/timetable")
@app.route("/admin/timetable-builder")
@login_required
def timetable_builder():
    if session.get("role") == "student":
        return redirect(url_for("student_timetable"))
    if session.get("role") == "teacher":
        return redirect(url_for("teacher_timetable"))

    user = db.session.get(User, session["user_id"])
    last_upload = UploadedTimetableFile.query.filter_by(uploaded_by=user.id).order_by(UploadedTimetableFile.uploaded_at.desc()).first()
    if not last_upload:
        last_upload = UploadedTimetableFile.query.order_by(UploadedTimetableFile.uploaded_at.desc()).first()

    latest_generated_message = None
    last_results = []
    if last_upload:
        if last_upload.analysis_status == "generated":
            last_results = GeneratedTimetable.query.order_by(GeneratedTimetable.created_at.desc()).limit(200).all()
        elif last_upload.analysis_status in ["uploaded", "analyzed", "issues"]:
            latest_generated_message = "No timetable has been generated for the latest uploaded file yet."
    else:
        last_results = GeneratedTimetable.query.order_by(GeneratedTimetable.created_at.desc()).limit(200).all()

    return render_template("timetable_builder.html", user=user,
                           last_upload=last_upload, last_results=last_results,
                           latest_generated_message=latest_generated_message,
                           excel_available=EXCEL_AVAILABLE)

def build_db_teacher_availability_map():
    """Builds a teacher_id -> {day: [(start_min, end_min)]} availability dictionary from TeacherAvailability table."""
    avail_map = {}
    unavail_map = {}
    for row in TeacherAvailability.query.all():
        st_min = parse_time_value(row.start_time)
        et_min = parse_time_value(row.end_time)
        day_norm = normalize_day(row.day)
        if st_min is None or et_min is None or st_min >= et_min:
            continue
        status = (row.availability_status or "available").strip().lower()
        if status == "unavailable":
            unavail_map.setdefault(row.teacher_id, {}).setdefault(day_norm, []).append((st_min, et_min))
        else:
            avail_map.setdefault(row.teacher_id, {}).setdefault(day_norm, []).append((st_min, et_min))
    return avail_map, unavail_map

def db_teacher_slot_allowed(tid, day, slot_start_str, slot_end_str, avail_map, unavail_map):
    if not tid:
        return True
    s_min = parse_time_value(slot_start_str)
    e_min = parse_time_value(slot_end_str)
    if s_min is None or e_min is None:
        return True
    # Check explicit unavailable blocks
    for u_s, u_e in unavail_map.get(tid, {}).get(day, []):
        if intervals_overlap(s_min, e_min, u_s, u_e):
            return False
    # If teacher has explicit available windows defined, slot must fit inside at least one window
    if tid in avail_map:
        day_windows = avail_map[tid].get(day, [])
        if not day_windows:
            return False
        return any(w_s <= s_min and e_min <= w_e for w_s, w_e in day_windows)
    return True

@app.route("/admin/generate-timetable", methods=["POST"])
@role_required("admin")
def generate_timetable():
    """
    Optimized DB-backed class schedule generator with:
    - Automatic 2-Subgroup splitting (Subgroup 1 = ceil(N/2), Subgroup 2 = floor(N/2)) for all lab sessions
    - Strict Hard Constraint on Lab Room Capacity (room.is_lab and room.capacity >= subgroup_size; NO undersized fallback)
    - Parallel subgroup placement when separate instructors are assigned, or different time slots when same instructor
    - TeacherAvailability enforcement
    """
    data = request.get_json(silent=True) or request.form or {}
    semester = data.get("semester", "Spring 2026")
    max_per_day = max(1, int(data.get("max_per_day", 4) or 4))
    start_h = int(data.get("start_hour", 8) or 8)
    end_h = int(data.get("end_hour", 18) or 18)

    GeneratedTimetable.query.delete()
    db.session.commit()

    try:  # open cross-faculty course announcements must be resolved before scheduling
        generate_cross_faculty_announcements()
        auto_assign_open_announcements(force=True)
    except Exception:
        db.session.rollback()

    courses = Course.query.all()
    teachers_map = {t.id: t for t in User.query.filter_by(role="teacher").all()}
    rooms = Room.query.order_by(Room.capacity.asc(), Room.id.asc()).all()
    lab_rooms = [r for r in rooms if is_laboratory_room(r)]
    normal_rooms = [r for r in rooms if not is_laboratory_room(r)]
    groups = Group.query.all()
    days = list(WEEKDAYS)
    avail_map, unavail_map = build_db_teacher_availability_map()

    ensure_default_timeslots()
    db_timeslots = Timeslot.query.order_by(Timeslot.start_time.asc(), Timeslot.end_time.asc()).all()
    slots = [
        (ts.start_time, ts.end_time)
        for ts in db_timeslots
        if (parse_time_value(ts.end_time) or 0) - (parse_time_value(ts.start_time) or 0) <= 180
    ]
    if not slots:
        slots = [(st, et) for st, et, _ in DEFAULT_TIMESLOTS]

    # Determine valid course-group pairs from ScheduleEntry & Enrollment
    student_group_map = {s.id: s.group_id for s in User.query.filter_by(role="student").all() if s.group_id}
    group_by_id = {g.id: g for g in groups}
    course_groups = {c.id: set() for c in courses}
    for se in ScheduleEntry.query.all():
        if se.course_id in course_groups and se.group_id in group_by_id:
            course_groups[se.course_id].add(se.group_id)
    for enr in Enrollment.query.all():
        gid = student_group_map.get(enr.student_id)
        if gid and enr.course_id in course_groups and gid in group_by_id:
            course_groups[enr.course_id].add(gid)

    session_requests = []
    for idx, c in enumerate(courses):
        gids = sorted(course_groups.get(c.id) or [])
        if not gids and groups:
            if len(courses) <= 10:
                gids = [g.id for g in groups[:2]]
            else:
                gids = [groups[idx % len(groups)].id]
        for gid in gids:
            grp = group_by_id.get(gid)
            if not grp:
                continue
            if c.is_lab:
                # 2-Subgroup Splitting for laboratory sessions: Subgroup 1 = ceil(N/2), Subgroup 2 = floor(N/2)
                subgroups = calculate_lab_subgroups(grp.size or 0)
                for sg in subgroups:
                    sg_size = sg["size"]
                    sg_label = sg["label"]
                    sg_tid = (c.lab_teacher_id or c.teacher_id) if sg["index"] == 2 else c.teacher_id
                    # STRICT HARD CONSTRAINT: Lab subgroup ONLY assigned to lab room with capacity >= subgroup_size
                    strict_lab_rooms = [r for r in lab_rooms if (r.capacity or 0) >= sg_size]
                    session_requests.append({
                        "course": c,
                        "group": grp,
                        "is_lab": True,
                        "subgroup": sg_label,
                        "subgroup_index": sg["index"],
                        "required_size": sg_size,
                        "teacher_id": sg_tid,
                        "valid_rooms": strict_lab_rooms,
                    })
            else:
                req_size = grp.size or 0
                pool = normal_rooms or rooms
                # Strict BR7 room capacity constraint: room.capacity >= effective_student_count
                fitting = [r for r in pool if (r.capacity or 0) >= req_size]
                session_requests.append({
                    "course": c,
                    "group": grp,
                    "is_lab": False,
                    "subgroup": None,
                    "subgroup_index": None,
                    "required_size": req_size,
                    "teacher_id": c.teacher_id,
                    "valid_rooms": fitting,
                })

    grp_totals = {}
    tchr_totals = {}
    for sr in session_requests:
        grp_totals[sr["group"].id] = grp_totals.get(sr["group"].id, 0) + 1
        if sr["teacher_id"]:
            tchr_totals[sr["teacher_id"]] = tchr_totals.get(sr["teacher_id"], 0) + 1
    max_grp_load = max(grp_totals.values(), default=0)
    max_tchr_load = max(tchr_totals.values(), default=0)

    if len(session_requests) > 25 or max_grp_load > len(slots) * len(days) or max_tchr_load > len(slots) * len(days):
        slots = [
            ("08:30", "09:50"), ("10:00", "11:20"), ("11:30", "12:50"),
            ("13:30", "14:50"), ("15:00", "16:20"), ("16:30", "17:50"), ("18:00", "19:20")
        ]
    needed_per_day = math.ceil(max_grp_load / max(1, len(days)))
    if needed_per_day > max_per_day:
        max_per_day = needed_per_day

    # MRV + Degree sort: most constrained (lab, fewest valid rooms, busiest teacher/group) first
    session_requests.sort(key=lambda item: (
        0 if item["is_lab"] else 1,
        len(item["valid_rooms"]),
        -tchr_totals.get(item["teacher_id"], 0),
        -grp_totals.get(item["group"].id, 0),
        -item["required_size"],
        item["course"].code,
        item["subgroup_index"] or 0,
    ))

    slot_used = {
        (d, si): {"teachers": set(), "rooms": set(), "group_tokens": set()}
        for d in days for si in range(len(slots))
    }
    group_day_counts = {}
    teacher_day_counts = {}
    sibling_lab_slot = {}
    entries_created = []
    conflicts = []
    conflict_details = []

    def group_slot_is_free(used_tokens, gid, subgroup_label):
        if not subgroup_label:
            return (gid, "ALL") not in used_tokens and (gid, "Subgroup 1") not in used_tokens and (gid, "Subgroup 2") not in used_tokens
        return (gid, "ALL") not in used_tokens and (gid, subgroup_label) not in used_tokens

    def mark_group_slot_used(used_tokens, gid, subgroup_label):
        if not subgroup_label:
            used_tokens.add((gid, "ALL"))
            used_tokens.add((gid, "Subgroup 1"))
            used_tokens.add((gid, "Subgroup 2"))
        else:
            used_tokens.add((gid, subgroup_label))

    max_lab_cap = max((r.capacity or 0 for r in lab_rooms), default=0)
    max_norm_cap = max((r.capacity or 0 for r in (normal_rooms or rooms)), default=0)
    competent_pairs = {(tc.teacher_id, tc.course_id) for tc in TeacherCompetency.query.all()}

    for req in session_requests:
        c = req["course"]
        g = req["group"]
        tid = req["teacher_id"]
        is_lab = req["is_lab"]
        sg_label = req["subgroup"]
        req_size = req["required_size"]

        # Hard check 1 (BR3): Teacher must be qualified for the course in TEACHER_COMPETENCY
        if not tid or (tid, c.id) not in competent_pairs:
            t_obj = teachers_map.get(tid)
            t_label = t_obj.full_name if t_obj else "Unassigned Teacher"
            label_str = f"{c.code} ({g.name}{(' - ' + sg_label) if sg_label else ''})"
            reason_str = (
                f"Teacher Competency Violation (BR3): '{t_label}' is not listed in TEACHER_COMPETENCY for course {c.code} ({c.name})."
            )
            conflicts.append(label_str)
            conflict_details.append({
                "course_id": c.code,
                "course_name": c.name,
                "group_name": g.name,
                "subgroup": sg_label,
                "subgroup_size": req_size,
                "reason": reason_str,
            })
            continue

        # Hard check 2 (BR7): Room capacity >= effective_student_count
        if not req["valid_rooms"]:
            label_str = f"{c.code} ({g.name}{(' - ' + sg_label) if sg_label else ''})"
            if is_lab:
                reason_str = (
                    f"Insufficient laboratory room capacity for {c.code} ({g.name} - {sg_label}, {req_size} students): "
                    f"requires lab room capacity >= {req_size}, max available lab capacity is {max_lab_cap}."
                )
            else:
                reason_str = (
                    f"Insufficient room capacity (BR7) for {c.code} ({g.name}, {req_size} students): "
                    f"requires room capacity >= {req_size}, max available room capacity is {max_norm_cap}."
                )
            conflicts.append(label_str)
            conflict_details.append({
                "course_id": c.code,
                "course_name": c.name,
                "group_name": g.name,
                "subgroup": sg_label,
                "subgroup_size": req_size,
                "reason": reason_str,
            })
            continue

        best_candidate = None
        best_score = -1e9
        sib_slot = sibling_lab_slot.get((c.id, g.id))

        for day in days:
            if group_day_counts.get((g.id, day), 0) >= max_per_day:
                continue
            for si, (ts, te) in enumerate(slots):
                if not db_teacher_slot_allowed(tid, day, ts, te, avail_map, unavail_map):
                    continue
                used = slot_used[(day, si)]
                if tid and tid in used["teachers"]:
                    continue
                if not group_slot_is_free(used["group_tokens"], g.id, sg_label):
                    continue
                avail_rooms = [r for r in req["valid_rooms"] if r.id not in used["rooms"]]
                if not avail_rooms:
                    continue
                chosen_room = avail_rooms[0]
                score = 100.0
                score -= group_day_counts.get((g.id, day), 0) * 15.0
                score -= teacher_day_counts.get((tid, day), 0) * 8.0
                score -= si * 3.0
                score -= max(0, (chosen_room.capacity or 0) - req_size) * 0.15
                if is_lab and sib_slot == (day, si):
                    score += 25.0
                if score > best_score:
                    best_score = score
                    best_candidate = (day, si, ts, te, chosen_room)

        if not best_candidate:
            for day in days:
                for si, (ts, te) in enumerate(slots):
                    if not db_teacher_slot_allowed(tid, day, ts, te, avail_map, unavail_map):
                        continue
                    used = slot_used[(day, si)]
                    if tid and tid in used["teachers"]:
                        continue
                    if not group_slot_is_free(used["group_tokens"], g.id, sg_label):
                        continue
                    avail_rooms = [r for r in req["valid_rooms"] if r.id not in used["rooms"]]
                    if avail_rooms:
                        best_candidate = (day, si, ts, te, avail_rooms[0])
                        break
                if best_candidate:
                    break

        if best_candidate:
            day, si, ts, te, chosen_room = best_candidate
            t_obj = teachers_map.get(tid)
            entry = GeneratedTimetable(
                course_id=c.code,
                course_name=c.name,
                credits=c.credits,
                faculty_id=c.faculty_id,
                teacher_name=t_obj.full_name if t_obj else "Unassigned Teacher",
                room_name=chosen_room.name,
                group_name=g.name,
                subgroup=sg_label,
                subgroup_size=req_size if is_lab else None,
                day=day,
                start_time=ts,
                end_time=te,
                course_type="lab" if is_lab else "lecture",
                status="scheduled",
            )
            db.session.add(entry)
            if tid:
                slot_used[(day, si)]["teachers"].add(tid)
            slot_used[(day, si)]["rooms"].add(chosen_room.id)
            mark_group_slot_used(slot_used[(day, si)]["group_tokens"], g.id, sg_label)
            group_day_counts[(g.id, day)] = group_day_counts.get((g.id, day), 0) + 1
            if tid:
                teacher_day_counts[(tid, day)] = teacher_day_counts.get((tid, day), 0) + 1
            if is_lab and (c.id, g.id) not in sibling_lab_slot:
                sibling_lab_slot[(c.id, g.id)] = (day, si)
            entries_created.append(entry)
        else:
            label_str = f"{c.code} ({g.name}{(' - ' + sg_label) if sg_label else ''})"
            conflicts.append(label_str)
            conflict_details.append({
                "course_id": c.code,
                "course_name": c.name,
                "group_name": g.name,
                "subgroup": sg_label,
                "subgroup_size": req_size if is_lab else g.size,
                "reason": "No conflict-free time slot and qualifying room combination available.",
            })

    settings = get_or_create_settings()
    settings.is_timetable_published = False
    db.session.commit()

    generated = GeneratedTimetable.query.all()
    result = []
    for e in generated:
        result.append({
            "id": e.id,
            "course": e.course_name,
            "code": e.course_id,
            "credits": e.credits,
            "faculty_id": e.faculty_id,
            "teacher": e.teacher_name,
            "room": e.room_name,
            "group": e.group_name,
            "subgroup": e.subgroup,
            "subgroup_size": e.subgroup_size,
            "day": e.day,
            "time_start": e.start_time,
            "time_end": e.end_time,
            "is_lab": e.course_type == "lab",
            "color": "#7c3aed" if e.course_type == "lab" else "#0f8f5f",
        })
    return jsonify({
        "success": True,
        "entries": result,
        "generated": len(result),
        "count": len(result),
        "conflicts": len(conflicts),
        "conflict_list": conflicts,
        "conflict_details": conflict_details,
        "semester": semester,
    })


def _process_manual_schedule(data):
    """
    Core validation and persistence for manual class schedule creation / editing.
    Strictly enforces:
    - BR3: Teacher must be qualified for the course in TEACHER_COMPETENCY.
    - BR5, BR6, BR8: No teacher, room, or student group/subgroup overlap on the same day & timeslot.
    - BR7: Room capacity >= effective_student_count (and laboratory room required for lab subgroups).
    - BR10: Automatic AUDIT_LOG entry on every CREATE or UPDATE.
    Returns: (ok: bool, status_code: int, message: str, payload: dict)
    """
    def fail_res(msg, code=400):
        return False, code, msg, {"success": False, "error": msg}

    entry_id = data.get("entry_id") or data.get("schedule_id") or data.get("id")
    course_id = data.get("course_id")
    group_id = data.get("group_id")
    room_id = data.get("room_id")
    teacher_id = data.get("teacher_id")
    day = normalize_day(data.get("day") or data.get("day_of_week"))
    timeslot_id_raw = data.get("timeslot_id")
    start_time_raw = safe_text(data.get("start_time") or data.get("time_start"))
    end_time_raw = safe_text(data.get("end_time") or data.get("time_end"))
    class_type_raw = safe_text(data.get("class_type") or data.get("course_type") or "")
    subgroup_raw = safe_text(data.get("subgroup") or "")
    status_raw = safe_text(data.get("status") or "confirmed").lower()
    if status_raw not in ("draft", "confirmed"):
        status_raw = "confirmed"

    course = db.session.get(Course, int(course_id)) if str(course_id or "").isdigit() else Course.query.filter_by(code=safe_text(course_id).upper()).first()
    group = db.session.get(Group, int(group_id)) if str(group_id or "").isdigit() else Group.query.filter_by(name=safe_text(group_id)).first()
    room = db.session.get(Room, int(room_id)) if str(room_id or "").isdigit() else Room.query.filter_by(name=safe_text(room_id)).first()
    teacher = db.session.get(User, int(teacher_id)) if str(teacher_id or "").isdigit() else (db.session.get(User, course.teacher_id) if course and course.teacher_id else None)

    if not course:
        return fail_res("Please select a valid course.")
    if not group:
        return fail_res("Please select a valid student group.")
    if not room:
        return fail_res("Please select a valid room.")
    if not day or day not in (WEEKDAYS + ["Saturday", "Sunday"]):
        return fail_res("Please select a valid day.")
    if not teacher:
        return fail_res("Please select a valid teacher.")

    # Resolve timeslot_id or start_time / end_time
    ts_obj = db.session.get(Timeslot, int(timeslot_id_raw)) if str(timeslot_id_raw or "").isdigit() else None
    if ts_obj and (not start_time_raw or not end_time_raw):
        st_str, et_str = ts_obj.start_time, ts_obj.end_time
        s_min, e_min = parse_time_value(st_str), parse_time_value(et_str)
    else:
        s_min = parse_time_value(start_time_raw)
        e_min = parse_time_value(end_time_raw)
        if s_min is None or e_min is None or s_min >= e_min:
            return fail_res("End time must be after start time.")
        st_str = format_time_minutes(s_min)
        et_str = format_time_minutes(e_min)
        ts_obj = get_or_create_timeslot(st_str, et_str)

    # BR3: Enforce Teacher Competency
    if not is_teacher_competent(teacher.id, course.id):
        return fail_res(
            f"Teacher Competency Violation (BR3): Teacher '{teacher.full_name}' is not qualified in TEACHER_COMPETENCY to teach '{course.code} - {course.name}'.",
            400,
        )

    is_lab = (
        class_type_raw.lower() in ("lab", "laboratory", "laboratoriya")
        or (not class_type_raw and bool(course.is_lab))
    )
    class_type_label = "Laboratoriya" if is_lab else ("Seminar" if "seminar" in class_type_raw.lower() else "Mühazirə")

    subgroups_info = calculate_lab_subgroups(group.size or 0)
    if is_lab:
        sg_norm = subgroup_raw.lower()
        if "2" in sg_norm:
            target_subgroups = [subgroups_info[1]]
        elif "1" in sg_norm:
            target_subgroups = [subgroups_info[0]]
        elif sg_norm in ("both", "auto", "split", ""):
            if data.get("room_2_id") or data.get("start_time_2"):
                target_subgroups = subgroups_info
            else:
                target_subgroups = [subgroups_info[0]]
        else:
            target_subgroups = [subgroups_info[0]]

        ok, cap_err = validate_lab_room_capacity(room, target_subgroups[0]["size"], group.name, target_subgroups[0]["label"])
        if not ok:
            return fail_res(cap_err, 400)
    else:
        if (room.capacity or 0) < (group.size or 0):
            return fail_res(
                f"Insufficient room capacity (BR7): room '{room.name}' has capacity {room.capacity}, "
                f"which is less than group '{group.name}' size ({group.size}).",
                400,
            )
        target_subgroups = [{"index": None, "label": None, "size": None}]

    created_entries = []
    for idx_sg, sg_item in enumerate(target_subgroups):
        cur_room = room
        cur_teacher = teacher
        cur_day = day
        cur_st, cur_et = st_str, et_str
        cur_s_min, cur_e_min = s_min, e_min

        if idx_sg == 1:
            r2_id = data.get("room_2_id")
            if r2_id:
                cur_room = db.session.get(Room, int(r2_id)) if str(r2_id).isdigit() else Room.query.filter_by(name=safe_text(r2_id)).first()
            t2_id = data.get("teacher_2_id") or course.lab_teacher_id
            if t2_id:
                cur_teacher = db.session.get(User, int(t2_id)) if str(t2_id).isdigit() else cur_teacher
            if not cur_teacher or not is_teacher_competent(cur_teacher.id, course.id):
                return fail_res(
                    f"Teacher Competency Violation (BR3): Teacher '{cur_teacher.full_name if cur_teacher else 'Unassigned'}' is not qualified in TEACHER_COMPETENCY to teach '{course.code} - {course.name}'.",
                    400,
                )
            d2 = normalize_day(data.get("day_2")) if data.get("day_2") else cur_day
            st2_min = parse_time_value(data.get("start_time_2")) if data.get("start_time_2") else None
            et2_min = parse_time_value(data.get("end_time_2")) if data.get("end_time_2") else None
            if st2_min is not None and et2_min is not None and st2_min < et2_min:
                cur_day = d2
                cur_s_min, cur_e_min = st2_min, et2_min
                cur_st, cur_et = format_time_minutes(st2_min), format_time_minutes(et2_min)
            elif cur_teacher and teacher and cur_teacher.id == teacher.id:
                dur = cur_e_min - cur_s_min
                cur_s_min = cur_e_min + 15
                cur_e_min = cur_s_min + dur
                cur_st, cur_et = format_time_minutes(cur_s_min), format_time_minutes(cur_e_min)

            ok2, cap_err2 = validate_lab_room_capacity(cur_room, sg_item["size"], group.name, sg_item["label"])
            if not ok2:
                return fail_res(cap_err2, 400)

        cur_ts_obj = get_or_create_timeslot(cur_st, cur_et)
        sg_no, sg_lbl = normalize_subgroup_pair(sg_item["label"])

        # Check BR5 (teacher), BR6 (room), and BR8 (group/subgroup) overlaps in ScheduleEntry
        for existing in ScheduleEntry.query.filter_by(day=cur_day).all():
            if entry_id and str(existing.id) == str(entry_id):
                continue
            ex_s = parse_time_value(existing.time_start)
            ex_e = parse_time_value(existing.time_end)
            same_timeslot = existing.timeslot_id == cur_ts_obj.id or existing.time_start == cur_st
            overlaps_time = (ex_s is not None and ex_e is not None and intervals_overlap(cur_s_min, cur_e_min, ex_s, ex_e))
            if not (same_timeslot or overlaps_time):
                continue
            if existing.room_id == cur_room.id:
                return fail_res(f"Room Conflict (BR6): Room '{cur_room.name}' is already occupied on {cur_day} at {existing.time_start}-{existing.time_end}.", 400)
            if cur_teacher and existing.teacher_id == cur_teacher.id:
                return fail_res(f"Teacher Conflict (BR5): Teacher '{cur_teacher.full_name}' already has a class on {cur_day} at {existing.time_start}-{existing.time_end}.", 400)
            if existing.group_id == group.id:
                ex_sg_no = int(existing.subgroup or 0)
                if sg_no == 0 or ex_sg_no == 0 or ex_sg_no == sg_no:
                    return fail_res(
                        f"Group Conflict (BR8): Group '{group.name}' ({sg_lbl or 'whole group'}) already has a class on {cur_day} at {existing.time_start}-{existing.time_end}.",
                        400,
                    )

        if entry_id and idx_sg == 0:
            se = db.session.get(ScheduleEntry, int(entry_id))
            if not se:
                return fail_res("Schedule entry not found.", 404)
            before_snap = serialize_schedule_entry(se)
            se.course_id = course.id
            se.teacher_id = cur_teacher.id if cur_teacher else None
            se.room_id = cur_room.id
            se.group_id = group.id
            se.day = cur_day
            se.timeslot_id = cur_ts_obj.id
            se.time_start = cur_st
            se.time_end = cur_et
            se.class_type = class_type_label
            se.subgroup = sg_no
            se.subgroup_size = sg_item["size"]
            se.status = status_raw
            db.session.flush()
            after_snap = serialize_schedule_entry(se)
            record_schedule_audit_log(
                "UPDATE",
                schedule_id=se.id,
                before_dict=before_snap,
                after_dict=after_snap,
                summary=f"Updated schedule #{se.id}: {course.code} for {group.name} on {cur_day} ({cur_st}-{cur_et}) in room {cur_room.name}",
            )
        else:
            se = ScheduleEntry(
                course_id=course.id,
                teacher_id=cur_teacher.id if cur_teacher else None,
                room_id=cur_room.id,
                group_id=group.id,
                day=cur_day,
                timeslot_id=cur_ts_obj.id,
                time_start=cur_st,
                time_end=cur_et,
                class_type=class_type_label,
                subgroup=sg_no,
                subgroup_size=sg_item["size"],
                status=status_raw,
                semester="Fall 2026",
            )
            db.session.add(se)
            db.session.flush()
            after_snap = serialize_schedule_entry(se)
            record_schedule_audit_log(
                "CREATE",
                schedule_id=se.id,
                before_dict=None,
                after_dict=after_snap,
                summary=f"Created schedule #{se.id}: {course.code} for {group.name} on {cur_day} ({cur_st}-{cur_et}) in room {cur_room.name}",
            )

        db.session.add(GeneratedTimetable(
            day=cur_day,
            start_time=cur_st,
            end_time=cur_et,
            course_id=course.code,
            course_name=course.name,
            credits=course.credits,
            faculty_id=course.faculty_id,
            teacher_name=cur_teacher.full_name if cur_teacher else "Unassigned Teacher",
            room_name=cur_room.name,
            group_name=group.name,
            subgroup=sg_lbl,
            subgroup_size=sg_item["size"],
            course_type="lab" if is_lab else "lecture",
            status="scheduled",
        ))
        created_entries.append(se)

    db.session.commit()
    msg = f"Scheduled {course.code} for {group.name} successfully."
    payload = {
        "success": True,
        "message": "Schedule entry saved successfully.",
        "entries": [
            {
                "id": e.id,
                "schedule_id": e.id,
                "course_id": e.course_id,
                "course_code": course.code,
                "course_name": course.name,
                "group_id": e.group_id,
                "group_name": group.name,
                "room_id": e.room_id,
                "room_name": db.session.get(Room, e.room_id).name if e.room_id else "",
                "teacher_id": e.teacher_id,
                "day": e.day,
                "day_of_week": e.day,
                "timeslot_id": e.timeslot_id,
                "time_start": e.time_start,
                "time_end": e.time_end,
                "class_type": e.class_type,
                "subgroup": int(e.subgroup or 0),
                "subgroup_no": int(e.subgroup or 0),
                "subgroup_label": e.subgroup_label,
                "subgroup_size": e.subgroup_size,
                "status": e.status,
            }
            for e in created_entries
        ],
    }
    payload["entry"] = payload["entries"][0] if payload["entries"] else None
    return True, 200, msg, payload


@app.route("/admin/schedule/manual", methods=["POST"])
@app.route("/admin/timetable/manual", methods=["POST"])
@role_required("admin")
def save_manual_schedule():
    data = request.form if request.form else (request.get_json(silent=True) or {})
    redirect_target = get_form_redirect_target("admin_generated_timetable")
    ok, _code, msg, _payload = _process_manual_schedule(data)
    flash(msg, "success" if ok else "error")
    return redirect(redirect_target)


@app.route("/api/timetable/manual", methods=["POST"])
@role_required("admin")
def api_save_manual_schedule():
    data = request.get_json(silent=True) or request.form or {}
    _ok, code, _msg, payload = _process_manual_schedule(data)
    return jsonify(payload), code


@app.route("/api/schedule/manual", methods=["POST"])
@role_required("admin")
def api_schedule_manual_alias():
    return api_save_manual_schedule()


@app.route("/api/schedule", methods=["GET", "POST", "PUT"])
@role_required("admin")
def api_schedule_collection():
    if request.method == "GET":
        entries = ScheduleEntry.query.order_by(ScheduleEntry.day_of_week, ScheduleEntry.time_start).all()
        return jsonify({
            "success": True,
            "schedules": [serialize_schedule_entry(e) for e in entries],
        })
    data = request.get_json(silent=True) or request.form or {}
    _ok, code, _msg, payload = _process_manual_schedule(data)
    return jsonify(payload), code


def _delete_schedule_entry_with_audit(entry_id):
    se = db.session.get(ScheduleEntry, entry_id)
    if not se:
        return False, 404, "Schedule entry not found."
    before_snap = serialize_schedule_entry(se)
    summary_text = (
        f"Deleted schedule #{se.schedule_id}: {before_snap.get('course_code')} ({before_snap.get('course_name')}) "
        f"for {before_snap.get('group_name')} on {before_snap.get('day_of_week')} "
        f"({before_snap.get('time_start')}-{before_snap.get('time_end')}) in room {before_snap.get('room_number')}"
    )
    record_schedule_audit_log(
        "DELETE",
        schedule_id=None,
        before_dict=before_snap,
        after_dict=None,
        summary=summary_text,
    )
    AuditLog.query.filter_by(schedule_id=se.schedule_id).update({"schedule_id": None})
    db.session.delete(se)
    db.session.commit()
    return True, 200, summary_text


@app.route("/admin/timetable/delete/<int:entry_id>", methods=["POST"])
@role_required("admin")
def delete_schedule_entry(entry_id):
    ok, _code, msg = _delete_schedule_entry_with_audit(entry_id)
    flash(msg, "success" if ok else "error")
    return redirect(get_form_redirect_target("admin_generated_timetable"))


@app.route("/api/schedule/<int:entry_id>", methods=["GET", "PUT", "POST", "DELETE"])
@role_required("admin")
def api_schedule_entry_detail(entry_id):
    se = db.session.get(ScheduleEntry, entry_id)
    if not se:
        return jsonify({"success": False, "error": "Schedule entry not found."}), 404
    if request.method == "GET":
        return jsonify({"success": True, "schedule": serialize_schedule_entry(se)})
    data = dict(request.get_json(silent=True) or request.form or {})
    if request.method == "DELETE" or str(data.get("action") or "").lower() == "delete":
        ok, code, msg = _delete_schedule_entry_with_audit(entry_id)
        return jsonify({"success": ok, "message": msg}), code
    data["entry_id"] = entry_id
    _ok, code, _msg, payload = _process_manual_schedule(data)
    return jsonify(payload), code


def _confirm_schedules_with_audit(entry_id=None):
    if entry_id and str(entry_id).isdigit():
        se = db.session.get(ScheduleEntry, int(entry_id))
        if not se:
            return False, 404, "Schedule entry not found.", 0
        before_snap = serialize_schedule_entry(se)
        se.status = "confirmed"
        db.session.flush()
        after_snap = serialize_schedule_entry(se)
        record_schedule_audit_log(
            "CONFIRM",
            schedule_id=se.schedule_id,
            before_dict=before_snap,
            after_dict=after_snap,
            summary=f"Confirmed schedule #{se.schedule_id}: {after_snap.get('course_code')} for {after_snap.get('group_name')}",
        )
        db.session.commit()
        return True, 200, f"Schedule #{se.schedule_id} marked as confirmed.", 1

    if GeneratedTimetable.query.filter_by(status="scheduled").count() > 0 and ScheduleEntry.query.count() == 0:
        sync_generated_timetable_to_schedule()

    entries = ScheduleEntry.query.all()
    confirmed_count = 0
    for se in entries:
        if se.status != "confirmed":
            se.status = "confirmed"
        confirmed_count += 1
    settings = get_or_create_settings()
    settings.is_timetable_published = True
    record_schedule_audit_log(
        "CONFIRM",
        schedule_id=entries[0].schedule_id if entries else None,
        before_dict={"status": "draft"},
        after_dict={"status": "confirmed", "confirmed_count": confirmed_count},
        summary=f"Confirmed and published {confirmed_count} schedule entries.",
    )
    db.session.commit()
    return True, 200, f"Confirmed and published {confirmed_count} schedule entries.", confirmed_count


@app.route("/admin/timetable/confirm", methods=["POST"])
@role_required("admin")
def confirm_schedule_entries():
    entry_id = request.form.get("entry_id") or request.form.get("schedule_id")
    ok, _code, msg, _cnt = _confirm_schedules_with_audit(entry_id)
    flash(msg, "success" if ok else "error")
    return redirect(get_form_redirect_target("admin_generated_timetable"))


@app.route("/api/schedule/confirm", methods=["POST", "PUT"])
@role_required("admin")
def api_confirm_schedule_entries():
    data = request.get_json(silent=True) or request.form or {}
    entry_id = data.get("entry_id") or data.get("schedule_id")
    ok, code, msg, cnt = _confirm_schedules_with_audit(entry_id)
    return jsonify({"success": ok, "message": msg, "confirmed_count": cnt}), code


@app.route("/api/timetable")
@login_required
def api_timetable():
    user = db.session.get(User, session["user_id"])
    req_gid = request.args.get("group_id")
    if user and user.role == "student":
        if req_gid is not None and str(req_gid).strip() != "":
            if not str(req_gid).isdigit() or int(req_gid) != (user.group_id or -1):
                return jsonify({
                    "success": False,
                    "error": "Access denied (BR9): Students can only access their own group's timetable.",
                }), 403
        schedule = ScheduleEntry.query.filter_by(group_id=user.group_id).all() if user.group_id else []
    else:
        if req_gid and str(req_gid).isdigit():
            schedule = ScheduleEntry.query.filter_by(group_id=int(req_gid)).all()
        else:
            schedule = ScheduleEntry.query.all()
    result = []
    for e in schedule:
        c = db.session.get(Course, e.course_id)
        t = db.session.get(User, e.teacher_id)
        r = db.session.get(Room, e.room_id)
        g = db.session.get(Group, e.group_id)
        result.append({
            "id": e.id,
            "schedule_id": e.schedule_id,
            "course": c.name if c else "",
            "course_code": c.code if c else "",
            "credits": c.credits if c else None,
            "faculty_id": c.faculty_id if c else None,
            "teacher": t.full_name if t else "",
            "room": r.name if r else "",
            "building": r.building if r else "",
            "group": g.name if g else "",
            "subgroup": e.subgroup,
            "subgroup_no": e.subgroup_no,
            "subgroup_size": e.subgroup_size,
            "class_type": e.class_type,
            "day": e.day,
            "day_of_week": e.day_of_week,
            "timeslot_id": e.timeslot_id,
            "time_start": e.time_start,
            "time_end": e.time_end,
            "status": e.status,
        })
    return jsonify(result)


# ─────────────── COURSES, GRADES & PROFILE ROUTES ───────────────
@app.route("/courses")
@login_required
def courses():
    user = db.session.get(User, session["user_id"])
    faculties = Faculty.query.order_by(Faculty.code.asc()).all()
    if session["role"] == "student":
        enrollments = Enrollment.query.filter_by(student_id=user.id).all()
        is_published = get_publish_status()
        if is_published:
            scheduled_course_ids = set(e.course_id for e in ScheduleEntry.query.all())
        else:
            scheduled_course_ids = set()
        course_list = []
        for e in enrollments:
            c = db.session.get(Course, e.course_id)
            t = db.session.get(User, c.teacher_id) if c else None
            in_schedule = c.id in scheduled_course_ids if c else False
            course_list.append({"course": c, "teacher": t, "enrollment": e, "in_schedule": in_schedule})
        if is_published and any(item["in_schedule"] for item in course_list):
            course_list = [item for item in course_list if item["in_schedule"]]
    elif session["role"] == "teacher":
        my_courses = Course.query.filter_by(teacher_id=user.id).all()
        course_list = []
        for c in my_courses:
            enrolled_count = Enrollment.query.filter_by(course_id=c.id).count()
            course_list.append({"course": c, "teacher": user, "enrollment": None, "enrolled_count": enrolled_count})
    else:
        all_courses = Course.query.all()
        course_list = []
        for c in all_courses:
            t = db.session.get(User, c.teacher_id)
            course_list.append({"course": c, "teacher": t, "enrollment": None, "enrolled_count": Enrollment.query.filter_by(course_id=c.id).count()})
    return render_template("courses.html", user=user, courses=course_list, faculties=faculties)

@app.route("/course/<int:course_id>")
@login_required
def course_detail(course_id):
    user = db.session.get(User, session["user_id"])
    course = Course.query.get_or_404(course_id)
    teacher = db.session.get(User, course.teacher_id) if course.teacher_id else None
    enrollment = None
    my_schedule = []
    if session["role"] == "student":
        enrollment = Enrollment.query.filter_by(student_id=user.id, course_id=course.id).first()
        if user.group_id:
            entries = ScheduleEntry.query.filter_by(course_id=course.id, group_id=user.group_id).order_by(ScheduleEntry.day, ScheduleEntry.time_start).all()
        else:
            entries = ScheduleEntry.query.filter_by(course_id=course.id).order_by(ScheduleEntry.day, ScheduleEntry.time_start).all()
        for e in entries:
            room = db.session.get(Room, e.room_id)
            my_schedule.append({"entry": e, "room": room})
    enrolled_students = []
    schedule_with_details = []
    if session["role"] in ["teacher", "admin"]:
        all_entries = ScheduleEntry.query.filter_by(course_id=course.id).order_by(ScheduleEntry.day, ScheduleEntry.time_start).all()
        for e in all_entries:
            room = db.session.get(Room, e.room_id)
            group = db.session.get(Group, e.group_id)
            schedule_with_details.append({"entry": e, "room": room, "group": group})
        enrollments = Enrollment.query.filter_by(course_id=course.id).all()
        for e in enrollments:
            s = db.session.get(User, e.student_id)
            if s:
                enrolled_students.append({"student": s, "enrollment": e})
    enrolled_count = Enrollment.query.filter_by(course_id=course.id).count()
    materials = CourseMaterial.query.filter_by(course_id=course.id).order_by(CourseMaterial.created_at.desc()).all()
    user_group = db.session.get(Group, user.group_id) if user.group_id else None
    return render_template("course_detail.html", user=user, course=course, teacher=teacher,
                           my_schedule=my_schedule, schedule=schedule_with_details,
                           enrollment=enrollment, enrolled_students=enrolled_students,
                           enrolled_count=enrolled_count, materials=materials,
                           user_group=user_group)

@app.route("/course/<int:course_id>/material", methods=["POST"])
@role_required("teacher", "admin")
def add_course_material(course_id):
    user = db.session.get(User, session["user_id"])
    course = Course.query.get_or_404(course_id)
    if user.role == "teacher" and course.teacher_id != user.id:
        flash("You are not authorized to add materials to this course.", "error")
        return redirect(url_for("course_detail", course_id=course_id))

    title = request.form.get("title")
    description = request.form.get("description")
    file_type = request.form.get("file_type")
    file_url = request.form.get("file_url")

    if title:
        material = CourseMaterial(
            course_id=course.id,
            teacher_id=user.id,
            title=title,
            description=description,
            file_type=file_type,
            file_url=file_url
        )
        db.session.add(material)
        db.session.commit()
        flash("Course material added successfully.", "success")
    return redirect(url_for("course_detail", course_id=course_id))

@app.route("/course/<int:course_id>/grade", methods=["POST"])
@role_required("teacher", "admin")
def grade_student(course_id):
    user = db.session.get(User, session["user_id"])
    course = Course.query.get_or_404(course_id)
    if user.role == "teacher" and course.teacher_id != user.id:
        flash("You are not authorized to grade students in this course.", "error")
        return redirect(url_for("course_detail", course_id=course_id))

    student_id = request.form.get("student_id")
    grade = request.form.get("grade")
    attendance = request.form.get("attendance")

    enrollment = Enrollment.query.filter_by(course_id=course.id, student_id=student_id).first()
    if enrollment:
        if grade:
            enrollment.grade = float(grade)
        if attendance:
            enrollment.attendance = float(attendance)
        db.session.commit()
        flash("Student grades updated successfully.", "success")
    return redirect(url_for("course_detail", course_id=course_id))

@app.route("/grades")
@login_required
def grades():
    user = db.session.get(User, session["user_id"])
    grade_data = []
    if session["role"] == "student":
        enrollments = Enrollment.query.filter_by(student_id=user.id).all()
        for e in enrollments:
            c = db.session.get(Course, e.course_id)
            t = db.session.get(User, c.teacher_id) if c else None
            grade_data.append({"course": c, "teacher": t, "enrollment": e})
    elif session["role"] == "teacher":
        my_courses = Course.query.filter_by(teacher_id=user.id).all()
        for c in my_courses:
            for e in Enrollment.query.filter_by(course_id=c.id).all():
                s = db.session.get(User, e.student_id)
                if s:
                    grade_data.append({"course": c, "teacher": user, "student": s, "enrollment": e})
    return render_template("grades.html", user=user, grade_data=grade_data)

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = db.session.get(User, session["user_id"])
    uni = db.session.get(University, user.university_id) if user.university_id else University.query.first()
    if request.method == "POST":
        user.full_name = request.form.get("full_name", user.full_name).strip() or user.full_name
        user.department = request.form.get("department", user.department).strip() or user.department
        if request.form.get("faculty_id"):
            try:
                user.faculty_id = int(request.form.get("faculty_id"))
            except ValueError:
                pass
        user.avatar_initials = initials_from_name(user.full_name)
        session["full_name"] = user.full_name
        session["avatar"] = user.avatar_initials
        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for("profile"))
    faculties = Faculty.query.order_by(Faculty.code.asc()).all()
    return render_template("profile.html", user=user, university=uni, faculties=faculties, default_password=DEFAULT_PASSWORD)

@app.route("/change-password", methods=["POST"])
@login_required
def change_password():
    user = db.session.get(User, session["user_id"])
    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm_new_password = request.form.get("confirm_new_password") or request.form.get("confirm_password", "")

    if not check_password_hash(user.password_hash, current_password):
        flash("Current password is incorrect.", "error")
        return redirect(url_for("profile"))

    if new_password != confirm_new_password:
        flash("New passwords do not match.", "error")
        return redirect(url_for("profile"))

    ok, policy_err = validate_password_policy(new_password, user=user, disallow_current=True)
    if not ok:
        flash(policy_err, "error")
        return redirect(url_for("profile"))

    user.password_hash = generate_password_hash(new_password)
    user.must_change_password = False
    db.session.commit()
    flash("Password changed successfully.", "success")
    return redirect(url_for("profile"))

@app.route("/reset-my-password-default", methods=["POST"])
@login_required
def reset_my_password_default():
    """Resets the current logged-in user's password to DEFAULT_PASSWORD (123456789)."""
    user = db.session.get(User, session["user_id"])
    user.password_hash = generate_password_hash(DEFAULT_PASSWORD)
    user.must_change_password = True
    db.session.commit()
    flash(f"Your password has been reset to the default password ({DEFAULT_PASSWORD}).", "success")
    return redirect(get_form_redirect_target("profile"))


# ─────────────── ADMIN SECTIONS, CRUD APIs & PASSWORD RESET MANAGEMENT ───────────────
def parse_faculty_id(raw_value):
    if raw_value in (None, "", "none", "null"):
        return None
    try:
        fid = int(raw_value)
        return fid if db.session.get(Faculty, fid) else None
    except (TypeError, ValueError):
        fac = Faculty.query.filter(
            db.or_(
                db.func.upper(Faculty.code) == str(raw_value).strip().upper(),
                db.func.lower(Faculty.name) == str(raw_value).strip().lower(),
            )
        ).first()
        return fac.id if fac else None

def _save_or_update_faculty(data):
    """
    Validates and persists a Faculty (create or update by faculty_id or code).
    Returns: (fac, err_msg, is_update)
    """
    fac_id = data.get("faculty_id") or data.get("id")
    code = safe_text(data.get("code")).upper()
    name = safe_text(data.get("name"))
    if not code or not name:
        return None, "Faculty code and name are required.", False

    target_fac = db.session.get(Faculty, int(fac_id)) if str(fac_id or "").isdigit() else None
    code_conflict = Faculty.query.filter(db.func.upper(Faculty.code) == code).first()

    if target_fac:
        if code_conflict and code_conflict.id != target_fac.id:
            return None, f"Faculty code '{code}' is already in use.", False
        target_fac.code = code
        target_fac.name = name
        db.session.commit()
        return target_fac, None, True

    if code_conflict:
        code_conflict.name = name
        db.session.commit()
        return code_conflict, None, True

    uni = get_default_university()
    fac = Faculty(code=code, name=name, university_id=uni.id)
    db.session.add(fac)
    db.session.commit()
    return fac, None, False


def _delete_faculty_record(faculty_id):
    fac = db.session.get(Faculty, faculty_id)
    if not fac:
        return None, "Faculty not found."
    label = f"{fac.code} - {fac.name}"
    Course.query.filter_by(faculty_id=fac.id).update({"faculty_id": None})
    Group.query.filter_by(faculty_id=fac.id).update({"faculty_id": None})
    Major.query.filter_by(faculty_id=fac.id).update({"faculty_id": None})
    User.query.filter_by(faculty_id=fac.id).update({"faculty_id": None})
    Room.query.filter_by(faculty_id=fac.id).update({"faculty_id": None})
    GeneratedTimetable.query.filter_by(faculty_id=fac.id).update({"faculty_id": None})
    db.session.delete(fac)
    db.session.commit()
    return label, None


@app.route("/admin/faculties", methods=["GET", "POST"])
@role_required("admin")
def admin_faculties():
    if request.method == "GET":
        return admin_settings()

    data = request.form if request.form else (request.get_json(silent=True) or {})
    action = str(data.get("action") or "save").strip().lower()
    if action == "delete":
        fac_id = data.get("faculty_id") or data.get("id")
        label, err_msg = _delete_faculty_record(int(fac_id)) if str(fac_id or "").isdigit() else (None, "Faculty not found.")
        flash(err_msg if err_msg else f"Faculty '{label}' deleted.", "error" if err_msg else "success")
        return redirect(get_form_redirect_target("admin_settings"))

    fac, err_msg, is_update = _save_or_update_faculty(data)
    if err_msg:
        flash(err_msg, "error")
    else:
        word = "updated" if is_update else "added"
        flash(f"Faculty '{fac.code} - {fac.name}' {word}.", "success")
    return redirect(get_form_redirect_target("admin_settings"))


@app.route("/admin/faculties/edit/<int:faculty_id>", methods=["POST"])
@role_required("admin")
def edit_admin_faculty(faculty_id):
    data = dict(request.form if request.form else (request.get_json(silent=True) or {}))
    data["faculty_id"] = faculty_id
    fac, err_msg, _is_update = _save_or_update_faculty(data)
    if err_msg:
        flash(err_msg, "error")
    else:
        flash(f"Faculty '{fac.code} - {fac.name}' updated.", "success")
    return redirect(get_form_redirect_target("admin_settings"))


@app.route("/admin/faculties/delete/<int:faculty_id>", methods=["POST"])
@role_required("admin")
def delete_admin_faculty(faculty_id):
    label, err_msg = _delete_faculty_record(faculty_id)
    if err_msg:
        flash(err_msg, "error")
    else:
        flash(f"Faculty '{label}' deleted.", "success")
    return redirect(get_form_redirect_target("admin_settings"))


@app.route("/api/faculties", methods=["GET", "POST"])
@login_required
def api_faculties():
    if request.method == "GET":
        facs = Faculty.query.order_by(Faculty.code.asc()).all()
        return jsonify({
            "success": True,
            "faculties": [{"id": f.id, "code": f.code, "name": f.name, "university_id": f.university_id} for f in facs],
        })
    if session.get("role") != "admin":
        return jsonify({"success": False, "error": "Unauthorized"}), 403
    data = request.get_json(silent=True) or request.form or {}
    fac, err_msg, is_update = _save_or_update_faculty(data)
    if err_msg:
        return jsonify({"success": False, "error": err_msg}), 400
    return jsonify({"success": True, "faculty": {"id": fac.id, "code": fac.code, "name": fac.name}}), (200 if is_update else 201)


@app.route("/api/faculties/<int:faculty_id>", methods=["GET", "POST", "PUT", "DELETE"])
@role_required("admin")
def api_faculty_detail(faculty_id):
    fac = db.session.get(Faculty, faculty_id)
    if not fac:
        return jsonify({"success": False, "error": "Faculty not found."}), 404
    if request.method == "GET":
        return jsonify({"success": True, "faculty": {"id": fac.id, "code": fac.code, "name": fac.name, "university_id": fac.university_id}})
    data = dict(request.get_json(silent=True) or request.form or {})
    if request.method == "DELETE" or str(data.get("action") or "").lower() == "delete":
        label, err_msg = _delete_faculty_record(faculty_id)
        if err_msg:
            return jsonify({"success": False, "error": err_msg}), 404
        return jsonify({"success": True, "message": f"Faculty '{label}' deleted."})
    data["faculty_id"] = faculty_id
    saved_fac, err_msg, _is_upd = _save_or_update_faculty(data)
    if err_msg:
        return jsonify({"success": False, "error": err_msg}), 400
    return jsonify({"success": True, "faculty": {"id": saved_fac.id, "code": saved_fac.code, "name": saved_fac.name}})


@app.route("/admin/students", methods=["GET", "POST"])
@role_required("admin")
def admin_students():
    user = db.session.get(User, session["user_id"])
    uni = get_default_university()
    if request.method == "POST":
        data = request.form if request.form else (request.get_json(silent=True) or {})
        student_id = data.get("student_id") or data.get("id")
        first_name_in = safe_text(data.get("first_name"))
        last_name_in = safe_text(data.get("last_name"))
        fname_in = safe_text(data.get("full_name"))
        fn, ln, fname = split_atomic_name(full_name=fname_in, first_name=first_name_in, last_name=last_name_in)
        if not fname_in and not first_name_in:
            fname = ""
        email = safe_text(data.get("email")).lower()
        dept = safe_text(data.get("department")) or "Kompüter elmləri"
        year = int(data.get("year", 1) or 1)
        group_id = int(data.get("group_id")) if str(data.get("group_id") or "").isdigit() else None
        major_id = int(data.get("major_id")) if str(data.get("major_id") or "").isdigit() else None
        code_val = safe_text(data.get("code")) or None
        father_name = safe_text(data.get("father_name")) or None
        gender_val = safe_text(data.get("gender")).upper()[:1] or None
        birth_date_val = safe_text(data.get("birth_date")) or None
        phone_val = safe_text(data.get("phone")) or None
        faculty_id = parse_faculty_id(data.get("faculty_id"))
        if not faculty_id and major_id:
            m_obj = db.session.get(Major, major_id)
            if m_obj:
                faculty_id = m_obj.faculty_id
                if not data.get("department"):
                    dept = m_obj.name
        if not faculty_id and group_id:
            grp_obj = db.session.get(Group, group_id)
            if grp_obj:
                if grp_obj.faculty_id:
                    faculty_id = grp_obj.faculty_id
                if not major_id and grp_obj.major_id:
                    major_id = grp_obj.major_id

        if student_id and str(student_id).isdigit():
            s = db.session.get(User, int(student_id))
            if s and s.role == "student":
                if fname:
                    s.first_name = fn
                    s.last_name = ln
                    s.full_name = fname
                    s.avatar_initials = initials_from_name(fname)
                if email and email != s.email and not User.query.filter_by(email=email).first():
                    s.email = email
                if code_val and code_val != s.code and not User.query.filter_by(code=code_val).first():
                    s.code = code_val
                s.father_name = father_name if "father_name" in data else s.father_name
                s.gender = gender_val if "gender" in data else s.gender
                s.birth_date = birth_date_val if "birth_date" in data else s.birth_date
                s.phone = phone_val if "phone" in data else s.phone
                s.major_id = major_id if "major_id" in data else s.major_id
                s.department = dept
                s.year = year
                s.group_id = group_id
                s.faculty_id = faculty_id
                db.session.commit()
                flash(f"Student '{s.full_name}' updated.", "success")
                return redirect(url_for("admin_students"))

        if not fname or not email:
            flash("Full name and email are required.", "error")
        elif User.query.filter_by(email=email).first():
            flash("A user with that email already exists.", "error")
        else:
            if code_val and User.query.filter_by(code=code_val).first():
                code_val = None
            s = User(
                first_name=fn, last_name=ln,
                full_name=fname, email=email,
                password_hash=generate_password_hash(DEFAULT_PASSWORD),
                must_change_password=True,
                role="student", university_id=uni.id,
                faculty_id=faculty_id,
                major_id=major_id,
                code=code_val,
                father_name=father_name,
                gender=gender_val,
                birth_date=birth_date_val,
                phone=phone_val,
                department=dept, year=year,
                avatar_initials=initials_from_name(fname),
                group_id=group_id
            )
            db.session.add(s)
            db.session.commit()
            flash(f"Student '{fname}' added with default password {DEFAULT_PASSWORD}.", "success")
        return redirect(url_for("admin_students"))

    students = User.query.filter_by(role="student").order_by(User.full_name).all()
    student_rows = build_admin_student_rows(students)
    groups = Group.query.order_by(Group.name).all()
    faculties = Faculty.query.order_by(Faculty.code.asc()).all()
    majors = Major.query.order_by(Major.name.asc()).all()
    return render_template("admin_students.html", user=user, student_rows=student_rows,
                           students=students, groups=groups, faculties=faculties, majors=majors,
                           default_password=DEFAULT_PASSWORD)


@app.route("/admin/students/delete/<int:student_id>", methods=["POST"])
@role_required("admin")
def delete_admin_student(student_id):
    s = db.session.get(User, student_id)
    if not s or s.role != "student":
        flash("Student not found.", "error")
        return redirect(url_for("admin_students"))
    label = s.full_name
    Enrollment.query.filter_by(student_id=s.id).delete()
    PasswordResetToken.query.filter_by(user_id=s.id).delete()
    db.session.delete(s)
    db.session.commit()
    flash(f"Student '{label}' deleted.", "success")
    return redirect(url_for("admin_students"))


def _extract_competency_cids_from_data(data):
    """Returns (has_competency_field: bool, valid_course_ids: set[int])."""
    has_field = False
    raw_cids = []
    if hasattr(data, "getlist"):
        if "competency_course_ids" in data or "course_ids" in data or "competency_submitted" in data:
            has_field = True
            raw_cids = data.getlist("competency_course_ids") or data.getlist("course_ids")
    elif isinstance(data, dict):
        if "competency_course_ids" in data or "course_ids" in data:
            has_field = True
            val = data.get("competency_course_ids") if "competency_course_ids" in data else data.get("course_ids")
            if isinstance(val, list):
                raw_cids = val
            elif val not in (None, ""):
                raw_cids = [val]
    valid_cids = set()
    for rc in raw_cids:
        if str(rc).isdigit() and db.session.get(Course, int(rc)):
            valid_cids.add(int(rc))
    return has_field, valid_cids


def _save_or_update_teacher(data, uni=None):
    uni = uni or get_default_university()
    teacher_id = data.get("teacher_id") or data.get("id")
    first_name_in = safe_text(data.get("first_name"))
    last_name_in = safe_text(data.get("last_name"))
    fname_in = safe_text(data.get("full_name"))
    fn, ln, fname = split_atomic_name(full_name=fname_in, first_name=first_name_in, last_name=last_name_in)
    if not fname_in and not first_name_in:
        fname = ""
    email = safe_text(data.get("email")).lower()
    dept = safe_text(data.get("department")) or "Kompüter elmləri"
    major_id = int(data.get("major_id")) if str(data.get("major_id") or "").isdigit() else None
    code_val = safe_text(data.get("code")) or None
    father_name = safe_text(data.get("father_name")) or None
    gender_val = safe_text(data.get("gender")).upper()[:1] or None
    birth_date_val = safe_text(data.get("birth_date")) or None
    phone_val = safe_text(data.get("phone")) or None
    try:
        max_hours = int(data.get("max_hours", 18) or 18)
    except (TypeError, ValueError):
        max_hours = 18
    faculty_id = parse_faculty_id(data.get("faculty_id"))
    if not faculty_id and major_id:
        m_obj = db.session.get(Major, major_id)
        if m_obj and m_obj.faculty_id:
            faculty_id = m_obj.faculty_id
    has_comp_field, comp_cids = _extract_competency_cids_from_data(data)
    comp_cids = {db.session.get(Course, cid).code for cid in comp_cids}  # work by distinct course code
    specialty_in = safe_text(data.get("specialty"))
    emp_in = safe_text(data.get("employment_type"))
    emp_type = emp_in if emp_in in EMPLOYMENT_TYPES else None
    title_in = safe_text(data.get("academic_title"))
    acad_title = title_in if title_in in ACADEMIC_TITLES else None

    if teacher_id and str(teacher_id).isdigit():
        t = db.session.get(User, int(teacher_id))
        if t and t.role == "teacher":
            if has_comp_field:
                prev_count = teacher_course_count(t.id)
                probe = type("P", (), {"id": t.id,
                                       "employment_type": emp_type or t.employment_type,
                                       "academic_title": acad_title or t.academic_title})()
                li = get_course_limit_info(probe, len(comp_cids))
                if li["configured"] and len(comp_cids) > li["hard_max"] and len(comp_cids) > prev_count:
                    return None, COURSE_LIMIT_REACHED_MSG, False
            if emp_type:
                t.employment_type = emp_type
            if acad_title:
                t.academic_title = acad_title
            if fname:
                t.first_name = fn
                t.last_name = ln
                t.full_name = fname
                t.avatar_initials = initials_from_name(fname)
            if email and email != t.email and not User.query.filter_by(email=email).first():
                t.email = email
            if code_val and code_val != t.code and not User.query.filter_by(code=code_val).first():
                t.code = code_val
            if "father_name" in data:
                t.father_name = father_name
            if "gender" in data:
                t.gender = gender_val
            if "birth_date" in data:
                t.birth_date = birth_date_val
            if "phone" in data:
                t.phone = phone_val
            if "major_id" in data:
                t.major_id = major_id
            t.department = dept
            t.max_hours = max_hours
            t.faculty_id = faculty_id
            if "specialty" in data:
                t.specialty = specialty_in or None
            if has_comp_field:
                set_teacher_course_codes(t.id, comp_cids, mode="replace")
            db.session.commit()
            return t, None, True

    if not fname or not email:
        return None, "Full name and email are required.", False
    if User.query.filter_by(email=email).first():
        return None, "A user with that email already exists.", False
    if code_val and User.query.filter_by(code=code_val).first():
        code_val = None

    if has_comp_field:
        probe = type("P", (), {"id": None, "employment_type": emp_type or "full_time",
                               "academic_title": acad_title or "Adi müəllim"})()
        li = get_course_limit_info(probe, len(comp_cids))
        if li["configured"] and len(comp_cids) > li["hard_max"]:
            return None, COURSE_LIMIT_REACHED_MSG, False

    t = User(
        first_name=fn, last_name=ln,
        employment_type=emp_type or "full_time",
        academic_title=acad_title or "Adi müəllim",
        full_name=fname, email=email,
        password_hash=generate_password_hash(DEFAULT_PASSWORD),
        must_change_password=True,
        role="teacher", university_id=uni.id,
        faculty_id=faculty_id,
        major_id=major_id,
        code=code_val,
        father_name=father_name,
        gender=gender_val,
        birth_date=birth_date_val,
        phone=phone_val,
        department=dept,
        specialty=specialty_in or dept,
        max_hours=max_hours,
        avatar_initials=initials_from_name(fname)
    )
    db.session.add(t)
    db.session.flush()
    if has_comp_field:
        set_teacher_course_codes(t.id, comp_cids, mode="replace")
    db.session.commit()
    return t, None, False


def _delete_teacher_record(teacher_id):
    t = db.session.get(User, teacher_id)
    if not t or t.role != "teacher":
        return None, "Teacher not found."
    label = t.full_name
    Course.query.filter_by(teacher_id=t.id).update({"teacher_id": None})
    Course.query.filter_by(lab_teacher_id=t.id).update({"lab_teacher_id": None})
    ScheduleEntry.query.filter_by(teacher_id=t.id).update({"teacher_id": None})
    Exam.query.filter_by(teacher_id=t.id).delete()
    TeacherAvailability.query.filter_by(teacher_id=t.id).delete()
    TeacherCompetency.query.filter_by(teacher_id=t.id).delete()
    ExtraLessonRequest.query.filter_by(teacher_id=t.id).delete()
    PasswordResetToken.query.filter_by(user_id=t.id).delete()
    db.session.delete(t)
    db.session.commit()
    return label, None


@app.route("/admin/teachers", methods=["GET", "POST"])
@role_required("admin")
def admin_teachers():
    user = db.session.get(User, session["user_id"])
    uni = get_default_university()

    if request.method == "POST":
        data = request.form if request.form else (request.get_json(silent=True) or {})
        t, err_msg, is_update = _save_or_update_teacher(data, uni=uni)
        if err_msg:
            flash(err_msg, "error")
        elif is_update:
            flash(f"Teacher '{t.full_name}' updated.", "success")
        else:
            flash(f"Teacher '{t.full_name}' added with default password {DEFAULT_PASSWORD}.", "success")
        return redirect(url_for("admin_teachers"))

    teachers = User.query.filter_by(role="teacher").order_by(User.full_name).all()
    teacher_rows = build_admin_teacher_rows(teachers)
    faculties = Faculty.query.order_by(Faculty.code.asc()).all()
    majors = Major.query.order_by(Major.name.asc()).all()
    all_courses = sorted((secs[0] for secs in course_sections_by_code().values()), key=lambda c: (c.faculty_id or 0, c.code))
    deadline = get_availability_deadline()
    return render_template("admin_teachers.html", user=user, teacher_rows=teacher_rows,
                           teachers=teachers, faculties=faculties, majors=majors,
                           all_courses=all_courses,
                           availability_deadline=deadline,
                           availability_deadline_display=format_deadline_display(deadline),
                           availability_deadline_input=format_deadline_input(deadline),
                           is_deadline_expired=is_availability_deadline_expired(),
                           default_password=DEFAULT_PASSWORD)


@app.route("/admin/teachers/delete/<int:teacher_id>", methods=["POST"])
@role_required("admin")
def delete_admin_teacher(teacher_id):
    label, err_msg = _delete_teacher_record(teacher_id)
    if err_msg:
        flash(err_msg, "error")
    else:
        flash(f"Teacher '{label}' deleted.", "success")
    return redirect(url_for("admin_teachers"))


@app.route("/api/teachers", methods=["GET", "POST"])
@role_required("admin")
def api_teachers():
    if request.method == "GET":
        teachers = User.query.filter_by(role="teacher").order_by(User.full_name).all()
        comp_by_t = {}
        for tc in TeacherCompetency.query.all():
            comp_by_t.setdefault(tc.teacher_id, []).append(tc.course_id)
        return jsonify({
            "success": True,
            "teachers": [
                {
                    "id": t.id,
                    "user_id": t.user_id,
                    "first_name": t.first_name,
                    "last_name": t.last_name,
                    "full_name": t.full_name,
                    "email": t.email,
                    "department": t.department,
                    "faculty_id": t.faculty_id,
                    "faculty_name": t.faculty.name if t.faculty else None,
                    "max_hours": t.max_hours,
                    "competent_course_ids": comp_by_t.get(t.id, []),
                }
                for t in teachers
            ],
        })

    data = request.get_json(silent=True) or request.form or {}
    t, err_msg, is_update = _save_or_update_teacher(data)
    if err_msg:
        return jsonify({"success": False, "error": err_msg}), 400
    return jsonify({
        "success": True,
        "teacher": {
            "id": t.id,
            "user_id": t.user_id,
            "first_name": t.first_name,
            "last_name": t.last_name,
            "full_name": t.full_name,
            "email": t.email,
            "faculty_id": t.faculty_id,
        },
    }), (200 if is_update else 201)


@app.route("/api/teachers/<int:teacher_id>", methods=["GET", "POST", "PUT", "DELETE"])
@role_required("admin")
def api_teacher_detail(teacher_id):
    t = db.session.get(User, teacher_id)
    if not t or t.role != "teacher":
        return jsonify({"success": False, "error": "Teacher not found."}), 404
    if request.method == "GET":
        comps = [tc.course_id for tc in TeacherCompetency.query.filter_by(teacher_id=t.id).all()]
        return jsonify({
            "success": True,
            "teacher": {
                "id": t.id,
                "user_id": t.user_id,
                "first_name": t.first_name,
                "last_name": t.last_name,
                "full_name": t.full_name,
                "email": t.email,
                "department": t.department,
                "faculty_id": t.faculty_id,
                "faculty_name": t.faculty.name if t.faculty else None,
                "max_hours": t.max_hours,
                "competent_course_ids": comps,
            },
        })
    data = dict(request.get_json(silent=True) or request.form or {})
    if request.method == "DELETE" or str(data.get("action") or "").lower() == "delete":
        label, err_msg = _delete_teacher_record(teacher_id)
        if err_msg:
            return jsonify({"success": False, "error": err_msg}), 404
        return jsonify({"success": True, "message": f"Teacher '{label}' deleted."})
    data["teacher_id"] = teacher_id
    saved_t, err_msg, _is_upd = _save_or_update_teacher(data)
    if err_msg:
        return jsonify({"success": False, "error": err_msg}), 400
    return jsonify({"success": True, "teacher": {"id": saved_t.id, "full_name": saved_t.full_name, "faculty_id": saved_t.faculty_id}})


def validate_and_persist_course(data, course=None, uni=None):
    """
    Validates and persists Course attributes:
    - code / course_code: required non-empty unique string (e.g., CE204)
    - name / course_name: required non-empty string
    - credits: required positive integer (> 0)
    - faculty_id / department: optional/linked Faculty foreign key
    """
    uni = uni or get_default_university()
    code = safe_text(data.get("code") or data.get("course_code")).upper()
    name = safe_text(data.get("name") or data.get("course_name"))
    raw_credits = data.get("credits")

    if not code:
        return None, "Course code is required (e.g. CE204)."
    if not name:
        return None, "Course name is required."

    try:
        credits_val = int(raw_credits)
        if credits_val <= 0 or str(raw_credits).strip() != str(credits_val):
            return None, "Credit count must be a positive integer."
    except (TypeError, ValueError):
        return None, "Credit count must be a positive integer."

    # Phase 3: course.code is intentionally non-unique across multiple teacher sections (e.g. F001, F031)
    raw_tid = data.get("teacher_id")
    teacher_id = int(raw_tid) if str(raw_tid or "").isdigit() else (course.teacher_id if course and "teacher_id" not in data else None)
    if teacher_id:
        existing_same_section = Course.query.filter(
            db.func.upper(Course.code) == code,
            Course.teacher_id == teacher_id,
        ).first()
        if existing_same_section and (course is None or existing_same_section.id != course.id):
            return None, f"Course code '{code}' is already assigned to this teacher."

    raw_fac = data.get("faculty_id")
    faculty_id = None
    if raw_fac not in (None, "", "none", "null"):
        faculty_id = parse_faculty_id(raw_fac)
        if faculty_id is None:
            return None, "Selected faculty does not exist."
    elif course and course.faculty_id:
        faculty_id = course.faculty_id

    fac_obj = db.session.get(Faculty, faculty_id) if faculty_id else None
    dept_val = safe_text(data.get("department")) or (fac_obj.name if fac_obj else (course.department if course else "Kompüter elmləri"))

    raw_is_lab = data.get("is_lab")
    if isinstance(raw_is_lab, bool):
        is_lab = raw_is_lab
    elif raw_is_lab is not None:
        is_lab = str(raw_is_lab).strip().lower() in ("on", "true", "1", "yes", "lab")
    else:
        is_lab = bool(course.is_lab) if course else False

    raw_lab_tid = data.get("lab_teacher_id")
    lab_teacher_id = int(raw_lab_tid) if str(raw_lab_tid or "").isdigit() else (course.lab_teacher_id if course and "lab_teacher_id" not in data else None)

    try:
        lecture_hours = max(0, int(data.get("lecture_hours", course.lecture_hours if course else 2) or 0))
    except (TypeError, ValueError):
        lecture_hours = 2
    try:
        lab_hours = max(0, int(data.get("lab_hours", course.lab_hours if course else 2) or 0))
    except (TypeError, ValueError):
        lab_hours = 2

    if course is None:
        course = Course(
            code=code,
            name=name,
            credits=credits_val,
            department=dept_val,
            lecture_hours=lecture_hours,
            lab_hours=lab_hours,
            is_lab=is_lab,
            teacher_id=teacher_id,
            lab_teacher_id=lab_teacher_id,
            faculty_id=faculty_id,
            university_id=uni.id,
            color=safe_text(data.get("color")) or ("#7c3aed" if is_lab else "#0f8f5f"),
        )
        db.session.add(course)
        db.session.flush()
    else:
        course.code = code
        course.name = name
        course.credits = credits_val
        course.department = dept_val
        course.lecture_hours = lecture_hours
        course.lab_hours = lab_hours
        course.is_lab = is_lab
        course.teacher_id = teacher_id
        course.lab_teacher_id = lab_teacher_id
        course.faculty_id = faculty_id
        if data.get("color"):
            course.color = safe_text(data.get("color"))
        else:
            course.color = "#7c3aed" if is_lab else "#0f8f5f"

    if teacher_id:
        ensure_teacher_competency(teacher_id, course.id)
    if lab_teacher_id:
        ensure_teacher_competency(lab_teacher_id, course.id)

    if "provider_faculty_id" in data or "subject_specialty" in data:
        prov_id = parse_faculty_id(data.get("provider_faculty_id"))
        spec_val = safe_text(data.get("subject_specialty")) or None
        # keep every section of the same code consistent
        for sec in Course.query.filter_by(code=course.code).all():
            sec.provider_faculty_id = prov_id
            sec.subject_specialty = spec_val

    db.session.commit()
    generate_cross_faculty_announcements()
    return course, None


def _delete_course_record(course_id):
    course = db.session.get(Course, course_id)
    if not course:
        return None, "Course not found."
    c_label = f"{course.code} - {course.name}"
    ScheduleEntry.query.filter_by(course_id=course.id).delete()
    Exam.query.filter_by(course_id=course.id).delete()
    TeacherCompetency.query.filter_by(course_id=course.id).delete()
    Enrollment.query.filter_by(course_id=course.id).delete()
    CourseMaterial.query.filter_by(course_id=course.id).delete()
    ExtraLessonRequest.query.filter_by(course_id=course.id).delete()
    db.session.delete(course)
    db.session.commit()
    return c_label, None


@app.route("/admin/courses", methods=["GET", "POST"])
@role_required("admin")
def admin_courses():
    user = db.session.get(User, session["user_id"])
    uni = get_default_university()

    if request.method == "POST":
        data = request.form if request.form else (request.get_json(silent=True) or {})
        course_id = data.get("course_id") or data.get("id")
        target_course = db.session.get(Course, int(course_id)) if str(course_id or "").isdigit() else None
        is_update = target_course is not None
        saved_course, err_msg = validate_and_persist_course(data, course=target_course, uni=uni)
        if err_msg:
            flash(err_msg, "error")
            courses_list = Course.query.order_by(Course.code, Course.name).all()
            teachers = User.query.filter_by(role="teacher").order_by(User.full_name).all()
            faculties = Faculty.query.order_by(Faculty.code.asc()).all()
            t_map = {t.id: t for t in teachers}
            course_rows = build_admin_course_rows(courses_list, t_map)
            return render_template("admin_courses.html", user=user, course_rows=course_rows,
                                   courses=courses_list, teachers=teachers, faculties=faculties, t_map=t_map), 400

        action_word = "updated" if is_update else "added"
        flash(f"Subject '{saved_course.code} - {saved_course.name}' ({saved_course.credits} credits) {action_word}.", "success")
        return redirect(url_for("admin_courses"))

    courses_list = Course.query.order_by(Course.code, Course.name).all()
    teachers = User.query.filter_by(role="teacher").order_by(User.full_name).all()
    faculties = Faculty.query.order_by(Faculty.code.asc()).all()
    t_map = {t.id: t for t in teachers}
    course_rows = build_admin_course_rows(courses_list, t_map)
    return render_template("admin_courses.html", user=user, course_rows=course_rows,
                           courses=courses_list, teachers=teachers, faculties=faculties, t_map=t_map)


def _build_subjects_export_response(rows, fmt="xlsx", filename_prefix="subjects"):
    headers = [
        "Subject Code",
        "Subject Name",
        "Credits",
        "Faculty Code",
        "Faculty Name",
        "Provider Faculty",
        "Department",
        "Specialty",
        "Lecture Hours",
        "Lab Hours",
        "Lab Split Required",
        "Assigned Teacher",
        "2nd Lab Teacher",
        "Groups Count",
        "Groups",
    ]
    data_rows = []
    for row in rows:
        c = row["course"]
        t = row.get("teacher")
        lt = row.get("lab_teacher")
        grp_items = row.get("groups") or []
        grp_names = ", ".join(
            g["group"].name if isinstance(g, dict) else g.name
            for g in grp_items
            if (g.get("group") if isinstance(g, dict) else g)
        )
        data_rows.append([
            c.code,
            c.name,
            c.credits,
            c.faculty.code if c.faculty else "",
            c.faculty.name if c.faculty else "",
            c.provider_faculty.name if c.provider_faculty else "",
            c.department or "",
            c.subject_specialty or "",
            c.lecture_hours if c.lecture_hours is not None else 2,
            c.lab_hours if c.lab_hours is not None else 2,
            "Yes" if c.is_lab else "No",
            t.full_name if t else "Unassigned",
            lt.full_name if lt and (not t or lt.id != t.id) else "",
            len(grp_items),
            grp_names,
        ])

    stamp = datetime.utcnow().strftime("%Y%m%d")
    if fmt == "csv" or not EXCEL_AVAILABLE:
        sio = io.StringIO()
        writer = csv.writer(sio)
        writer.writerow(headers)
        writer.writerows(data_rows)
        buf = io.BytesIO(sio.getvalue().encode("utf-8-sig"))
        buf.seek(0)
        return send_file(
            buf,
            as_attachment=True,
            download_name=f"{filename_prefix}_{stamp}.csv",
            mimetype="text/csv; charset=utf-8",
        )

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Subjects"
    hdr_fill = PatternFill("solid", fgColor="146C63")
    hdr_font = Font(bold=True, color="FFFFFF")
    thin_border = Border(
        left=Side(style="thin", color="D5D2CA"),
        right=Side(style="thin", color="D5D2CA"),
        top=Side(style="thin", color="D5D2CA"),
        bottom=Side(style="thin", color="D5D2CA"),
    )
    ws.append(headers)
    for cell in ws[1]:
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
    for r_vals in data_rows:
        ws.append(r_vals)
    for row_cells in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row_cells:
            cell.border = thin_border
            cell.alignment = Alignment(vertical="center")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for col in ws.columns:
        max_len = max((len(str(c.value or "")) for c in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 4, 12), 48)
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return send_file(
        buf,
        as_attachment=True,
        download_name=f"{filename_prefix}_{stamp}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.route("/admin/courses/export")
@role_required("admin")
def export_courses_excel():
    fmt = (request.args.get("format") or "xlsx").strip().lower()
    if fmt not in ("xlsx", "csv"):
        fmt = "xlsx"
    if fmt == "xlsx" and not EXCEL_AVAILABLE:
        flash("Excel export requires pandas and openpyxl.", "error")
        return redirect(url_for("admin_courses"))

    q_code = (request.args.get("code") or "").strip().lower()
    q_name = (request.args.get("name") or "").strip().lower()
    q_faculty = (request.args.get("faculty") or "").strip().lower()

    courses_list = Course.query.order_by(Course.code, Course.name).all()
    teachers = User.query.filter_by(role="teacher").order_by(User.full_name).all()
    t_map = {t.id: t for t in teachers}
    course_rows = build_admin_course_rows(courses_list, t_map)

    filtered_rows = []
    for row in course_rows:
        c = row["course"]
        fac_str = f"{c.faculty.code} {c.faculty.name}".lower() if c.faculty else ""
        if q_code and q_code not in (c.code or "").lower():
            continue
        if q_name and q_name not in (c.name or "").lower():
            continue
        if q_faculty and q_faculty not in fac_str:
            continue
        filtered_rows.append(row)

    return _build_subjects_export_response(filtered_rows, fmt=fmt, filename_prefix="subjects_catalog")


@app.route("/courses/export")
@login_required
def export_portal_courses():
    fmt = (request.args.get("format") or "xlsx").strip().lower()
    if fmt not in ("xlsx", "csv"):
        fmt = "xlsx"
    if fmt == "xlsx" and not EXCEL_AVAILABLE:
        flash("Excel export requires pandas and openpyxl.", "error")
        return redirect(url_for("courses"))

    user = db.session.get(User, session["user_id"])
    q = (request.args.get("q") or "").strip().lower()
    rows = []

    if session.get("role") == "student":
        enrollments = Enrollment.query.filter_by(student_id=user.id).all()
        is_published = get_publish_status()
        scheduled_course_ids = {e.course_id for e in ScheduleEntry.query.all()} if is_published else set()
        items = []
        for e in enrollments:
            c = db.session.get(Course, e.course_id)
            if not c:
                continue
            t = db.session.get(User, c.teacher_id) if c.teacher_id else None
            lt = db.session.get(User, c.lab_teacher_id) if c.lab_teacher_id else None
            items.append({
                "course": c,
                "teacher": t,
                "lab_teacher": lt,
                "groups": [user.group] if user.group else [],
                "in_schedule": c.id in scheduled_course_ids,
            })
        if is_published and any(item["in_schedule"] for item in items):
            items = [item for item in items if item["in_schedule"]]
        rows = items
    elif session.get("role") == "teacher":
        my_courses = Course.query.filter_by(teacher_id=user.id).order_by(Course.code, Course.name).all()
        t_map = {t.id: t for t in User.query.filter_by(role="teacher").all()}
        rows = build_admin_course_rows(my_courses, t_map)
    else:
        all_courses = Course.query.order_by(Course.code, Course.name).all()
        t_map = {t.id: t for t in User.query.filter_by(role="teacher").all()}
        rows = build_admin_course_rows(all_courses, t_map)

    if q:
        filtered = []
        for r in rows:
            c = r["course"]
            t = r.get("teacher")
            hay = " ".join([
                c.code or "",
                c.name or "",
                c.faculty.code if c.faculty else "",
                c.faculty.name if c.faculty else "",
                t.full_name if t else "",
            ]).lower()
            if q in hay:
                filtered.append(r)
        rows = filtered

    return _build_subjects_export_response(rows, fmt=fmt, filename_prefix="my_subjects")


@app.route("/admin/courses/edit/<int:course_id>", methods=["POST"])
@role_required("admin")
def edit_admin_course(course_id):
    course = db.session.get(Course, course_id)
    if not course:
        flash("Subject not found.", "error")
        return redirect(url_for("admin_courses"))
    data = request.form if request.form else (request.get_json(silent=True) or {})
    saved_course, err_msg = validate_and_persist_course(data, course=course)
    if err_msg:
        flash(err_msg, "error")
    else:
        flash(f"Subject '{saved_course.code} - {saved_course.name}' updated.", "success")
    return redirect(url_for("admin_courses"))


@app.route("/admin/courses/delete/<int:course_id>", methods=["POST"])
@role_required("admin")
def delete_admin_course(course_id):
    c_label, err_msg = _delete_course_record(course_id)
    if err_msg:
        flash(err_msg, "error")
    else:
        flash(f"Subject '{c_label}' deleted.", "success")
    return redirect(url_for("admin_courses"))


@app.route("/api/courses", methods=["GET", "POST"])
@role_required("admin")
def api_courses():
    uni = get_default_university()
    if request.method == "GET":
        courses_list = Course.query.order_by(Course.code, Course.name).all()
        return jsonify({
            "success": True,
            "courses": [
                {
                    "id": c.id,
                    "course_id": c.course_id,
                    "code": c.code,
                    "course_code": c.course_code,
                    "name": c.name,
                    "course_name": c.course_name,
                    "credits": c.credits,
                    "department": c.department,
                    "faculty_id": c.faculty_id,
                    "faculty_code": c.faculty.code if c.faculty else None,
                    "faculty_name": c.faculty.name if c.faculty else None,
                    "teacher_id": c.teacher_id,
                    "lab_teacher_id": c.lab_teacher_id,
                    "lecture_hours": c.lecture_hours,
                    "lab_hours": c.lab_hours,
                    "is_lab": c.is_lab,
                }
                for c in courses_list
            ],
        })

    data = request.get_json(silent=True) or request.form or {}
    course_id = data.get("course_id") or data.get("id")
    target_course = db.session.get(Course, int(course_id)) if str(course_id or "").isdigit() else None
    is_update = target_course is not None
    saved_course, err_msg = validate_and_persist_course(data, course=target_course, uni=uni)
    if err_msg:
        return jsonify({"success": False, "error": err_msg}), 400
    return jsonify({
        "success": True,
        "course": {
            "id": saved_course.id,
            "course_id": saved_course.course_id,
            "code": saved_course.code,
            "course_code": saved_course.course_code,
            "name": saved_course.name,
            "course_name": saved_course.course_name,
            "credits": saved_course.credits,
            "department": saved_course.department,
            "faculty_id": saved_course.faculty_id,
            "faculty_name": saved_course.faculty.name if saved_course.faculty else None,
            "teacher_id": saved_course.teacher_id,
            "lab_teacher_id": saved_course.lab_teacher_id,
            "lecture_hours": saved_course.lecture_hours,
            "lab_hours": saved_course.lab_hours,
            "is_lab": saved_course.is_lab,
        },
    }), (200 if is_update else 201)


@app.route("/api/courses/<int:course_id>", methods=["GET", "POST", "PUT", "DELETE"])
@role_required("admin")
def api_course_detail(course_id):
    course = db.session.get(Course, course_id)
    if not course:
        return jsonify({"success": False, "error": "Course not found."}), 404

    if request.method == "GET":
        return jsonify({
            "success": True,
            "course": {
                "id": course.id,
                "course_id": course.course_id,
                "code": course.code,
                "course_code": course.course_code,
                "name": course.name,
                "course_name": course.course_name,
                "credits": course.credits,
                "department": course.department,
                "faculty_id": course.faculty_id,
                "faculty_name": course.faculty.name if course.faculty else None,
                "teacher_id": course.teacher_id,
                "lab_teacher_id": course.lab_teacher_id,
                "lecture_hours": course.lecture_hours,
                "lab_hours": course.lab_hours,
                "is_lab": course.is_lab,
            },
        })

    data = request.get_json(silent=True) or request.form or {}
    if request.method == "DELETE" or str(data.get("action") or "").lower() == "delete":
        c_label, _err = _delete_course_record(course_id)
        return jsonify({"success": True, "message": f"Course '{c_label}' deleted."})

    saved_course, err_msg = validate_and_persist_course(data, course=course)
    if err_msg:
        return jsonify({"success": False, "error": err_msg}), 400

    return jsonify({
        "success": True,
        "course": {
            "id": saved_course.id,
            "course_id": saved_course.course_id,
            "code": saved_course.code,
            "course_code": saved_course.course_code,
            "name": saved_course.name,
            "course_name": saved_course.course_name,
            "credits": saved_course.credits,
            "department": saved_course.department,
            "faculty_id": saved_course.faculty_id,
            "faculty_name": saved_course.faculty.name if saved_course.faculty else None,
            "teacher_id": saved_course.teacher_id,
            "lab_teacher_id": saved_course.lab_teacher_id,
            "lecture_hours": saved_course.lecture_hours,
            "lab_hours": saved_course.lab_hours,
            "is_lab": saved_course.is_lab,
        },
    })


def _save_or_update_room(data, uni=None):
    uni = uni or get_default_university()
    room_id = data.get("room_id") or data.get("id")
    name = safe_text(data.get("name") or data.get("room_number"))
    building = safe_text(data.get("building")) or ("Laboratory Block" if "lab" in name.lower() else "Main Building")
    try:
        capacity = int(data.get("capacity", 30) or 30)
    except (TypeError, ValueError):
        capacity = -1
    room_type = safe_text(data.get("room_type")) or ""
    raw_is_lab = data.get("is_lab")
    is_lab = (
        raw_is_lab if isinstance(raw_is_lab, bool)
        else (str(raw_is_lab or "").lower() in ("on", "true", "1", "yes") or "lab" in room_type.lower())
    )
    if not room_type:
        room_type = "Laboratoriya" if is_lab else "Mühazirə"
    faculty_id = parse_faculty_id(data.get("faculty_id"))

    if not name or capacity <= 0:
        return None, "Valid room number and positive capacity (> 0) are required.", False

    dup_room = Room.query.filter(
        db.func.lower(Room.room_number) == name.lower(),
        db.func.lower(Room.building) == building.lower(),
    ).first()

    if room_id and str(room_id).isdigit():
        r = db.session.get(Room, int(room_id))
        if r:
            if dup_room and dup_room.id != r.id:
                return None, f"Room '{name}' in '{building}' already exists.", False
            r.name = name
            r.building = building
            r.capacity = capacity
            r.room_type = room_type
            r.is_lab = is_lab
            r.faculty_id = faculty_id
            db.session.commit()
            return r, None, True

    if dup_room:
        return None, f"Room '{name}' in '{building}' already exists.", False

    r = Room(
        name=name,
        building=building,
        room_type=room_type,
        capacity=capacity,
        is_lab=is_lab,
        faculty_id=faculty_id,
        university_id=uni.id,
    )
    db.session.add(r)
    db.session.commit()
    return r, None, False


def _delete_room_record(room_id):
    r = db.session.get(Room, room_id)
    if not r:
        return None, "Room not found."
    label = r.name
    ScheduleEntry.query.filter_by(room_id=r.id).delete()
    Exam.query.filter_by(room_id=r.id).delete()
    ExtraLessonRequest.query.filter_by(room_id=r.id).delete()
    db.session.delete(r)
    db.session.commit()
    return label, None


@app.route("/admin/rooms", methods=["GET", "POST"])
@role_required("admin")
def admin_rooms():
    user = db.session.get(User, session["user_id"])
    uni = get_default_university()

    if request.method == "POST":
        data = request.form if request.form else (request.get_json(silent=True) or {})
        r, err_msg, is_update = _save_or_update_room(data, uni=uni)
        if err_msg:
            flash(err_msg, "error")
        else:
            word = "updated" if is_update else "added"
            flash(f"Room '{r.name}' ({r.building}) {word}.", "success")
        return redirect(url_for("admin_rooms"))

    rooms = Room.query.order_by(Room.name).all()
    faculties = Faculty.query.order_by(Faculty.code.asc()).all()
    return render_template("admin_rooms.html", user=user, rooms=rooms, faculties=faculties)


@app.route("/admin/rooms/delete/<int:room_id>", methods=["POST"])
@role_required("admin")
def delete_admin_room(room_id):
    label, err_msg = _delete_room_record(room_id)
    if err_msg:
        flash(err_msg, "error")
    else:
        flash(f"Room '{label}' deleted.", "success")
    return redirect(url_for("admin_rooms"))


@app.route("/api/rooms", methods=["GET", "POST"])
@role_required("admin")
def api_rooms():
    if request.method == "GET":
        rooms = Room.query.order_by(Room.name).all()
        return jsonify({
            "success": True,
            "rooms": [
                {
                    "id": r.id,
                    "room_id": r.room_id,
                    "name": r.name,
                    "room_number": r.room_number,
                    "building": r.building,
                    "room_type": r.room_type,
                    "capacity": r.capacity,
                    "is_lab": r.is_lab,
                    "faculty_id": r.faculty_id,
                    "faculty_name": r.faculty.name if r.faculty else None,
                }
                for r in rooms
            ],
        })

    data = request.get_json(silent=True) or request.form or {}
    r, err_msg, is_update = _save_or_update_room(data)
    if err_msg:
        return jsonify({"success": False, "error": err_msg}), 400
    return jsonify({
        "success": True,
        "room": {
            "id": r.id,
            "room_id": r.room_id,
            "name": r.name,
            "room_number": r.room_number,
            "building": r.building,
            "capacity": r.capacity,
            "is_lab": r.is_lab,
            "faculty_id": r.faculty_id,
        },
    }), (200 if is_update else 201)


@app.route("/api/rooms/<int:room_id>", methods=["GET", "POST", "PUT", "DELETE"])
@role_required("admin")
def api_room_detail(room_id):
    r = db.session.get(Room, room_id)
    if not r:
        return jsonify({"success": False, "error": "Room not found."}), 404
    if request.method == "GET":
        return jsonify({
            "success": True,
            "room": {
                "id": r.id,
                "room_id": r.room_id,
                "name": r.name,
                "room_number": r.room_number,
                "building": r.building,
                "room_type": r.room_type,
                "capacity": r.capacity,
                "is_lab": r.is_lab,
                "faculty_id": r.faculty_id,
                "faculty_name": r.faculty.name if r.faculty else None,
            },
        })
    data = dict(request.get_json(silent=True) or request.form or {})
    if request.method == "DELETE" or str(data.get("action") or "").lower() == "delete":
        label, err_msg = _delete_room_record(room_id)
        if err_msg:
            return jsonify({"success": False, "error": err_msg}), 404
        return jsonify({"success": True, "message": f"Room '{label}' deleted."})
    data["room_id"] = room_id
    saved_r, err_msg, _is_upd = _save_or_update_room(data)
    if err_msg:
        return jsonify({"success": False, "error": err_msg}), 400
    return jsonify({
        "success": True,
        "room": {
            "id": saved_r.id,
            "room_id": saved_r.room_id,
            "name": saved_r.name,
            "room_number": saved_r.room_number,
            "building": saved_r.building,
            "capacity": saved_r.capacity,
            "is_lab": saved_r.is_lab,
            "faculty_id": saved_r.faculty_id,
        },
    })


@app.route("/admin/rooms/empty", methods=["GET", "POST"])
@role_required("admin")
def admin_empty_rooms():
    data = request.get_json(silent=True) or (request.form if request.method == "POST" else request.args)
    day = safe_text(data.get("day"))
    date_text = safe_text(data.get("date") or data.get("lesson_date"))
    start_text = safe_text(data.get("start_time"))
    end_text = safe_text(data.get("end_time"))

    if date_text:
        try:
            selected = datetime.strptime(date_text, "%Y-%m-%d")
            day = WEEKDAYS[selected.weekday()] if selected.weekday() < len(WEEKDAYS) else selected.strftime("%A")
        except ValueError:
            return jsonify({"success": False, "error": "Please enter a valid date."}), 400

    start_min = parse_time_value(start_text)
    end_min = parse_time_value(end_text)
    if not day or start_min is None or end_min is None or start_min >= end_min:
        return jsonify({"success": False, "error": "Please select a day/date and a valid time range."}), 400

    rooms = Room.query.order_by(Room.name).all()
    empty_rooms = find_empty_rooms_for_slot(rooms, day, start_min, end_min)
    return jsonify({
        "success": True,
        "day": day,
        "start_time": format_time_minutes(start_min),
        "end_time": format_time_minutes(end_min),
        "rooms": empty_rooms,
        "available_rooms": empty_rooms,
        "count": len(empty_rooms),
    })


@app.route("/api/rooms/empty", methods=["GET", "POST"])
@role_required("admin")
def api_empty_rooms():
    return admin_empty_rooms()


def _save_or_update_group(data, uni=None):
    uni = uni or get_default_university()
    group_id = data.get("group_id") or data.get("id")
    name = safe_text(data.get("name") or data.get("group_name"))
    major_id = int(data.get("major_id")) if str(data.get("major_id") or "").isdigit() else None
    m_obj = db.session.get(Major, major_id) if major_id else None
    major = safe_text(data.get("major")) or (m_obj.name if m_obj else "Kompüter elmləri")
    try:
        year = int(data.get("year") or data.get("academic_year") or 1)
    except (TypeError, ValueError):
        year = 1
    raw_size = data.get("size") if data.get("size") not in (None, "") else data.get("student_count", 25)
    try:
        size = int(raw_size)
    except (TypeError, ValueError):
        size = -1
    shift = safe_text(data.get("shift")) or "Səhər"
    faculty_id = parse_faculty_id(data.get("faculty_id"))
    if not faculty_id and m_obj and m_obj.faculty_id:
        faculty_id = m_obj.faculty_id
    fac_obj = db.session.get(Faculty, faculty_id) if faculty_id else None
    faculty_name = safe_text(data.get("faculty_name")) or (fac_obj.name if fac_obj else None)

    if not name or size <= 0:
        return None, "Group name and a positive student count (> 0) are required.", False

    dup_grp = Group.query.filter(db.func.lower(Group.group_name) == name.lower()).first()

    if group_id and str(group_id).isdigit():
        g = db.session.get(Group, int(group_id))
        if g:
            if dup_grp and dup_grp.id != g.id:
                return None, f"Group '{name}' already exists.", False
            g.name = name
            g.major_id = major_id if "major_id" in data else g.major_id
            g.major = major
            g.year = year
            g.size = size
            g.shift = shift
            g.faculty_id = faculty_id
            g.faculty_name = faculty_name
            db.session.commit()
            return g, None, True

    if dup_grp:
        return None, f"Group '{name}' already exists.", False

    g = Group(
        name=name,
        major_id=major_id,
        major=major,
        year=year,
        size=size,
        shift=shift,
        faculty_id=faculty_id,
        faculty_name=faculty_name,
        university_id=uni.id,
    )
    db.session.add(g)
    db.session.commit()
    return g, None, False


def _delete_group_record(group_id):
    g = db.session.get(Group, group_id)
    if not g:
        return None, "Group not found."
    label = g.name
    User.query.filter_by(group_id=g.id).update({"group_id": None})
    Exam.query.filter_by(group_id=g.id).delete()
    ScheduleEntry.query.filter_by(group_id=g.id).delete()
    db.session.delete(g)
    db.session.commit()
    return label, None


@app.route("/admin/groups", methods=["GET", "POST"])
@role_required("admin")
def admin_groups():
    user = db.session.get(User, session["user_id"])
    uni = get_default_university()

    if request.method == "POST":
        data = request.form if request.form else (request.get_json(silent=True) or {})
        g, err_msg, is_update = _save_or_update_group(data, uni=uni)
        if err_msg:
            flash(err_msg, "error")
        else:
            word = "updated" if is_update else "added"
            flash(f"Group '{g.name}' {word}.", "success")
        return redirect(url_for("admin_groups"))

    groups = Group.query.order_by(Group.name).all()
    group_rows = build_admin_group_rows(groups)
    faculties = Faculty.query.order_by(Faculty.code.asc()).all()
    majors = Major.query.order_by(Major.name.asc()).all()
    return render_template("admin_groups.html", user=user, group_rows=group_rows, groups=groups, faculties=faculties, majors=majors)


@app.route("/admin/groups/delete/<int:group_id>", methods=["POST"])
@role_required("admin")
def delete_admin_group(group_id):
    label, err_msg = _delete_group_record(group_id)
    if err_msg:
        flash(err_msg, "error")
    else:
        flash(f"Group '{label}' deleted.", "success")
    return redirect(url_for("admin_groups"))


@app.route("/api/groups", methods=["GET", "POST"])
@role_required("admin")
def api_groups():
    if request.method == "GET":
        groups = Group.query.order_by(Group.name).all()
        return jsonify({
            "success": True,
            "groups": [
                {
                    "id": g.id,
                    "group_id": g.group_id,
                    "name": g.name,
                    "group_name": g.group_name,
                    "major": g.major,
                    "year": g.year,
                    "academic_year": g.academic_year,
                    "size": g.size,
                    "student_count": g.student_count,
                    "shift": g.shift,
                    "faculty_id": g.faculty_id,
                    "faculty_name": g.faculty.name if g.faculty else g.faculty_name,
                    "subgroups": calculate_lab_subgroups(g.size),
                }
                for g in groups
            ],
        })

    data = request.get_json(silent=True) or request.form or {}
    g, err_msg, is_update = _save_or_update_group(data)
    if err_msg:
        return jsonify({"success": False, "error": err_msg}), 400
    return jsonify({
        "success": True,
        "group": {
            "id": g.id,
            "group_id": g.group_id,
            "name": g.name,
            "group_name": g.group_name,
            "size": g.size,
            "student_count": g.student_count,
            "academic_year": g.academic_year,
            "faculty_id": g.faculty_id,
            "faculty_name": g.faculty.name if g.faculty else g.faculty_name,
            "subgroups": calculate_lab_subgroups(g.size),
        },
    }), (200 if is_update else 201)


@app.route("/api/groups/<int:group_id>", methods=["GET", "POST", "PUT", "DELETE"])
@role_required("admin")
def api_group_detail(group_id):
    g = db.session.get(Group, group_id)
    if not g:
        return jsonify({"success": False, "error": "Group not found."}), 404
    if request.method == "GET":
        return jsonify({
            "success": True,
            "group": {
                "id": g.id,
                "group_id": g.group_id,
                "name": g.name,
                "group_name": g.group_name,
                "major": g.major,
                "year": g.year,
                "academic_year": g.academic_year,
                "size": g.size,
                "student_count": g.student_count,
                "shift": g.shift,
                "faculty_id": g.faculty_id,
                "faculty_name": g.faculty.name if g.faculty else g.faculty_name,
                "subgroups": calculate_lab_subgroups(g.size),
            },
        })
    data = dict(request.get_json(silent=True) or request.form or {})
    if request.method == "DELETE" or str(data.get("action") or "").lower() == "delete":
        label, err_msg = _delete_group_record(group_id)
        if err_msg:
            return jsonify({"success": False, "error": err_msg}), 404
        return jsonify({"success": True, "message": f"Group '{label}' deleted."})
    data["group_id"] = group_id
    saved_g, err_msg, _is_upd = _save_or_update_group(data)
    if err_msg:
        return jsonify({"success": False, "error": err_msg}), 400
    return jsonify({
        "success": True,
        "group": {
            "id": saved_g.id,
            "group_id": saved_g.group_id,
            "name": saved_g.name,
            "group_name": saved_g.group_name,
            "size": saved_g.size,
            "student_count": saved_g.student_count,
            "faculty_id": saved_g.faculty_id,
            "subgroups": calculate_lab_subgroups(saved_g.size),
        },
    })


# ─────────────── 3NF TIMESLOT MANAGEMENT ROUTES ───────────────
def _save_or_update_timeslot(data):
    ts_id = data.get("timeslot_id") or data.get("id")
    st_min = parse_time_value(data.get("start_time"))
    et_min = parse_time_value(data.get("end_time"))
    if st_min is None or et_min is None or st_min >= et_min:
        return None, "Valid start_time and end_time (with end_time > start_time) are required.", False
    st_str = format_time_minutes(st_min)
    et_str = format_time_minutes(et_min)
    label = safe_text(data.get("slot_label")) or f"Slot ({st_str} - {et_str})"

    dup = Timeslot.query.filter_by(start_time=st_str, end_time=et_str).first()
    if ts_id and str(ts_id).isdigit():
        ts = db.session.get(Timeslot, int(ts_id))
        if ts:
            if dup and dup.timeslot_id != ts.timeslot_id:
                return None, f"Timeslot {st_str} - {et_str} already exists.", False
            ts.start_time = st_str
            ts.end_time = et_str
            ts.slot_label = label
            db.session.commit()
            return ts, None, True

    if dup:
        dup.slot_label = label
        db.session.commit()
        return dup, None, True

    ts = Timeslot(start_time=st_str, end_time=et_str, slot_label=label)
    db.session.add(ts)
    db.session.commit()
    return ts, None, False


@app.route("/admin/timeslots", methods=["GET", "POST"])
@role_required("admin")
def admin_timeslots():
    if request.method == "GET":
        return admin_settings()
    data = request.form if request.form else (request.get_json(silent=True) or {})
    ts, err_msg, is_upd = _save_or_update_timeslot(data)
    if err_msg:
        flash(err_msg, "error")
    else:
        flash(f"Timeslot '{ts.slot_label}' ({ts.start_time} - {ts.end_time}) {'updated' if is_upd else 'added'}.", "success")
    return redirect(get_form_redirect_target("admin_settings"))


@app.route("/admin/timeslots/delete/<int:timeslot_id>", methods=["POST"])
@role_required("admin")
def delete_admin_timeslot(timeslot_id):
    ts = db.session.get(Timeslot, timeslot_id)
    if not ts:
        flash("Timeslot not found.", "error")
        return redirect(get_form_redirect_target("admin_settings"))
    if ScheduleEntry.query.filter_by(timeslot_id=ts.timeslot_id).count() > 0:
        flash("Cannot delete a timeslot that is currently used by active schedule entries.", "error")
        return redirect(get_form_redirect_target("admin_settings"))
    label = f"{ts.slot_label} ({ts.start_time} - {ts.end_time})"
    TeacherAvailability.query.filter_by(timeslot_id=ts.timeslot_id).delete()
    db.session.delete(ts)
    db.session.commit()
    flash(f"Timeslot '{label}' deleted.", "success")
    return redirect(get_form_redirect_target("admin_settings"))


@app.route("/api/timeslots", methods=["GET", "POST"])
@login_required
def api_timeslots():
    ensure_default_timeslots()
    if request.method == "GET":
        slots = Timeslot.query.order_by(Timeslot.start_time.asc(), Timeslot.end_time.asc()).all()
        return jsonify({
            "success": True,
            "timeslots": [
                {
                    "id": s.id,
                    "timeslot_id": s.timeslot_id,
                    "start_time": s.start_time,
                    "end_time": s.end_time,
                    "slot_label": s.slot_label,
                }
                for s in slots
            ],
        })
    if session.get("role") != "admin":
        return jsonify({"success": False, "error": "Unauthorized"}), 403
    data = request.get_json(silent=True) or request.form or {}
    ts, err_msg, is_upd = _save_or_update_timeslot(data)
    if err_msg:
        return jsonify({"success": False, "error": err_msg}), 400
    return jsonify({
        "success": True,
        "timeslot": {
            "id": ts.id,
            "timeslot_id": ts.timeslot_id,
            "start_time": ts.start_time,
            "end_time": ts.end_time,
            "slot_label": ts.slot_label,
        },
    }), (200 if is_upd else 201)


# ─────────────── ADMIN AUDIT LOG PAGE & API (BR10, FR9) ───────────────
@app.route("/admin/audit-log")
@app.route("/admin/audit-logs")
@role_required("admin")
def admin_audit_log():
    user = db.session.get(User, session["user_id"])
    action_filter = safe_text(request.args.get("action_type")).upper()
    actor_filter = request.args.get("performed_by", type=int)
    date_filter = safe_text(request.args.get("date"))

    q = AuditLog.query
    if action_filter in ("CREATE", "UPDATE", "DELETE", "CONFIRM"):
        q = q.filter(AuditLog.action_type == action_filter)
    if actor_filter:
        q = q.filter(AuditLog.performed_by == actor_filter)

    logs = q.order_by(AuditLog.timestamp.desc(), AuditLog.log_id.desc()).limit(300).all()
    users_map = {u.id: u for u in User.query.all()}
    parsed_logs = []
    for row in logs:
        ts_str = row.timestamp.strftime("%Y-%m-%d %H:%M:%S") if row.timestamp else ""
        if date_filter and not ts_str.startswith(date_filter):
            continue
        try:
            detail_obj = json.loads(row.details) if row.details else {}
        except Exception:
            detail_obj = {"summary": str(row.details or ""), "before": None, "after": None}
        actor = users_map.get(row.performed_by)
        parsed_logs.append({
            "log": row,
            "log_id": row.log_id,
            "schedule_id": row.schedule_id,
            "action_type": row.action_type,
            "timestamp_str": ts_str,
            "actor_name": actor.full_name if actor else "System / Admin",
            "actor_email": actor.email if actor else "",
            "summary": detail_obj.get("summary") or row.details,
            "before": detail_obj.get("before"),
            "after": detail_obj.get("after"),
        })

    all_admins_teachers = User.query.filter(User.role.in_(["admin", "teacher"])).order_by(User.full_name.asc()).all()
    return render_template(
        "admin_audit_log.html",
        user=user,
        audit_logs=parsed_logs,
        actors=all_admins_teachers,
        action_filter=action_filter,
        actor_filter=actor_filter,
        date_filter=date_filter,
    )


@app.route("/api/audit-logs")
@role_required("admin")
def api_audit_logs():
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc(), AuditLog.log_id.desc()).limit(200).all()
    users_map = {u.id: u for u in User.query.all()}
    return jsonify({
        "success": True,
        "audit_logs": [
            {
                "log_id": r.log_id,
                "schedule_id": r.schedule_id,
                "action_type": r.action_type,
                "performed_by": r.performed_by,
                "performed_by_name": users_map[r.performed_by].full_name if r.performed_by in users_map else "Admin",
                "timestamp": r.timestamp.isoformat() if r.timestamp else None,
                "details": r.details,
            }
            for r in logs
        ],
    })


@app.route("/admin/generated-timetable")
@role_required("admin")
def admin_generated_timetable():
    ensure_default_timeslots()
    user = db.session.get(User, session["user_id"])
    last_upload = UploadedTimetableFile.query.order_by(UploadedTimetableFile.uploaded_at.desc()).first()
    if last_upload and last_upload.analysis_status in ["uploaded", "analyzed", "issues"]:
        generated_schedule = []
    else:
        generated_schedule = GeneratedTimetable.query.order_by(GeneratedTimetable.day, GeneratedTimetable.start_time).all()
    if generated_schedule and ScheduleEntry.query.count() == 0:
        entries = build_generated_master_rows(generated_schedule)
        source_label = "Smart timetable draft"
    else:
        schedule = ScheduleEntry.query.order_by(ScheduleEntry.day, ScheduleEntry.time_start).all()
        if schedule:
            entries = build_schedule_master_rows(schedule)
            source_label = "Active timetable"
        else:
            entries = build_generated_master_rows(generated_schedule)
            source_label = "Smart timetable draft"
    conflicts = detect_master_row_conflicts(entries)
    is_published = get_publish_status()
    all_courses = Course.query.order_by(Course.code.asc()).all()
    all_groups = Group.query.order_by(Group.name.asc()).all()
    all_rooms = Room.query.order_by(Room.name.asc()).all()
    all_teachers = User.query.filter_by(role="teacher").order_by(User.full_name.asc()).all()
    all_timeslots = Timeslot.query.order_by(Timeslot.start_time.asc(), Timeslot.end_time.asc()).all()
    return render_template("generated_timetable.html", user=user, entries=entries,
                           conflict_count=len(conflicts), is_published=is_published,
                           source_label=source_label,
                           courses=all_courses, groups=all_groups, rooms=all_rooms,
                           teachers=all_teachers, timeslots=all_timeslots)

@app.route("/admin/send-timetable", methods=["POST"])
@role_required("admin")
def send_timetable_to_sections():
    redirect_target = get_form_redirect_target("admin_generated_timetable")
    try:
        generated_count = GeneratedTimetable.query.filter_by(status="scheduled").count()
        active_count = ScheduleEntry.query.count()
        if generated_count:
            sent_count = sync_generated_timetable_to_schedule()
        elif active_count:
            for se in ScheduleEntry.query.all():
                se.status = "confirmed"
            settings = get_or_create_settings()
            settings.is_timetable_published = True
            record_schedule_audit_log(
                "CONFIRM",
                schedule_id=None,
                before_dict={"status": "draft"},
                after_dict={"status": "confirmed", "count": active_count},
                summary=f"Confirmed and published {active_count} active schedule entries.",
            )
            db.session.commit()
            sent_count = active_count
        else:
            flash("No timetable entries are available to send.", "error")
            return redirect(redirect_target)

        if sent_count:
            flash(f"{sent_count} class sessions were confirmed and sent to the teacher, student, room, and group sections.", "success")
        else:
            flash("No scheduled sessions were available to send.", "error")
    except Exception as exc:
        db.session.rollback()
        flash(f"Could not send the timetable: {exc}", "error")
    return redirect(redirect_target)

@app.route("/admin/publish-timetable", methods=["POST"])
@role_required("admin")
def publish_timetable():
    settings = get_or_create_settings()
    settings.is_timetable_published = not settings.is_timetable_published
    if settings.is_timetable_published:
        for se in ScheduleEntry.query.all():
            se.status = "confirmed"
        record_schedule_audit_log(
            "CONFIRM",
            schedule_id=None,
            before_dict={"is_timetable_published": False},
            after_dict={"is_timetable_published": True},
            summary="Published and confirmed university timetable.",
        )
    db.session.commit()
    status = "published" if settings.is_timetable_published else "unpublished"
    if request.is_json:
        return jsonify({"success": True, "is_published": settings.is_timetable_published, "message": f"Timetable {status}."})
    flash(f"Timetable has been {status} successfully.", "success")
    return redirect(url_for("admin_generated_timetable"))

@app.route("/admin/settings")
@role_required("admin")
def admin_settings():
    ensure_default_timeslots()
    user = db.session.get(User, session["user_id"])
    uni = University.query.first()
    settings = get_or_create_settings()
    predefined_users = User.query.filter(User.email.in_(PREDEFINED_ROLE_EMAILS)).order_by(User.role, User.email).all()
    all_users = User.query.order_by(User.role.asc(), User.full_name.asc()).limit(250).all()
    deadline = get_availability_deadline()
    faculties = Faculty.query.order_by(Faculty.code.asc()).all()
    timeslots = Timeslot.query.order_by(Timeslot.start_time.asc(), Timeslot.end_time.asc()).all()
    return render_template(
        "admin_settings.html",
        user=user,
        university=uni,
        uni=uni,
        predefined_users=predefined_users,
        all_users=all_users,
        faculties=faculties,
        timeslots=timeslots,
        is_timetable_published=bool(settings.is_timetable_published),
        is_exam_published=bool(settings.is_exam_published),
        active_db_engine=db.engine.dialect.name.upper(),
        availability_deadline=deadline,
        availability_deadline_display=format_deadline_display(deadline),
        availability_deadline_input=format_deadline_input(deadline),
        is_deadline_expired=is_availability_deadline_expired(),
        default_password=DEFAULT_PASSWORD,
    )


@app.route("/admin/settings/publish", methods=["POST"])
@role_required("admin")
def update_publish_settings():
    settings = get_or_create_settings()
    target = safe_text(request.form.get("target")).lower()
    if target == "timetable":
        settings.is_timetable_published = not bool(settings.is_timetable_published)
        msg = f"Class timetable is now {'Published' if settings.is_timetable_published else 'Unpublished (Draft)'}."
    elif target == "exam":
        settings.is_exam_published = not bool(settings.is_exam_published)
        msg = f"Exam schedule is now {'Published' if settings.is_exam_published else 'Unpublished (Draft)'}."
    else:
        settings.is_timetable_published = str(request.form.get("is_timetable_published", "")).lower() in ("1", "true", "on", "yes")
        settings.is_exam_published = str(request.form.get("is_exam_published", "")).lower() in ("1", "true", "on", "yes")
        msg = "Publication visibility settings updated."
    db.session.commit()
    flash(msg, "success")
    return redirect(get_form_redirect_target("admin_settings"))


def _process_availability_deadline_update(data):
    settings = get_or_create_settings()
    action = str(data.get("action") or "save").strip().lower()
    raw_deadline = data.get("availability_deadline")

    if action == "clear" or raw_deadline in ("", None):
        settings.availability_deadline = None
        db.session.commit()
        msg = "Teacher availability deadline cleared. Teachers can now edit their availability."
        return True, 200, msg, {"success": True, "availability_deadline": None, "is_expired": False, "message": "Teacher availability deadline cleared."}

    parsed_dt = parse_deadline_datetime(raw_deadline)
    if not parsed_dt:
        err_msg = "Please provide a valid date and time for the teacher availability deadline."
        return False, 400, err_msg, {"success": False, "error": err_msg}

    settings.availability_deadline = parsed_dt
    db.session.commit()
    expired = is_availability_deadline_expired()
    msg = f"Teacher availability submission deadline updated to {format_deadline_display(parsed_dt)}."
    payload = {
        "success": True,
        "availability_deadline": format_deadline_display(parsed_dt),
        "availability_deadline_iso": format_deadline_input(parsed_dt),
        "is_expired": expired,
        "message": f"Teacher availability deadline set to {format_deadline_display(parsed_dt)}.",
    }
    return True, 200, msg, payload


@app.route("/admin/availability-deadline", methods=["POST"])
@app.route("/admin/settings/availability-deadline", methods=["POST"])
@role_required("admin")
def update_availability_deadline():
    data = request.form if request.form else (request.get_json(silent=True) or {})
    ok, _code, msg, _payload = _process_availability_deadline_update(data)
    flash(msg, "success" if ok else "error")
    return redirect(get_form_redirect_target("admin_settings"))


@app.route("/api/admin/availability-deadline", methods=["GET", "POST", "PUT"])
@app.route("/api/settings/availability-deadline", methods=["GET", "POST", "PUT"])
@role_required("admin")
def api_update_availability_deadline():
    if request.method == "GET":
        deadline = get_availability_deadline()
        return jsonify({
            "success": True,
            "availability_deadline": format_deadline_display(deadline) or None,
            "availability_deadline_iso": format_deadline_input(deadline) or None,
            "is_expired": is_availability_deadline_expired(),
        })
    data = request.get_json(silent=True) or request.form or {}
    _ok, code, _msg, payload = _process_availability_deadline_update(data)
    return jsonify(payload), code

@app.route("/admin/settings/update", methods=["POST"])
@role_required("admin")
def update_uni_settings():
    uni = get_default_university()
    uni.name = request.form.get("name", uni.name).strip() or uni.name
    uni.domain = request.form.get("domain", uni.domain).strip() or uni.domain
    uni.address = request.form.get("address", uni.address).strip() or uni.address
    if request.form.get("founded"):
        try:
            uni.founded = int(request.form.get("founded"))
        except ValueError:
            pass
    if "availability_deadline" in request.form:
        settings = get_or_create_settings()
        raw_dl = request.form.get("availability_deadline", "").strip()
        settings.availability_deadline = parse_deadline_datetime(raw_dl) if raw_dl else None
    session["university_name"] = uni.name
    db.session.commit()
    flash("University settings saved successfully.", "success")
    return redirect(url_for("admin_settings"))

@app.route("/admin/change-password", methods=["POST"])
@role_required("admin")
def admin_change_password():
    user = db.session.get(User, session["user_id"])
    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm_new_password = request.form.get("confirm_new_password") or request.form.get("confirm_password", "")

    if not check_password_hash(user.password_hash, current_password):
        flash("Current password is incorrect.", "error")
        return redirect(url_for("admin_settings"))
    if new_password != confirm_new_password:
        flash("New passwords do not match.", "error")
        return redirect(url_for("admin_settings"))

    ok, policy_err = validate_password_policy(new_password, user=user, disallow_current=True)
    if not ok:
        flash(policy_err, "error")
        return redirect(url_for("admin_settings"))

    user.password_hash = generate_password_hash(new_password)
    user.must_change_password = False
    db.session.commit()
    flash("Admin password updated successfully.", "success")
    return redirect(url_for("admin_settings"))

@app.route("/admin/reset-user-password", methods=["POST"])
@role_required("admin")
def admin_reset_user_password():
    """Resets any user's password to DEFAULT_PASSWORD or a policy-compliant custom password."""
    target_user_id = int(request.form.get("user_id", 0) or 0)
    custom_pw = (request.form.get("new_password") or "").strip()

    target = db.session.get(User, target_user_id)
    if not target:
        flash("User not found.", "error")
        return redirect(get_form_redirect_target("admin_settings"))

    if custom_pw:
        ok, policy_err = validate_password_policy(custom_pw, user=target, disallow_current=False)
        if not ok:
            flash(policy_err, "error")
            return redirect(get_form_redirect_target("admin_settings"))
        new_pw = custom_pw
    else:
        new_pw = DEFAULT_PASSWORD

    target.password_hash = generate_password_hash(new_pw)
    target.must_change_password = True
    PasswordResetToken.query.filter_by(user_id=target.id, used_at=None).delete()
    db.session.commit()
    flash(f"Password for {target.full_name} ({target.email}) has been reset to '{new_pw}'.", "success")
    return redirect(get_form_redirect_target("admin_settings"))

@app.route("/admin/reset-role-passwords", methods=["POST"])
@role_required("admin")
def admin_reset_role_passwords():
    """Resets all predefined role accounts (student, teacher, admin) or a selected role to 123456789."""
    scope = (request.form.get("scope") or "predefined").strip()
    default_hash = generate_password_hash(DEFAULT_PASSWORD)
    if scope == "all":
        targets = User.query.all()
    elif scope in ("student", "teacher", "admin"):
        targets = User.query.filter_by(role=scope).all()
    else:
        targets = User.query.filter(User.email.in_(PREDEFINED_ROLE_EMAILS)).all()

    for u in targets:
        u.password_hash = default_hash
        u.must_change_password = True
    db.session.commit()
    flash(f"Reset {len(targets)} account(s) ({scope}) to default password '{DEFAULT_PASSWORD}'.", "success")
    return redirect(get_form_redirect_target("admin_settings"))

@app.route("/admin/reset-db", methods=["POST"])
@role_required("admin")
def admin_reset_db():
    seed_database(force_reload_sql=True)
    session.clear()
    flash("Database reset cleanly from database/smart_timetable_postgres.sql!", "success")
    return redirect(url_for("login"))


# ─────────────── EXCEL TIMETABLE ENGINE & OPTIMIZER ───────────────
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

REQUIRED_EXCEL_SHEETS = [
    "Teachers", "TeacherAvailability", "Courses", "Rooms",
    "Groups", "TimeSlots", "Constraints"
]
REQUIRED_EXCEL_COLUMNS = {
    "Teachers": ["teacher_id", "teacher_name", "department", "email", "max_weekly_hours"],
    "TeacherAvailability": ["teacher_id", "day", "start_time", "end_time", "availability_status"],
    "Courses": ["course_id", "course_name", "teacher_id", "group_id", "course_type", "weekly_hours", "required_room_type"],
    "Rooms": ["room_id", "room_name", "room_type", "capacity"],
    "Groups": ["group_id", "group_name", "student_count", "department", "semester"],
    "TimeSlots": ["slot_id", "day", "start_time", "end_time"],
    "Constraints": ["constraint_name", "constraint_type", "priority", "value"],
}

def safe_upload_path(filename):
    safe_name = secure_filename(filename or "")
    if not safe_name or not allowed_file(safe_name):
        return None, None
    upload_root = os.path.abspath(app.config["UPLOAD_FOLDER"])
    path = os.path.abspath(os.path.join(upload_root, safe_name))
    if os.path.commonpath([upload_root, path]) != upload_root:
        return None, None
    return safe_name, path

def clean_cell(value):
    if EXCEL_AVAILABLE and pd.isna(value):
        return ""
    return str(value).strip()

def normalize_day(value):
    text = clean_cell(value)
    for day in WEEKDAYS + ["Saturday", "Sunday"]:
        if text.lower() == day.lower():
            return day
    return text

def parse_time_value(value):
    if EXCEL_AVAILABLE and pd.isna(value):
        return None
    if isinstance(value, (int, float)) and 0 <= float(value) < 1:
        return int(round(float(value) * 24 * 60))
    if hasattr(value, "hour") and hasattr(value, "minute"):
        return int(value.hour) * 60 + int(value.minute)
    text = clean_cell(value)
    if not text:
        return None
    for fmt in ("%H:%M", "%H:%M:%S"):
        try:
            parsed = datetime.strptime(text, fmt)
            return parsed.hour * 60 + parsed.minute
        except ValueError:
            continue
    return None

def format_time_minutes(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"

def parse_float(value, default=None):
    try:
        if EXCEL_AVAILABLE and pd.isna(value):
            return default
        return float(value)
    except (TypeError, ValueError):
        return default

def parse_bool(value):
    return clean_cell(value).lower() in {"true", "1", "yes", "y", "enabled", "available"}

def _normalize_excel_workbook(raw_sheets):
    """
    Normalizes both variants of the standard 7/10-sheet workbooks AND alternative
    university schemas ('Subjects', 'Lessons', 'TimeSettings', 'RoomAvailability',
    including PascalCase columns like TeacherCode, RoomCode, GroupCode, LessonCode)
    into the canonical column schema so all real-world files validate & optimize cleanly.
    """
    sheets = {k: v.copy() for k, v in raw_sheets.items()}
    for df in sheets.values():
        df.columns = [clean_cell(col) for col in df.columns]

    # Pre-build slot order -> (start_time, end_time) from TimeSettings if present
    slot_order_map = {}
    if "TimeSettings" in sheets and "TimeSlots" not in sheets:
        ts_df = sheets["TimeSettings"]
        ts_rows = []
        slot_idx = 1
        if "StartTime" in ts_df.columns or "LessonDurationMinutes" in ts_df.columns:
            first_row = ts_df.iloc[0] if len(ts_df) > 0 else {}
            base_min = parse_time_value(first_row.get("StartTime", "08:30")) or 510
            dur_min = int(parse_float(first_row.get("LessonDurationMinutes"), 80) or 80)
            brk_min = int(parse_float(first_row.get("BreakDurationMinutes"), 20) or 20)
            slots_per_day = int(parse_float(first_row.get("SlotsPerDay"), 6) or 6)
            active_days_raw = clean_cell(first_row.get("ActiveDays")) or "Monday,Tuesday,Wednesday,Thursday,Friday"
            active_days = [normalize_day(d.strip()) for d in active_days_raw.split(",") if d.strip()] or WEEKDAYS
            for order_i in range(1, slots_per_day + 1):
                s_min = base_min + (order_i - 1) * (dur_min + brk_min)
                e_min = s_min + dur_min
                slot_order_map[str(order_i)] = (format_time_minutes(s_min), format_time_minutes(e_min))
                slot_order_map[f"slot-{order_i}"] = (format_time_minutes(s_min), format_time_minutes(e_min))
            for d in active_days:
                for order_i in range(1, slots_per_day + 1):
                    st, et = slot_order_map[str(order_i)]
                    ts_rows.append({
                        "slot_id": f"S{slot_idx:03d}",
                        "day": d,
                        "start_time": st,
                        "end_time": et,
                    })
                    slot_idx += 1
        else:
            for _, r in ts_df.iterrows():
                st = clean_cell(r.get("start_time"))[:5] or "09:00"
                et = clean_cell(r.get("end_time"))[:5] or "10:20"
                p_val = clean_cell(r.get("period"))
                if p_val:
                    slot_order_map[p_val] = (st, et)
                day_val = clean_cell(r.get("day"))
                days_list = [normalize_day(day_val)] if day_val else WEEKDAYS
                for d in days_list:
                    ts_rows.append({
                        "slot_id": f"S{slot_idx:03d}",
                        "day": d,
                        "start_time": st,
                        "end_time": et,
                        "period": p_val,
                    })
                    slot_idx += 1
        sheets["TimeSlots"] = pd.DataFrame(ts_rows)

    # Convert 'Subjects' + 'Lessons' + 'TimeSettings' schema if present
    if "Lessons" in sheets and "Courses" not in sheets:
        subj_map = {}
        if "Subjects" in sheets:
            for _, r in sheets["Subjects"].iterrows():
                sid = clean_cell(r.get("subject_id") or r.get("SubjectCode"))
                subj_map[sid] = clean_cell(r.get("subject_name") or r.get("SubjectName")) or sid

        course_rows = []
        for idx, r in sheets["Lessons"].iterrows():
            lid = clean_cell(r.get("lesson_id") or r.get("LessonCode")) or f"C{idx+1:03d}"
            sid = clean_cell(r.get("subject_id") or r.get("SubjectCode")) or lid
            cname = subj_map.get(sid, sid)
            ltype = clean_cell(r.get("lesson_type") or r.get("LessonType")).lower() or "lecture"
            req_rt = clean_cell(r.get("required_room_type") or r.get("RequiredRoomType")).lower() or ltype
            is_lab = req_rt in ("lab", "computer_lab", "laboratory") or ltype in ("lab", "computer_lab", "laboratory")
            wk_hrs = parse_float(r.get("WeeklyHours") or r.get("weekly_hours"), None)
            if wk_hrs is not None:
                spw = max(1, int(round(wk_hrs / 2.0)))
            else:
                spw = max(1, int(parse_float(r.get("sessions_per_week"), 1) or 1))
                dur_slots = max(1, int(parse_float(r.get("duration_slots"), 1) or 1))
                wk_hrs = round(spw * dur_slots * 1.5, 1)
            course_rows.append({
                "course_id": lid,
                "course_name": cname,
                "teacher_id": clean_cell(r.get("teacher_id") or r.get("TeacherCode")),
                "group_id": clean_cell(r.get("group_id") or r.get("GroupCode")),
                "course_type": "lab" if is_lab else "lecture",
                "weekly_hours": wk_hrs,
                "sessions_per_week": spw,
                "required_room_type": "lab" if is_lab else "normal",
            })
        sheets["Courses"] = pd.DataFrame(course_rows)

        if "Constraints" not in sheets:
            sheets["Constraints"] = pd.DataFrame([
                {"constraint_name": "no_teacher_overlap", "constraint_type": "hard", "priority": "high", "value": "true"},
                {"constraint_name": "no_room_overlap", "constraint_type": "hard", "priority": "high", "value": "true"},
                {"constraint_name": "no_group_overlap", "constraint_type": "hard", "priority": "high", "value": "true"},
                {"constraint_name": "respect_teacher_availability", "constraint_type": "hard", "priority": "high", "value": "true"},
            ])

    # Column alias normalization on canonical sheets
    if "Teachers" in sheets:
        t_df = sheets["Teachers"]
        if "teacher_id" not in t_df.columns and "TeacherCode" in t_df.columns:
            t_df["teacher_id"] = t_df["TeacherCode"]
        if "teacher_name" not in t_df.columns:
            if "full_name" in t_df.columns:
                t_df["teacher_name"] = t_df["full_name"]
            elif "FullName" in t_df.columns:
                t_df["teacher_name"] = t_df["FullName"]
        if "max_weekly_hours" not in t_df.columns:
            if "MaxWeeklyHours" in t_df.columns:
                t_df["max_weekly_hours"] = t_df["MaxWeeklyHours"]
            elif "max_hours_per_week" in t_df.columns:
                t_df["max_weekly_hours"] = t_df["max_hours_per_week"]
            elif "max_daily_load" in t_df.columns:
                t_df["max_weekly_hours"] = t_df["max_daily_load"].apply(lambda x: (parse_float(x, 4) or 4) * 5)
            else:
                t_df["max_weekly_hours"] = 20
        if "department" not in t_df.columns:
            t_df["department"] = t_df.get("DepartmentCode", "General")
        if "email" not in t_df.columns:
            if "Email" in t_df.columns:
                t_df["email"] = t_df["Email"]
            else:
                t_df["email"] = [f"teacher{i+1}@karabakh.edu.az" for i in range(len(t_df))]

    if "TeacherAvailability" in sheets:
        ta_df = sheets["TeacherAvailability"]
        if "teacher_id" not in ta_df.columns and "TeacherCode" in ta_df.columns:
            ta_df["teacher_id"] = ta_df["TeacherCode"]
        if "day" not in ta_df.columns and "Day" in ta_df.columns:
            ta_df["day"] = ta_df["Day"]
        if "availability_status" not in ta_df.columns:
            if "available" in ta_df.columns:
                ta_df["availability_status"] = ta_df["available"].apply(
                    lambda v: "available" if parse_bool(v) else "unavailable"
                )
            elif "IsAvailable" in ta_df.columns:
                ta_df["availability_status"] = ta_df["IsAvailable"].apply(
                    lambda v: "available" if parse_bool(v) else "unavailable"
                )
            else:
                ta_df["availability_status"] = "available"
        if "start_time" not in ta_df.columns or "end_time" not in ta_df.columns:
            order_col = None
            for cand in ("period", "SlotOrder", "SlotId"):
                if cand in ta_df.columns:
                    order_col = cand
                    break
            if order_col:
                ta_df["start_time"] = [slot_order_map.get(clean_cell(p), ("08:30", "18:00"))[0] for p in ta_df[order_col]]
                ta_df["end_time"] = [slot_order_map.get(clean_cell(p), ("08:30", "18:00"))[1] for p in ta_df[order_col]]

    if "Courses" in sheets:
        c_df = sheets["Courses"]
        if "weekly_hours" not in c_df.columns and "hours_per_week" in c_df.columns:
            c_df["weekly_hours"] = c_df["hours_per_week"]
        if "required_room_type" in c_df.columns:
            c_df["required_room_type"] = c_df["required_room_type"].apply(
                lambda v: "lab" if clean_cell(v).lower() in ("lab", "computer_lab", "laboratory") else "normal"
            )

    if "Rooms" in sheets:
        r_df = sheets["Rooms"]
        if "room_id" not in r_df.columns and "RoomCode" in r_df.columns:
            r_df["room_id"] = r_df["RoomCode"]
        if "room_name" not in r_df.columns and "RoomCode" in r_df.columns:
            r_df["room_name"] = r_df["RoomCode"]
        if "capacity" not in r_df.columns and "Capacity" in r_df.columns:
            r_df["capacity"] = r_df["Capacity"]
        if "room_type" not in r_df.columns and "RoomType" in r_df.columns:
            r_df["room_type"] = r_df["RoomType"]
        if "room_type" in r_df.columns:
            r_df["room_type"] = r_df["room_type"].apply(
                lambda v: "lab" if clean_cell(v).lower() in ("lab", "computer_lab", "laboratory") else "normal"
            )

    if "Groups" in sheets:
        g_df = sheets["Groups"]
        if "group_id" not in g_df.columns and "GroupCode" in g_df.columns:
            g_df["group_id"] = g_df["GroupCode"]
        if "group_name" not in g_df.columns and "GroupCode" in g_df.columns:
            g_df["group_name"] = g_df["GroupCode"]
        if "student_count" not in g_df.columns and "StudentCount" in g_df.columns:
            g_df["student_count"] = g_df["StudentCount"]
        if "department" not in g_df.columns:
            g_df["department"] = g_df.get("faculty_or_program", g_df.get("FacultyCode", "General"))
        if "semester" not in g_df.columns:
            if "study_year" in g_df.columns:
                g_df["semester"] = g_df["study_year"].apply(lambda y: int(parse_float(y, 1) or 1) * 2)
            elif "CourseYear" in g_df.columns:
                g_df["semester"] = g_df["CourseYear"].apply(lambda y: int(parse_float(y, 1) or 1) * 2)
            else:
                g_df["semester"] = 2

    if "Constraints" in sheets:
        con_df = sheets["Constraints"]
        if "constraint_type" not in con_df.columns:
            con_df["constraint_type"] = "hard"
        if "priority" not in con_df.columns:
            con_df["priority"] = "high"

    return sheets

def read_excel_sheets(filepath):
    try:
        xl = pd.ExcelFile(filepath)
    except Exception as exc:
        message = str(exc)
        if "xlrd" in message.lower():
            raise ValueError("Could not read .xls file. Install xlrd support or upload the .xlsx template.") from exc
        raise ValueError("Could not read Excel file. Please upload a valid .xlsx or .xls workbook.") from exc

    raw_sheets = {sheet_name: xl.parse(sheet_name) for sheet_name in xl.sheet_names}
    normalized = _normalize_excel_workbook(raw_sheets)

    found_sheets = set(normalized.keys())
    sheets = {}
    errors = []

    for sheet_name in REQUIRED_EXCEL_SHEETS:
        if sheet_name not in found_sheets:
            errors.append(f"Excel file is missing the {sheet_name} sheet.")
            continue
        df = normalized[sheet_name]
        sheets[sheet_name] = df
        for column in REQUIRED_EXCEL_COLUMNS[sheet_name]:
            if column not in df.columns:
                errors.append(f"{sheet_name} sheet is missing {column} column.")

    # Preserve optional sheets (UniversityProfile, Students) for DB sync
    for opt_sheet in ("UniversityProfile", "Students"):
        if opt_sheet in normalized:
            sheets[opt_sheet] = normalized[opt_sheet]

    return sheets, errors

def get_available_windows(avail_df):
    windows = {}
    if avail_df is None:
        return windows
    for _, row in avail_df.iterrows():
        status = clean_cell(row.get("availability_status")).lower()
        if status and status not in ("available", "true", "1", "yes"):
            continue
        teacher_id = clean_cell(row.get("teacher_id"))
        day = normalize_day(row.get("day"))
        start = parse_time_value(row.get("start_time"))
        end = parse_time_value(row.get("end_time"))
        if teacher_id and day and start is not None and end is not None and start < end:
            windows.setdefault(teacher_id, {}).setdefault(day, []).append((start, end))
    return windows

def get_timeslots(slots_df):
    slots = []
    if slots_df is None:
        return slots
    seen = set()
    for _, row in slots_df.iterrows():
        day = normalize_day(row.get("day"))
        start = parse_time_value(row.get("start_time"))
        end = parse_time_value(row.get("end_time"))
        slot_id = clean_cell(row.get("slot_id"))
        if not day or start is None or end is None or start >= end:
            continue
        key = (day, start, end)
        if key in seen:
            continue
        seen.add(key)
        slots.append({
            "id": slot_id,
            "day": day,
            "start_min": start,
            "end_min": end,
            "start": format_time_minutes(start),
            "end": format_time_minutes(end),
            "duration_hours": (end - start) / 60,
        })
    day_order = {day: idx for idx, day in enumerate(WEEKDAYS + ["Saturday", "Sunday"])}
    slots.sort(key=lambda item: (day_order.get(item["day"], 99), item["start_min"], item["end_min"]))
    return slots

def validate_excel_data(sheets, schema_errors=None):
    errors = list(schema_errors or [])
    warnings = []

    summary = {
        "teachers": len(sheets["Teachers"]) if "Teachers" in sheets else 0,
        "rooms": len(sheets["Rooms"]) if "Rooms" in sheets else 0,
        "courses": len(sheets["Courses"]) if "Courses" in sheets else 0,
        "groups": len(sheets["Groups"]) if "Groups" in sheets else 0,
        "time_slots": len(sheets["TimeSlots"]) if "TimeSlots" in sheets else 0,
        "warnings": 0,
    }

    teachers_df = sheets.get("Teachers")
    courses_df = sheets.get("Courses")
    rooms_df = sheets.get("Rooms")
    groups_df = sheets.get("Groups")
    slots_df = sheets.get("TimeSlots")
    avail_df = sheets.get("TeacherAvailability")

    if teachers_df is not None and {"teacher_id", "teacher_name"}.issubset(teachers_df.columns):
        teacher_ids = set()
        for idx, row in teachers_df.iterrows():
            teacher_id = clean_cell(row.get("teacher_id"))
            if not teacher_id:
                errors.append(f"Teachers sheet row {idx + 2} is missing teacher_id.")
            elif teacher_id in teacher_ids:
                warnings.append(f"Duplicate teacher_id detected: {teacher_id}.")
            else:
                teacher_ids.add(teacher_id)
            if not clean_cell(row.get("teacher_name")):
                warnings.append(f"Teacher {teacher_id or 'row ' + str(idx + 2)} is missing teacher_name.")
    else:
        teacher_ids = set()

    if groups_df is not None and {"group_id", "student_count"}.issubset(groups_df.columns):
        group_ids = set()
        group_sizes = {}
        for idx, row in groups_df.iterrows():
            group_id = clean_cell(row.get("group_id"))
            size = parse_float(row.get("student_count"))
            if not group_id:
                errors.append(f"Groups sheet row {idx + 2} is missing group_id.")
                continue
            if group_id in group_ids:
                warnings.append(f"Duplicate group_id detected: {group_id}.")
            group_ids.add(group_id)
            if size is None or size <= 0:
                errors.append(f"Student count must be a number for group {group_id}.")
            else:
                group_sizes[group_id] = int(size)
    else:
        group_ids, group_sizes = set(), {}

    if rooms_df is not None and {"room_id", "room_name", "room_type", "capacity"}.issubset(rooms_df.columns):
        room_ids = set()
        room_records = []
        for idx, row in rooms_df.iterrows():
            room_id = clean_cell(row.get("room_id"))
            room_name = clean_cell(row.get("room_name")) or room_id or f"row {idx + 2}"
            capacity = parse_float(row.get("capacity"))
            room_type = clean_cell(row.get("room_type")).lower() or "normal"
            if not room_id:
                errors.append(f"Rooms sheet row {idx + 2} is missing room_id.")
            elif room_id in room_ids:
                warnings.append(f"Duplicate room_id detected: {room_id}.")
            else:
                room_ids.add(room_id)
            if capacity is None:
                errors.append(f"Room capacity must be a number. Check room {room_name}.")
            elif capacity <= 0:
                errors.append(f"Room capacity must be greater than zero. Check room {room_name}.")
            else:
                room_records.append({"id": room_id, "name": room_name, "type": room_type, "capacity": int(capacity)})
    else:
        room_records = []

    availability = get_available_windows(avail_df) if avail_df is not None else {}
    slots = get_timeslots(slots_df) if slots_df is not None else []

    if slots_df is not None and {"day", "start_time", "end_time"}.issubset(slots_df.columns):
        seen_slots = set()
        for idx, row in slots_df.iterrows():
            day = normalize_day(row.get("day"))
            start = parse_time_value(row.get("start_time"))
            end = parse_time_value(row.get("end_time"))
            if not day or start is None or end is None or start >= end:
                errors.append(f"TimeSlots sheet row {idx + 2} has an invalid time range.")
                continue
            if day not in WEEKDAYS:
                warnings.append(f"Time slot {clean_cell(row.get('slot_id')) or idx + 2} uses unsupported day {day}.")
            key = (day, start, end)
            if key in seen_slots:
                warnings.append(f"Duplicate time slot detected: {day} {format_time_minutes(start)}-{format_time_minutes(end)}.")
            seen_slots.add(key)

    if avail_df is not None and {"teacher_id", "day", "start_time", "end_time"}.issubset(avail_df.columns):
        for idx, row in avail_df.iterrows():
            teacher_id = clean_cell(row.get("teacher_id"))
            day = normalize_day(row.get("day"))
            start = parse_time_value(row.get("start_time"))
            end = parse_time_value(row.get("end_time"))
            if teacher_id and teacher_ids and teacher_id not in teacher_ids:
                errors.append(f"TeacherAvailability sheet uses teacher {teacher_id}, but it does not exist in Teachers sheet.")
            if not day or start is None or end is None or start >= end:
                errors.append(f"TeacherAvailability sheet row {idx + 2} has an invalid time range.")

    if courses_df is not None and {"course_id", "course_name", "teacher_id", "group_id", "course_type", "weekly_hours", "required_room_type"}.issubset(courses_df.columns):
        for idx, row in courses_df.iterrows():
            course_id = clean_cell(row.get("course_id")) or f"row {idx + 2}"
            teacher_id = clean_cell(row.get("teacher_id"))
            group_id = clean_cell(row.get("group_id"))
            course_type = clean_cell(row.get("course_type")).lower()
            required_room_type = clean_cell(row.get("required_room_type")).lower()
            weekly_hours = parse_float(row.get("weekly_hours"))

            if not clean_cell(row.get("course_name")):
                warnings.append(f"Course {course_id} is missing course_name.")
            if teacher_id and teacher_ids and teacher_id not in teacher_ids:
                errors.append(f"Teacher {teacher_id} is used in Courses sheet but does not exist in Teachers sheet.")
            if group_id and group_ids and group_id not in group_ids:
                errors.append(f"Group {group_id} is used in Courses sheet but does not exist in Groups sheet.")
            if not teacher_id:
                errors.append(f"Course {course_id} is missing teacher_id.")
            if not group_id:
                errors.append(f"Course {course_id} is missing group_id.")
            if weekly_hours is None:
                errors.append(f"Course {course_id} weekly_hours must be a number.")
            elif weekly_hours <= 0:
                errors.append(f"Course {course_id} weekly_hours must be greater than zero.")
            if teacher_id and teacher_id not in availability:
                warnings.append(f"Course {course_id} uses teacher {teacher_id}, but that teacher has no available time windows.")

            group_size = group_sizes.get(group_id, 0)
            needs_lab = required_room_type == "lab" or course_type == "lab"
            if room_records and group_size:
                if needs_lab:
                    subgroups = calculate_lab_subgroups(group_size)
                    for sg in subgroups:
                        compatible_labs = [
                            room for room in room_records
                            if room["type"] == "lab" and room["capacity"] >= sg["size"]
                        ]
                        if not compatible_labs:
                            warnings.append(
                                f"Insufficient laboratory room capacity for course {course_id} "
                                f"(group {group_id}, {sg['label']} size {sg['size']}): "
                                f"no lab room has capacity >= {sg['size']}. This subgroup will not be force-assigned to an undersized room."
                            )
                else:
                    compatible = [
                        room for room in room_records
                        if room["capacity"] >= group_size
                    ]
                    if not compatible:
                        warnings.append(f"Course {course_id} has no room with capacity >= {group_size} for group {group_id}.")

            if slots and teacher_id in availability:
                has_matching_slot = any(
                    any(window_start <= slot["start_min"] and slot["end_min"] <= window_end
                        for window_start, window_end in availability.get(teacher_id, {}).get(slot["day"], []))
                    for slot in slots
                )
                if not has_matching_slot:
                    warnings.append(f"Course {course_id} has no time slot inside teacher {teacher_id} availability.")

    summary["warnings"] = len(warnings)
    return {
        "summary": summary,
        "errors": sorted(set(errors)),
        "warnings": sorted(set(warnings)),
        "can_generate": len(errors) == 0,
    }

def intervals_overlap(start_a, end_a, start_b, end_b):
    return start_a < end_b and start_b < end_a

def resource_is_free(busy_map, resource_id, day, start_min, end_min):
    for booked_start, booked_end in busy_map.get((resource_id, day), []):
        if intervals_overlap(start_min, end_min, booked_start, booked_end):
            return False
    return True

def mark_resource_busy(busy_map, resource_id, day, start_min, end_min):
    busy_map.setdefault((resource_id, day), []).append((start_min, end_min))

def unmark_resource_busy(busy_map, resource_id, day, start_min, end_min):
    lst = busy_map.get((resource_id, day), [])
    if (start_min, end_min) in lst:
        lst.remove((start_min, end_min))

def group_subgroup_is_free(group_busy, group_id, subgroup_label, day, start_min, end_min):
    """
    Checks if a group (or a specific lab subgroup) is free during (day, start_min, end_min).
    - Whole-group session (subgroup_label is None) requires ALL, Subgroup 1, and Subgroup 2 to be free.
    - Subgroup 1 session requires ALL and Subgroup 1 to be free (Subgroup 2 can run in parallel).
    - Subgroup 2 session requires ALL and Subgroup 2 to be free (Subgroup 1 can run in parallel).
    """
    if not subgroup_label:
        check_keys = [(group_id, "ALL"), (group_id, "Subgroup 1"), (group_id, "Subgroup 2")]
    else:
        check_keys = [(group_id, "ALL"), (group_id, subgroup_label)]
    return all(resource_is_free(group_busy, k, day, start_min, end_min) for k in check_keys)

def mark_group_subgroup_busy(group_busy, group_id, subgroup_label, day, start_min, end_min):
    key = (group_id, subgroup_label or "ALL")
    mark_resource_busy(group_busy, key, day, start_min, end_min)

def unmark_group_subgroup_busy(group_busy, group_id, subgroup_label, day, start_min, end_min):
    key = (group_id, subgroup_label or "ALL")
    unmark_resource_busy(group_busy, key, day, start_min, end_min)

def teacher_is_available(availability, teacher_id, day, start_min, end_min):
    if teacher_id not in availability:
        return True
    return any(
        window_start <= start_min and end_min <= window_end
        for window_start, window_end in availability.get(teacher_id, {}).get(day, [])
    )

def load_generation_input(sheets):
    teachers_df = sheets["Teachers"]
    rooms_df = sheets["Rooms"]
    groups_df = sheets["Groups"]
    courses_df = sheets["Courses"]
    avail_df = sheets["TeacherAvailability"]
    slots_df = sheets["TimeSlots"]
    constraints_df = sheets.get("Constraints")

    teachers = {}
    for _, row in teachers_df.iterrows():
        teacher_id = clean_cell(row.get("teacher_id"))
        if not teacher_id:
            continue
        max_hours = parse_float(row.get("max_weekly_hours"), default=999)
        teachers[teacher_id] = {
            "id": teacher_id,
            "name": clean_cell(row.get("teacher_name")) or teacher_id,
            "max_weekly_hours": max_hours if max_hours and max_hours > 0 else 999,
        }

    rooms = []
    for _, row in rooms_df.iterrows():
        capacity = parse_float(row.get("capacity"))
        if capacity is None:
            continue
        rooms.append({
            "id": clean_cell(row.get("room_id")),
            "name": clean_cell(row.get("room_name")) or clean_cell(row.get("room_id")),
            "type": clean_cell(row.get("room_type")).lower() or "normal",
            "capacity": int(capacity),
        })
    rooms.sort(key=lambda r: (r["capacity"], r["id"]))

    groups = {}
    for _, row in groups_df.iterrows():
        group_id = clean_cell(row.get("group_id"))
        size = parse_float(row.get("student_count"), default=0)
        if group_id:
            groups[group_id] = {
                "id": group_id,
                "name": clean_cell(row.get("group_name")) or group_id,
                "size": int(size or 0),
            }

    constraints = {}
    if constraints_df is not None and {"constraint_name", "value"}.issubset(constraints_df.columns):
        for _, row in constraints_df.iterrows():
            name = clean_cell(row.get("constraint_name"))
            if name:
                constraints[name] = parse_bool(row.get("value"))

    availability = get_available_windows(avail_df)
    slots = get_timeslots(slots_df)
    average_slot_hours = sum(slot["duration_hours"] for slot in slots) / len(slots) if slots else 1.5

    sessions = []
    for _, row in courses_df.iterrows():
        course_id = clean_cell(row.get("course_id"))
        teacher_id = clean_cell(row.get("teacher_id"))
        second_teacher_id = clean_cell(
            row.get("lab_teacher_id") or row.get("second_teacher_id") or row.get("assistant_teacher_id") or ""
        )
        group_id = clean_cell(row.get("group_id"))
        course_type = clean_cell(row.get("course_type")).lower() or "lecture"
        required_room_type = clean_cell(row.get("required_room_type")).lower() or ("lab" if course_type == "lab" else "normal")
        needs_lab = required_room_type == "lab" or course_type == "lab"
        weekly_hours = parse_float(row.get("weekly_hours"), default=0) or 0
        credits_val = int(parse_float(row.get("credits"), default=6) or 6)
        explicit_spw = parse_float(row.get("sessions_per_week"), default=None)
        if explicit_spw and explicit_spw > 0:
            session_count = int(explicit_spw)
        else:
            session_count = max(1, int(math.ceil(weekly_hours / average_slot_hours))) if average_slot_hours > 0 else 1

        teacher = teachers.get(teacher_id, {"name": teacher_id, "max_weekly_hours": 999})
        second_teacher = teachers.get(second_teacher_id, teacher) if second_teacher_id else teacher
        group = groups.get(group_id, {"name": group_id, "size": 0})
        explicit_sg = clean_cell(row.get("subgroup"))

        for session_index in range(1, session_count + 1):
            if needs_lab:
                subgroups = calculate_lab_subgroups(group["size"])
                if explicit_sg:
                    sg_idx = 2 if "2" in explicit_sg else 1
                    subgroups = [subgroups[sg_idx - 1]]
                for sg in subgroups:
                    sg_tid = (second_teacher_id or teacher_id) if sg["index"] == 2 else teacher_id
                    sg_tname = second_teacher["name"] if sg["index"] == 2 else teacher["name"]
                    sessions.append({
                        "course_id": course_id,
                        "course_name": clean_cell(row.get("course_name")) or course_id,
                        "credits": credits_val,
                        "teacher_id": sg_tid,
                        "teacher_name": sg_tname,
                        "group_id": group_id,
                        "group_name": group["name"],
                        "group_size": group["size"],
                        "subgroup": sg["label"],
                        "subgroup_index": sg["index"],
                        "subgroup_size": sg["size"],
                        "required_capacity": sg["size"],
                        "course_type": "lab",
                        "required_room_type": "lab",
                        "weekly_hours": weekly_hours,
                        "session_index": session_index,
                        "session_count": session_count,
                    })
            else:
                sessions.append({
                    "course_id": course_id,
                    "course_name": clean_cell(row.get("course_name")) or course_id,
                    "credits": credits_val,
                    "teacher_id": teacher_id,
                    "teacher_name": teacher["name"],
                    "group_id": group_id,
                    "group_name": group["name"],
                    "group_size": group["size"],
                    "subgroup": None,
                    "subgroup_index": None,
                    "subgroup_size": None,
                    "required_capacity": group["size"],
                    "course_type": course_type,
                    "required_room_type": required_room_type,
                    "weekly_hours": weekly_hours,
                    "session_index": session_index,
                    "session_count": session_count,
                })

    return teachers, rooms, groups, availability, slots, constraints, sessions

def explain_unresolved_session(session_item, rooms, availability, slots, teacher_busy, group_busy, room_busy):
    needs_lab = session_item["required_room_type"] == "lab" or session_item["course_type"] == "lab"
    req_cap = session_item.get("required_capacity") or session_item.get("subgroup_size") or session_item["group_size"]
    sg_label = session_item.get("subgroup")
    target_desc = f"{session_item['group_name']} ({sg_label}, {req_cap} students)" if sg_label else f"{session_item['group_name']} ({req_cap} students)"

    if needs_lab:
        qualifying_labs = [room for room in rooms if room["type"] == "lab" and room["capacity"] >= req_cap]
        if not qualifying_labs:
            max_lab = max((r["capacity"] for r in rooms if r["type"] == "lab"), default=0)
            return (
                f"Insufficient laboratory room capacity for {target_desc}: "
                f"requires a laboratory room with capacity >= {req_cap} (largest available lab room capacity is {max_lab})."
            )
    else:
        capacity_rooms = [room for room in rooms if room["capacity"] >= req_cap]
        if not capacity_rooms:
            return f"No room has enough capacity (>= {req_cap}) for {target_desc}."

    if not any(teacher_is_available(availability, session_item["teacher_id"], slot["day"], slot["start_min"], slot["end_min"]) for slot in slots):
        return "No time slot falls inside this teacher's availability window."
    if all(not resource_is_free(teacher_busy, session_item["teacher_id"], slot["day"], slot["start_min"], slot["end_min"]) for slot in slots):
        return "The assigned teacher is already booked in every compatible time slot."
    if all(not group_subgroup_is_free(group_busy, session_item["group_id"], sg_label, slot["day"], slot["start_min"], slot["end_min"]) for slot in slots):
        return f"Student group {target_desc} is already booked in every compatible time slot."
    return "No valid combination satisfies teacher, group, room, availability, and strict lab capacity constraints."

def generate_optimized_timetable(sheets):
    """
    Production Timetable Solver with:
    - 2-Subgroup Laboratory Splitting (Subgroup 1 = ceil(N/2), Subgroup 2 = floor(N/2))
    - Strict Hard Constraint on Lab Capacity: lab subgroups are ONLY assigned to lab rooms
      with room["capacity"] >= subgroup_size (never force-assigned to undersized rooms)
    - Subgroup-aware conflict management allowing parallel placement across two qualifying lab rooms
      when separate instructors are available, or separate time slots when taught by the same instructor.
    """
    teachers, rooms, groups, availability, slots, constraints, sessions = load_generation_input(sheets)
    if not slots:
        return [], [
            {"course_id": "TimeSlots", "course_name": "TimeSlots", "reason": "No valid time slots were found."}
        ], 0

    def candidate_rooms(session_item):
        needs_lab = session_item["required_room_type"] == "lab" or session_item["course_type"] == "lab"
        req_cap = session_item.get("required_capacity") or session_item.get("subgroup_size") or session_item["group_size"]
        if needs_lab:
            # STRICT HARD CONSTRAINT: only lab rooms with capacity >= subgroup_size
            return [room for room in rooms if room["type"] == "lab" and room["capacity"] >= req_cap]
        fitting = [room for room in rooms if room["capacity"] >= req_cap]
        preferred = [room for room in fitting if room["type"] == "normal"]
        if preferred:
            return preferred
        return fitting

    teacher_avail_slot_count = {}
    for tid in teachers:
        teacher_avail_slot_count[tid] = sum(
            1 for slot in slots
            if teacher_is_available(availability, tid, slot["day"], slot["start_min"], slot["end_min"])
        )

    teacher_session_load = {}
    group_session_load = {}
    for s in sessions:
        teacher_session_load[s["teacher_id"]] = teacher_session_load.get(s["teacher_id"], 0) + 1
        group_session_load[s["group_id"]] = group_session_load.get(s["group_id"], 0) + 1
        s["_cand_rooms"] = candidate_rooms(s)

    sessions.sort(key=lambda item: (
        0 if (item["required_room_type"] == "lab" or item["course_type"] == "lab") else 1,
        len(item["_cand_rooms"]) * max(1, teacher_avail_slot_count.get(item["teacher_id"], len(slots))),
        -teacher_session_load.get(item["teacher_id"], 0),
        -group_session_load.get(item["group_id"], 0),
        -(item.get("required_capacity") or item["group_size"]),
        item["course_id"],
        item.get("subgroup_index") or 0,
    ))

    teacher_busy, room_busy, group_busy = {}, {}, {}
    teacher_hours, teacher_day_count = {}, {}
    group_day_count, course_day_count = {}, {}
    sibling_lab_slot = {}
    placed_records = []
    unplaced_sessions = []

    def group_gap_score(group_id, day, start_min, end_min):
        existing = (
            group_busy.get(((group_id, "ALL"), day), [])
            + group_busy.get(((group_id, "Subgroup 1"), day), [])
            + group_busy.get(((group_id, "Subgroup 2"), day), [])
        )
        if not existing:
            return 6
        nearest_gap = min(
            min(abs(start_min - booked_end), abs(booked_start - end_min))
            for booked_start, booked_end in existing
        )
        if nearest_gap <= 30:
            return 10
        if nearest_gap <= 120:
            return 3
        return -6

    def evaluate_candidates(session_item, relax_weekly_hours=False):
        candidates = []
        teacher_id = session_item["teacher_id"]
        group_id = session_item["group_id"]
        sg_label = session_item.get("subgroup")
        req_cap = session_item.get("required_capacity") or session_item.get("subgroup_size") or session_item["group_size"]
        teacher = teachers.get(teacher_id, {"max_weekly_hours": 999})
        rooms_for_session = session_item["_cand_rooms"]
        if not rooms_for_session:
            return []

        sib_key = (session_item["course_id"], group_id, session_item.get("session_index", 1))
        sib_slot = sibling_lab_slot.get(sib_key)

        for slot in slots:
            day = slot["day"]
            start_min = slot["start_min"]
            end_min = slot["end_min"]
            duration = slot["duration_hours"]
            if constraints.get("respect_teacher_availability", True) and not teacher_is_available(availability, teacher_id, day, start_min, end_min):
                continue
            if not resource_is_free(teacher_busy, teacher_id, day, start_min, end_min):
                continue
            if not group_subgroup_is_free(group_busy, group_id, sg_label, day, start_min, end_min):
                continue
            projected_teacher_hours = teacher_hours.get(teacher_id, 0) + duration
            if not relax_weekly_hours and projected_teacher_hours > teacher.get("max_weekly_hours", 999) + 0.01:
                continue

            for room in rooms_for_session:
                if not resource_is_free(room_busy, room["id"], day, start_min, end_min):
                    continue
                score = 100.0
                if constraints.get("balance_daily_workload", True):
                    score -= group_day_count.get((group_id, day), 0) * 14
                    score -= teacher_day_count.get((teacher_id, day), 0) * 7
                if constraints.get("avoid_late_classes", True):
                    if start_min < 12 * 60:
                        score += 12
                    elif start_min < 15 * 60:
                        score += 6
                    else:
                        score -= 12
                score += group_gap_score(group_id, day, start_min, end_min)
                if course_day_count.get((session_item["course_id"], group_id, sg_label, day), 0):
                    score -= 18
                if sg_label and sib_slot == (day, start_min, end_min):
                    score += 22  # Prefer parallel placement when separate teachers are available
                room_waste = max(0, room["capacity"] - req_cap)
                score -= min(room_waste, 40) * 0.15
                if (session_item["required_room_type"] == "normal" and room["type"] == "normal") or (session_item["required_room_type"] == "lab" and room["type"] == "lab"):
                    score += 5
                score -= teacher_hours.get(teacher_id, 0) * 0.4
                candidates.append((score, slot, room))
                break  # rooms_for_session is sorted by best capacity fit
        return candidates

    def commit_record(rec):
        s_item = rec["session"]
        slot = rec["slot"]
        room = rec["room"]
        tid = s_item["teacher_id"]
        gid = s_item["group_id"]
        sg_label = s_item.get("subgroup")
        day = slot["day"]
        s_min, e_min, dur = slot["start_min"], slot["end_min"], slot["duration_hours"]

        mark_resource_busy(teacher_busy, tid, day, s_min, e_min)
        mark_resource_busy(room_busy, room["id"], day, s_min, e_min)
        mark_group_subgroup_busy(group_busy, gid, sg_label, day, s_min, e_min)
        teacher_hours[tid] = teacher_hours.get(tid, 0) + dur
        teacher_day_count[(tid, day)] = teacher_day_count.get((tid, day), 0) + 1
        group_day_count[(gid, day)] = group_day_count.get((gid, day), 0) + 1
        course_day_count[(s_item["course_id"], gid, sg_label, day)] = course_day_count.get((s_item["course_id"], gid, sg_label, day), 0) + 1
        if sg_label:
            sib_key = (s_item["course_id"], gid, s_item.get("session_index", 1))
            if sib_key not in sibling_lab_slot:
                sibling_lab_slot[sib_key] = (day, s_min, e_min)

    def uncommit_record(rec):
        s_item = rec["session"]
        slot = rec["slot"]
        room = rec["room"]
        tid = s_item["teacher_id"]
        gid = s_item["group_id"]
        sg_label = s_item.get("subgroup")
        day = slot["day"]
        s_min, e_min, dur = slot["start_min"], slot["end_min"], slot["duration_hours"]

        unmark_resource_busy(teacher_busy, tid, day, s_min, e_min)
        unmark_resource_busy(room_busy, room["id"], day, s_min, e_min)
        unmark_group_subgroup_busy(group_busy, gid, sg_label, day, s_min, e_min)
        teacher_hours[tid] = max(0.0, teacher_hours.get(tid, 0) - dur)
        teacher_day_count[(tid, day)] = max(0, teacher_day_count.get((tid, day), 1) - 1)
        group_day_count[(gid, day)] = max(0, group_day_count.get((gid, day), 1) - 1)
        course_day_count[(s_item["course_id"], gid, sg_label, day)] = max(0, course_day_count.get((s_item["course_id"], gid, sg_label, day), 1) - 1)

    # Phase 1: Primary MRV + Soft-Score Assignment
    for session_item in sessions:
        candidates = evaluate_candidates(session_item, relax_weekly_hours=False)
        if not candidates:
            unplaced_sessions.append(session_item)
            continue

        candidates.sort(key=lambda item: (
            -item[0],
            WEEKDAYS.index(item[1]["day"]) if item[1]["day"] in WEEKDAYS else 99,
            item[1]["start_min"],
            item[2]["capacity"],
            item[2]["id"],
        ))
        best_score, slot, room = candidates[0]
        rec = {"session": session_item, "slot": slot, "room": room, "score": best_score}
        commit_record(rec)
        placed_records.append(rec)

    # Phase 2: 1-Step Eviction & Reassignment Repair Pass for any unplaced sessions
    still_unplaced = []
    for session_item in unplaced_sessions:
        repaired = False
        tid = session_item["teacher_id"]
        gid = session_item["group_id"]
        sg_label = session_item.get("subgroup")
        rooms_for_session = session_item["_cand_rooms"]

        for slot in slots:
            day = slot["day"]
            s_min, e_min = slot["start_min"], slot["end_min"]
            if constraints.get("respect_teacher_availability", True) and not teacher_is_available(availability, tid, day, s_min, e_min):
                continue

            for room in rooms_for_session:
                blockers = [
                    rec for rec in placed_records
                    if rec["slot"]["day"] == day
                    and intervals_overlap(s_min, e_min, rec["slot"]["start_min"], rec["slot"]["end_min"])
                    and (
                        rec["session"]["teacher_id"] == tid
                        or rec["room"]["id"] == room["id"]
                        or (
                            rec["session"]["group_id"] == gid
                            and (not sg_label or not rec["session"].get("subgroup") or rec["session"].get("subgroup") == sg_label)
                        )
                    )
                ]
                if len(blockers) == 1:
                    blk = blockers[0]
                    orig_slot, orig_room, orig_score = blk["slot"], blk["room"], blk["score"]
                    uncommit_record(blk)

                    new_cands = evaluate_candidates(session_item, relax_weekly_hours=True)
                    if new_cands:
                        new_cands.sort(key=lambda x: -x[0])
                        new_score, chosen_slot, chosen_room = new_cands[0]
                        new_rec = {"session": session_item, "slot": chosen_slot, "room": chosen_room, "score": new_score}
                        commit_record(new_rec)

                        alt_cands = evaluate_candidates(blk["session"], relax_weekly_hours=True)
                        if alt_cands:
                            alt_cands.sort(key=lambda x: -x[0])
                            alt_score, alt_slot, alt_room = alt_cands[0]
                            blk["slot"], blk["room"], blk["score"] = alt_slot, alt_room, alt_score
                            commit_record(blk)
                            placed_records.append(new_rec)
                            repaired = True
                            break
                        else:
                            uncommit_record(new_rec)

                    blk["slot"], blk["room"], blk["score"] = orig_slot, orig_room, orig_score
                    commit_record(blk)
            if repaired:
                break

        if not repaired:
            still_unplaced.append(session_item)

    # Build final sorted timetable & conflict list
    day_order = {d: i for i, d in enumerate(WEEKDAYS + ["Saturday", "Sunday"])}
    placed_records.sort(key=lambda r: (
        day_order.get(r["slot"]["day"], 99),
        r["slot"]["start_min"],
        r["session"]["group_name"],
        r["session"].get("subgroup_index") or 0,
    ))

    timetable = []
    score_total = 0.0
    for rec in placed_records:
        s_item = rec["session"]
        slot = rec["slot"]
        room = rec["room"]
        score_total += max(0.0, min(120.0, rec["score"]))
        timetable.append({
            "day": slot["day"],
            "start_time": slot["start"],
            "end_time": slot["end"],
            "course_id": s_item["course_id"],
            "course_name": s_item["course_name"],
            "credits": s_item.get("credits"),
            "teacher_name": s_item["teacher_name"],
            "room_name": room["name"],
            "group_name": s_item["group_name"],
            "subgroup": s_item.get("subgroup"),
            "subgroup_size": s_item.get("subgroup_size"),
            "course_type": s_item["course_type"],
            "status": "scheduled",
        })

    conflicts = []
    for s_item in still_unplaced:
        sg_label = s_item.get("subgroup")
        conflicts.append({
            "course_id": s_item["course_id"],
            "course_name": f"{s_item['course_name']} ({s_item['group_name']} - {sg_label})" if sg_label else f"{s_item['course_name']} ({s_item['group_name']})",
            "group_name": s_item["group_name"],
            "subgroup": sg_label,
            "subgroup_size": s_item.get("subgroup_size"),
            "reason": explain_unresolved_session(s_item, rooms, availability, slots, teacher_busy, group_busy, room_busy),
        })

    scheduled = len(timetable)
    total = len(sessions)
    completion_score = (scheduled / total) * 85 if total else 0
    placement_score = ((score_total / scheduled) / 120) * 15 if scheduled else 0
    optimization_score = round(min(100, completion_score + placement_score), 1)
    return timetable, conflicts, optimization_score


@app.route("/admin/download-template")
@app.route("/admin/download-sample-excel")
@role_required("admin")
def download_template():
    if not EXCEL_AVAILABLE:
        flash("pandas/openpyxl not installed.", "error")
        return redirect(url_for("timetable_builder"))
    wb = openpyxl.Workbook()
    hdr_fill = PatternFill("solid", fgColor="0F8F5F")
    hdr_font = Font(bold=True, color="FFFFFF")
    def make_sheet(wb, name, headers, rows, first=False):
        ws = wb.active if first else wb.create_sheet(name)
        if first: ws.title = name
        ws.append(headers)
        for cell in ws[1]:
            cell.fill = hdr_fill; cell.font = hdr_font
            cell.alignment = Alignment(horizontal="center")
        for row in rows: ws.append(row)
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = max(len(str(c.value or "")) for c in col) + 4
    make_sheet(wb, "Teachers",
        ["teacher_id","teacher_name","department","email","max_weekly_hours"],
        [["T001","Nigar Alishzada","Computer Science","nigar@karabakh.edu.az",16],
         ["T002","Elvin Karimov","Mathematics","elvin@karabakh.edu.az",14],
         ["T003","Rauf Mammadov","Computer Science","rauf@karabakh.edu.az",18]], first=True)
    make_sheet(wb, "TeacherAvailability",
        ["teacher_id","day","start_time","end_time","availability_status"],
        [["T001","Monday","09:00","17:00","available"],
         ["T001","Tuesday","09:00","17:00","available"],
         ["T001","Wednesday","09:00","17:00","available"],
         ["T001","Thursday","09:00","17:00","available"],
         ["T001","Friday","09:00","15:00","available"],
         ["T002","Monday","09:00","15:00","available"],
         ["T002","Tuesday","10:00","16:00","available"],
         ["T002","Wednesday","09:00","17:00","available"],
         ["T002","Thursday","09:00","17:00","available"],
         ["T003","Monday","09:00","17:00","available"],
         ["T003","Tuesday","09:00","17:00","available"],
         ["T003","Wednesday","09:00","15:00","available"],
         ["T003","Friday","09:00","17:00","available"]])
    make_sheet(wb, "Courses",
        ["course_id","course_name","teacher_id","group_id","course_type","weekly_hours","required_room_type"],
        [["C001","Web Engineering","T001","G001","lecture",3,"normal"],
         ["C002","Artificial Intelligence","T001","G001","lecture",4,"normal"],
         ["C003","Discrete Mathematics","T002","G002","lecture",3,"normal"],
         ["C004","Computer Graphics","T003","G001","lab",2,"lab"],
         ["C005","Data Analysis","T003","G002","lab",2,"lab"],
         ["C006","Database Systems","T002","G003","lecture",3,"normal"],
         ["C007","Probability & Statistics","T002","G003","lecture",3,"normal"],
         ["C008","Network Programming","T001","G002","lecture",2,"normal"]])
    make_sheet(wb, "Rooms",
        ["room_id","room_name","room_type","capacity"],
        [["R001","A-101","normal",40],["R002","A-204","normal",35],
         ["R003","B-118","normal",30],["R004","C-301","normal",50],
         ["R005","Lab-1","lab",32],["R006","Lab-2","lab",30],["R007","Lab-3","lab",28]])
    make_sheet(wb, "Groups",
        ["group_id","group_name","student_count","department","semester"],
        [["G001","KOM24A",28,"Computer Science",4],
         ["G002","KOM24B",26,"Computer Science",4],
         ["G003","KOM25A",30,"Computer Science",2]])
    make_sheet(wb, "TimeSlots",
        ["slot_id","day","start_time","end_time"],
        [["S001","Monday","09:00","10:30"],["S002","Monday","10:40","12:10"],
         ["S003","Monday","13:00","14:30"],["S004","Monday","14:40","16:10"],
         ["S005","Tuesday","09:00","10:30"],["S006","Tuesday","10:40","12:10"],
         ["S007","Tuesday","13:00","14:30"],["S008","Tuesday","14:40","16:10"],
         ["S009","Wednesday","09:00","10:30"],["S010","Wednesday","10:40","12:10"],
         ["S011","Wednesday","13:00","14:30"],["S012","Wednesday","14:40","16:10"],
         ["S013","Thursday","09:00","10:30"],["S014","Thursday","10:40","12:10"],
         ["S015","Thursday","13:00","14:30"],["S016","Thursday","14:40","16:10"],
         ["S017","Friday","09:00","10:30"],["S018","Friday","10:40","12:10"],
         ["S019","Friday","13:00","14:30"]])
    make_sheet(wb, "Constraints",
        ["constraint_name","constraint_type","priority","value"],
        [["no_teacher_overlap","hard","high","true"],
         ["no_room_overlap","hard","high","true"],
         ["no_group_overlap","hard","high","true"],
         ["match_room_type","hard","high","true"],
         ["respect_teacher_availability","hard","high","true"],
         ["balance_daily_workload","soft","medium","true"],
         ["avoid_late_classes","soft","low","true"]])
    buf = io.BytesIO()
    wb.save(buf); buf.seek(0)
    return send_file(buf, as_attachment=True,
                     download_name="smart_timetable_template.xlsx",
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

@app.route("/admin/upload-excel", methods=["POST"])
@role_required("admin")
def upload_excel():
    if not EXCEL_AVAILABLE:
        return jsonify({"success": False, "error": "Excel libraries not installed. Run: pip install pandas openpyxl"})
    if 'file' not in request.files:
        return jsonify({"success": False, "error": "No file provided."})
    f = request.files['file']
    if f.filename == '':
        return jsonify({"success": False, "error": "No file selected."})
    if not allowed_file(f.filename):
        return jsonify({"success": False, "error": "Only .xlsx and .xls files are allowed."})
    original = secure_filename(f.filename)
    if not original:
        return jsonify({"success": False, "error": "Invalid file name."})
    name_root, ext = os.path.splitext(original)
    filename = f"{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}_{name_root}{ext}"
    filename, filepath = safe_upload_path(filename)
    if not filepath:
        return jsonify({"success": False, "error": "Invalid upload path."})
    f.save(filepath)
    clear_generated_timetable()
    rec = UploadedTimetableFile(filename=filename, uploaded_by=session["user_id"], analysis_status="uploaded")
    db.session.add(rec)
    db.session.commit()
    return jsonify({
        "success": True,
        "filename": filename,
        "upload_id": rec.id,
        "message": "New Excel file uploaded. Previous generated draft was cleared.",
    })

@app.route("/admin/analyze-excel", methods=["POST"])
@role_required("admin")
def analyze_excel():
    if not EXCEL_AVAILABLE:
        return jsonify({"success": False, "error": "Excel libraries not installed."})
    data = request.get_json() or {}
    filename = data.get("filename", "")
    filename, filepath = safe_upload_path(filename)
    if not filename or not filepath:
        return jsonify({"success": False, "error": "Invalid filename."})
    if not os.path.exists(filepath):
        return jsonify({"success": False, "error": "File not found on server."})
    clear_generated_timetable()
    db.session.commit()
    try:
        sheets, schema_errors = read_excel_sheets(filepath)
        result = validate_excel_data(sheets, schema_errors)
        UploadedTimetableFile.query.filter_by(filename=filename).update({"analysis_status": "analyzed" if result["can_generate"] else "issues"})
        db.session.commit()
        return jsonify({
            "success": True,
            "summary": result["summary"],
            "errors": result["errors"],
            "warnings": result["warnings"],
            "can_generate": result["can_generate"],
        })
    except ValueError as e:
        db.session.rollback()
        UploadedTimetableFile.query.filter_by(filename=filename).update({"analysis_status": "issues"})
        db.session.commit()
        return jsonify({"success": False, "error": str(e)})
    except Exception:
        db.session.rollback()
        UploadedTimetableFile.query.filter_by(filename=filename).update({"analysis_status": "issues"})
        db.session.commit()
        return jsonify({"success": False, "error": "Could not read Excel file. Please check the workbook format and required sheets."})

@app.route("/admin/generate-from-excel", methods=["POST"])
@role_required("admin")
def generate_from_excel():
    if not EXCEL_AVAILABLE:
        return jsonify({"success": False, "error": "Excel libraries not installed."})
    data = request.get_json() or {}
    filename = data.get("filename", "")
    filename, filepath = safe_upload_path(filename)
    if not filename or not filepath:
        return jsonify({"success": False, "error": "Invalid filename."})
    if not os.path.exists(filepath):
        return jsonify({"success": False, "error": "File not found."})
    clear_generated_timetable()
    db.session.commit()
    try:
        sheets, schema_errors = read_excel_sheets(filepath)
        validation = validate_excel_data(sheets, schema_errors)
        if not validation["can_generate"]:
            UploadedTimetableFile.query.filter_by(filename=filename).update({"analysis_status": "issues"})
            db.session.commit()
            return jsonify({
                "success": False,
                "error": "Excel validation failed. Fix the listed issues before generating.",
                "errors": validation["errors"],
                "warnings": validation["warnings"],
            })

        timetable, conflicts, optimization_score = generate_optimized_timetable(sheets)
        for entry in timetable:
            db.session.add(GeneratedTimetable(**entry))
        UploadedTimetableFile.query.filter_by(filename=filename).update({"analysis_status": "generated"})
        settings = get_or_create_settings()
        settings.is_timetable_published = False
        db.session.commit()

        total = len(timetable) + len(conflicts)
        scheduled = len(timetable)
        return jsonify({
            "success": True,
            "summary": {
                "total_sessions": total,
                "scheduled_sessions": scheduled,
                "unresolved_sessions": len(conflicts),
                "conflict_count": len(conflicts),
                "optimization_score": optimization_score,
            },
            "timetable": timetable,
            "conflicts": conflicts,
            "warnings": validation["warnings"],
        })
    except ValueError as e:
        db.session.rollback()
        UploadedTimetableFile.query.filter_by(filename=filename).update({"analysis_status": "issues"})
        db.session.commit()
        return jsonify({"success": False, "error": str(e)})
    except Exception:
        db.session.rollback()
        UploadedTimetableFile.query.filter_by(filename=filename).update({"analysis_status": "issues"})
        db.session.commit()
        return jsonify({"success": False, "error": "Generation failed. Please verify the Excel data and try again."})

@app.route("/admin/export-timetable")
@app.route("/admin/export-timetable-excel")
@role_required("admin")
def export_timetable():
    if not EXCEL_AVAILABLE:
        flash("Excel libraries not installed.", "error")
        return redirect(url_for("timetable_builder"))
    entries = GeneratedTimetable.query.order_by(GeneratedTimetable.day, GeneratedTimetable.start_time).all()
    wb = openpyxl.Workbook()
    ws = wb.active; ws.title = "Generated Timetable"
    hdr_fill = PatternFill("solid", fgColor="0F8F5F")
    hdr_font = Font(bold=True, color="FFFFFF")
    headers = ["Day","Start Time","End Time","Course ID","Course Name","Credits","Teacher","Room","Group","Subgroup","Subgroup Size","Type","Status"]
    ws.append(headers)
    for cell in ws[1]:
        cell.fill = hdr_fill; cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center")
    for e in entries:
        ws.append([
            e.day, e.start_time, e.end_time, e.course_id, e.course_name, e.credits or "",
            e.teacher_name, e.room_name, e.group_name, e.subgroup or "", e.subgroup_size or "",
            e.course_type, e.status
        ])
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = max(len(str(c.value or "")) for c in col) + 4
    buf = io.BytesIO()
    wb.save(buf); buf.seek(0)
    return send_file(buf, as_attachment=True,
                     download_name="generated_timetable.xlsx",
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


# ─────────────── HELPERS & HIGH-PERFORMANCE DB SYNC ───────────────
def safe_text(value):
    if value is None:
        return ""
    return str(value).strip()

def normalize_lookup_text(value):
    return " ".join(safe_text(value).lower().split())

def unique_by_id(items):
    seen = set()
    unique = []
    for item in items:
        if not item or item.id in seen:
            continue
        seen.add(item.id)
        unique.append(item)
    return unique

def initials_from_name(name):
    parts = [part for part in safe_text(name).split() if part]
    initials = "".join(part[0] for part in parts[:2]).upper()
    return initials[:5] or "U"

def get_default_university():
    uni = University.query.first()
    if not uni:
        uni = University(
            name="EMM",
            domain="karabakh.edu.az",
            address="Baku, Azerbaijan",
            founded=2021,
        )
        db.session.add(uni)
        db.session.flush()
    return uni

def build_teacher_timetable_context(user, extra_lesson_form=None, available_rooms=None):
    is_published = get_publish_status()
    if is_published:
        schedule = ScheduleEntry.query.filter_by(teacher_id=user.id).order_by(ScheduleEntry.day, ScheduleEntry.time_start).all()
    else:
        schedule = []
    entries = build_timetable_context(schedule)
    days_order = list(WEEKDAYS)
    timetable_by_day = {day: [] for day in days_order}
    for item in entries:
        day = item["entry"].day
        if day not in timetable_by_day:
            timetable_by_day[day] = []
            days_order.append(day)
        timetable_by_day[day].append(item)

    teacher_courses = Course.query.filter_by(teacher_id=user.id).order_by(Course.code, Course.name).all()
    extra_lesson_requests = build_extra_lesson_request_rows(
        ExtraLessonRequest.query.filter_by(teacher_id=user.id).order_by(ExtraLessonRequest.created_at.desc()).limit(5).all()
    )
    form_data = extra_lesson_form or {
        "course_id": str(teacher_courses[0].id) if teacher_courses else "",
        "date": "",
        "start_time": "",
        "end_time": "",
        "message": "",
    }
    avail_ctx = build_teacher_availability_context(user)
    return {
        "user": user,
        "timetable_by_day": timetable_by_day,
        "days_order": days_order,
        "is_published": is_published,
        "total": len(entries),
        "teacher_courses": teacher_courses,
        "extra_lesson_form": form_data,
        "available_rooms": available_rooms,
        "extra_lesson_requests": extra_lesson_requests,
        **avail_ctx,
    }

def parse_extra_lesson_form(user, require_room=False):
    errors = []
    course_id = request.form.get("course_id", type=int)
    date_text = safe_text(request.form.get("date"))
    start_text = safe_text(request.form.get("start_time"))
    end_text = safe_text(request.form.get("end_time"))
    message = safe_text(request.form.get("message"))[:500]
    room_id = request.form.get("room_id", type=int)

    course = Course.query.filter_by(id=course_id, teacher_id=user.id).first() if course_id else None
    if not course:
        errors.append("Please select one of your courses.")

    lesson_date = None
    day = ""
    if date_text:
        try:
            lesson_date = datetime.strptime(date_text, "%Y-%m-%d").date()
            day = lesson_date.strftime("%A")
        except ValueError:
            errors.append("Please enter a valid lesson date.")
    else:
        errors.append("Please select a lesson date.")

    start_min = parse_time_value(start_text)
    end_min = parse_time_value(end_text)
    if start_min is None or end_min is None or start_min >= end_min:
        errors.append("Please enter a valid start and end time.")

    if require_room and not room_id:
        errors.append("Please select an available room.")

    return {
        "course_id": str(course_id or ""),
        "course": course,
        "room_id": room_id,
        "date": date_text,
        "lesson_date": lesson_date,
        "day": day,
        "start_time": format_time_minutes(start_min) if start_min is not None else start_text,
        "end_time": format_time_minutes(end_min) if end_min is not None else end_text,
        "start_min": start_min,
        "end_min": end_min,
        "message": message,
    }, errors

def find_available_extra_lesson_rooms(course, day, lesson_date, start_min, end_min):
    room_query = Room.query
    if course and course.is_lab:
        room_query = room_query.filter_by(is_lab=True)
    rooms = room_query.order_by(Room.name).all()
    if course and course.is_lab:
        # Enforce strict subgroup capacity for lab extra lessons as well
        course_group_ids = {se.group_id for se in ScheduleEntry.query.filter_by(course_id=course.id).all() if se.group_id}
        max_sg_size = 0
        for gid in course_group_ids:
            g = db.session.get(Group, gid)
            if g and g.size:
                max_sg_size = max(max_sg_size, math.ceil(g.size / 2.0))
        if max_sg_size > 0:
            rooms = [r for r in rooms if (r.capacity or 0) >= max_sg_size]
    return find_empty_rooms_for_slot(rooms, day, start_min, end_min, lesson_date=lesson_date)

def teacher_has_slot_conflict(user, day, lesson_date, start_min, end_min):
    for entry in ScheduleEntry.query.filter_by(teacher_id=user.id, day=day).all():
        entry_start = parse_time_value(entry.time_start)
        entry_end = parse_time_value(entry.time_end)
        if entry_start is not None and entry_end is not None and intervals_overlap(entry_start, entry_end, start_min, end_min):
            return True

    for row in GeneratedTimetable.query.filter_by(day=day).all():
        if normalize_lookup_text(row.status) and normalize_lookup_text(row.status) != "scheduled":
            continue
        if normalize_lookup_text(row.teacher_name) != normalize_lookup_text(user.full_name):
            continue
        row_start = parse_time_value(row.start_time)
        row_end = parse_time_value(row.end_time)
        if row_start is not None and row_end is not None and intervals_overlap(row_start, row_end, start_min, end_min):
            return True

    for request_row in ExtraLessonRequest.query.filter_by(teacher_id=user.id).all():
        if normalize_lookup_text(request_row.status) == "cancelled":
            continue
        if not dates_match(request_row.lesson_date, lesson_date):
            continue
        row_start = parse_time_value(request_row.start_time)
        row_end = parse_time_value(request_row.end_time)
        if row_start is not None and row_end is not None and intervals_overlap(row_start, row_end, start_min, end_min):
            return True
    return False

def build_extra_lesson_request_rows(requests):
    rows = []
    for request_row in requests:
        teacher = db.session.get(User, request_row.teacher_id)
        course = db.session.get(Course, request_row.course_id)
        room = db.session.get(Room, request_row.room_id)
        teacher_name = safe_text(teacher.full_name if teacher else "Unknown teacher")
        course_label = safe_text(f"{course.code} - {course.name}" if course else "Unknown course")
        room_name = safe_text(room.name if room else "Unknown room")
        lesson_date = format_lesson_date(request_row.lesson_date)
        admin_message = (
            f"{teacher_name} will teach an extra lesson for {course_label} in room {room_name} "
            f"on {lesson_date} from {safe_text(request_row.start_time)} to {safe_text(request_row.end_time)}."
        )
        if safe_text(request_row.message):
            admin_message = f"{admin_message} Note: {safe_text(request_row.message)}"
        rows.append({
            "request": request_row,
            "teacher": teacher,
            "course": course,
            "room": room,
            "lesson_date": lesson_date,
            "teacher_name": teacher_name,
            "course_label": course_label,
            "room_name": room_name,
            "admin_message": admin_message,
        })
    return rows

def build_extra_lesson_announcement(request_row):
    row = build_extra_lesson_request_rows([request_row])[0]
    return Announcement(
        title=row["admin_message"],
        announcement_type="important",
        audience="all",
        source_type="extra_lesson",
        source_id=request_row.id,
    )

def build_recent_announcements(audience, limit=10):
    allowed = ["all", audience]
    rows = Announcement.query.filter(Announcement.audience.in_(allowed)).order_by(Announcement.created_at.desc()).limit(limit).all()
    return [
        {
            "title": safe_text(row.title),
            "date": format_lesson_date(row.created_at),
            "type": safe_text(row.announcement_type) or "info",
        }
        for row in rows
    ]

def format_lesson_date(value):
    if hasattr(value, "strftime"):
        return value.strftime("%Y-%m-%d")
    return safe_text(value)

def dates_match(stored_date, selected_date):
    if selected_date is None:
        return False
    if hasattr(stored_date, "isoformat"):
        return stored_date == selected_date
    return safe_text(stored_date) == selected_date.isoformat()

def build_admin_student_rows(students):
    groups_map = {g.id: g for g in Group.query.all()}
    courses_map = {c.id: c for c in Course.query.all()}
    users_map = {u.id: u for u in User.query.all()}
    enr_by_student = {}
    for e in Enrollment.query.all():
        enr_by_student.setdefault(e.student_id, []).append(e)

    rows = []
    for student in students:
        group = groups_map.get(student.group_id) if student.group_id else None
        courses = []
        for enrollment in enr_by_student.get(student.id, []):
            course = courses_map.get(enrollment.course_id)
            teacher = users_map.get(course.teacher_id) if course else None
            if course:
                courses.append({"course": course, "teacher": teacher, "enrollment": enrollment})
        rows.append({"student": student, "group": group, "courses": courses})
    return rows

def build_admin_teacher_rows(teachers):
    courses_all = Course.query.order_by(Course.code, Course.name).all()
    courses_map = {c.id: c for c in courses_all}
    canonical_by_code = {}
    for c in sorted(courses_all, key=lambda x: x.id):
        canonical_by_code.setdefault(c.code, c)
    rooms_map = {r.id: r for r in Room.query.all()}
    groups_map = {g.id: g for g in Group.query.all()}
    courses_by_teacher = {}
    for c in courses_all:
        courses_by_teacher.setdefault(c.teacher_id, []).append(c)

    comp_by_teacher = {}
    for tc in TeacherCompetency.query.all():
        c_obj = courses_map.get(tc.course_id)
        if c_obj:
            comp_by_teacher.setdefault(tc.teacher_id, []).append(c_obj)

    sched_by_teacher = {}
    for entry in ScheduleEntry.query.order_by(ScheduleEntry.day, ScheduleEntry.time_start).all():
        sched_by_teacher.setdefault(entry.teacher_id, []).append({
            "entry": entry,
            "course": courses_map.get(entry.course_id),
            "room": rooms_map.get(entry.room_id),
            "group": groups_map.get(entry.group_id),
        })

    enr_by_course = {}
    for e in Enrollment.query.all():
        enr_by_course.setdefault(e.course_id, set()).add(e.student_id)

    rows = []
    for teacher in teachers:
        t_courses = courses_by_teacher.get(teacher.id, [])
        t_comps = []
        seen_codes = set()
        for c in comp_by_teacher.get(teacher.id, []):
            if c.code not in seen_codes:
                seen_codes.add(c.code)
                t_comps.append(canonical_by_code.get(c.code, c))
        student_ids = set()
        for c in t_courses:
            student_ids.update(enr_by_course.get(c.id, set()))
        rows.append({
            "teacher": teacher,
            "courses": t_courses,
            "competent_courses": t_comps,
            "competent_course_ids": [c.id for c in t_comps],
            "schedule": sched_by_teacher.get(teacher.id, []),
            "student_count": len(student_ids),
        })
    return rows

def students_for_course_group(course_id, group_id):
    enrolled_students = []
    for enrollment in Enrollment.query.filter_by(course_id=course_id).all():
        student = db.session.get(User, enrollment.student_id)
        if student and student.group_id == group_id:
            enrolled_students.append(student)
    if enrolled_students:
        return sorted(unique_by_id(enrolled_students), key=lambda item: item.full_name)
    return User.query.filter_by(role="student", group_id=group_id).order_by(User.full_name).all()

def build_admin_course_rows(courses, t_map):
    groups_map = {g.id: g for g in Group.query.all()}
    students_by_group = {}
    for s in User.query.filter_by(role="student").order_by(User.full_name).all():
        if s.group_id:
            students_by_group.setdefault(s.group_id, []).append(s)
    students_map = {s.id: s for grp_s in students_by_group.values() for s in grp_s}

    sched_groups_by_course = {}
    for entry in ScheduleEntry.query.all():
        grp = groups_map.get(entry.group_id)
        if grp:
            sched_groups_by_course.setdefault(entry.course_id, []).append(grp)

    enr_groups_by_course = {}
    for enrollment in Enrollment.query.all():
        student = students_map.get(enrollment.student_id)
        grp = groups_map.get(student.group_id) if student and student.group_id else None
        if grp:
            enr_groups_by_course.setdefault(enrollment.course_id, []).append(grp)

    rows = []
    for course in courses:
        groups = sched_groups_by_course.get(course.id, []) + enr_groups_by_course.get(course.id, [])
        group_rows = []
        for group in sorted(unique_by_id(groups), key=lambda item: item.name):
            group_rows.append({
                "group": group,
                "students": students_by_group.get(group.id, []),
            })
        rows.append({
            "course": course,
            "teacher": t_map.get(course.teacher_id),
            "lab_teacher": t_map.get(course.lab_teacher_id) if course.lab_teacher_id else None,
            "groups": group_rows,
        })
    return rows

def build_admin_group_rows(groups):
    courses_map = {c.id: c for c in Course.query.all()}
    students_by_group = {}
    for s in User.query.filter_by(role="student").order_by(User.full_name).all():
        if s.group_id:
            students_by_group.setdefault(s.group_id, []).append(s)

    sched_by_group = {}
    for entry in ScheduleEntry.query.order_by(ScheduleEntry.day, ScheduleEntry.time_start).all():
        sched_by_group.setdefault(entry.group_id, []).append(entry)

    rows = []
    for group in groups:
        schedule_entries = sched_by_group.get(group.id, [])
        courses = unique_by_id([courses_map.get(entry.course_id) for entry in schedule_entries])
        subgroups = calculate_lab_subgroups(group.size)
        rows.append({
            "group": group,
            "students": students_by_group.get(group.id, []),
            "courses": courses,
            "subgroups": subgroups,
        })
    return rows

def generated_row_overlaps_room(row, room_name, day, start_min, end_min):
    if normalize_lookup_text(row.status) and normalize_lookup_text(row.status) != "scheduled":
        return False
    if normalize_lookup_text(row.room_name) != normalize_lookup_text(room_name):
        return False
    row_start = parse_time_value(row.start_time)
    row_end = parse_time_value(row.end_time)
    return row.day == day and row_start is not None and row_end is not None and intervals_overlap(row_start, row_end, start_min, end_min)

def schedule_entry_overlaps_room(entry, room_id, day, start_min, end_min):
    row_start = parse_time_value(entry.time_start)
    row_end = parse_time_value(entry.time_end)
    return entry.room_id == room_id and entry.day == day and row_start is not None and row_end is not None and intervals_overlap(row_start, row_end, start_min, end_min)

def extra_lesson_overlaps_room(request_row, room_id, day, start_min, end_min, lesson_date=None):
    if normalize_lookup_text(request_row.status) == "cancelled":
        return False
    if request_row.room_id != room_id:
        return False
    if lesson_date is not None:
        if not dates_match(request_row.lesson_date, lesson_date):
            return False
    elif request_row.day != day:
        return False
    row_start = parse_time_value(request_row.start_time)
    row_end = parse_time_value(request_row.end_time)
    return row_start is not None and row_end is not None and intervals_overlap(row_start, row_end, start_min, end_min)

def find_empty_rooms_for_slot(rooms, day, start_min, end_min, lesson_date=None):
    generated_rows = GeneratedTimetable.query.all()
    schedule_entries = ScheduleEntry.query.all()
    extra_lesson_requests = ExtraLessonRequest.query.all()
    results = []
    for room in rooms:
        if generated_rows:
            booked = any(generated_row_overlaps_room(row, room.name, day, start_min, end_min) for row in generated_rows)
        else:
            booked = any(schedule_entry_overlaps_room(entry, room.id, day, start_min, end_min) for entry in schedule_entries)
        if not booked:
            booked = any(extra_lesson_overlaps_room(row, room.id, day, start_min, end_min, lesson_date=lesson_date) for row in extra_lesson_requests)
        if not booked:
            results.append({
                "id": room.id,
                "name": room.name,
                "capacity": room.capacity,
                "type": "Laboratory" if room.is_lab else "Standard Class",
            })
    return results

def generated_email_for_name(name, role, domain="karabakh.edu.az", existing_emails=None):
    base = re.sub(r"[^a-z0-9]+", ".", safe_text(name).lower()).strip(".") or uuid.uuid4().hex[:8]
    candidate = f"{base}@{domain}"
    suffix = 2
    while (existing_emails is not None and candidate in existing_emails) or (existing_emails is None and User.query.filter_by(email=candidate).first()):
        candidate = f"{base}{suffix}@{domain}"
        suffix += 1
    if existing_emails is not None:
        existing_emails.add(candidate)
    return candidate

def sync_generated_timetable_to_schedule():
    """
    High-performance O(N) synchronization of GeneratedTimetable + Excel entities
    into ScheduleEntry, Course, Room, Group, User, and Enrollment.
    Preserves lab subgroup splitting (Subgroup 1 / Subgroup 2 and subgroup_size).
    """
    generated_rows = GeneratedTimetable.query.order_by(GeneratedTimetable.day, GeneratedTimetable.start_time).all()
    if not generated_rows:
        return 0

    university = get_default_university()
    default_pw_hash = generate_password_hash(DEFAULT_PASSWORD)
    default_fac = Faculty.query.first()

    existing_emails = {normalize_lookup_text(u.email) for u in User.query.all()}
    teachers_by_name = {normalize_lookup_text(u.full_name): u for u in User.query.filter_by(role="teacher").all()}
    rooms_by_name = {normalize_lookup_text(r.name): r for r in Room.query.all()}
    groups_by_name = {normalize_lookup_text(g.name): g for g in Group.query.all()}
    courses_by_code = {normalize_lookup_text(c.code): c for c in Course.query.all()}

    ScheduleEntry.query.delete()
    sent_count = 0
    group_course_pairs = {}

    for row in generated_rows:
        status = normalize_lookup_text(row.status) or "scheduled"
        if status != "scheduled":
            continue

        # 1. Teacher lookup / create
        t_name = safe_text(row.teacher_name) or "Unassigned Teacher"
        t_key = normalize_lookup_text(t_name)
        teacher = teachers_by_name.get(t_key)
        if not teacher:
            teacher = User(
                full_name=t_name,
                email=generated_email_for_name(t_name, "teacher", university.domain or "karabakh.edu.az", existing_emails),
                password_hash=default_pw_hash,
                must_change_password=True,
                role="teacher",
                university_id=university.id,
                faculty_id=default_fac.id if default_fac else None,
                department="Academic Faculty",
                avatar_initials=initials_from_name(t_name),
            )
            db.session.add(teacher)
            db.session.flush()
            teachers_by_name[t_key] = teacher

        # 2. Room lookup / create
        r_name = safe_text(row.room_name) or "Unassigned Room"
        r_key = normalize_lookup_text(r_name)
        is_lab = normalize_lookup_text(row.course_type) == "lab"
        room = rooms_by_name.get(r_key)
        if not room:
            room = Room(
                name=r_name,
                room_type="Laboratoriya" if is_lab else "Mühazirə",
                capacity=30,
                is_lab=is_lab,
                faculty_id=default_fac.id if default_fac else None,
                university_id=university.id,
            )
            db.session.add(room)
            db.session.flush()
            rooms_by_name[r_key] = room
        else:
            room.is_lab = bool(room.is_lab or is_lab)

        # 3. Group lookup / create (strip any subgroup suffix from group_name if present)
        raw_g_name, parsed_sg = split_group_and_subgroup_label(row.group_name, row.subgroup)
        g_name = raw_g_name or "Unassigned Group"
        g_key = normalize_lookup_text(g_name)
        group = groups_by_name.get(g_key)
        if not group:
            group = Group(
                name=g_name,
                year=1,
                size=25,
                faculty_id=default_fac.id if default_fac else None,
                university_id=university.id,
            )
            db.session.add(group)
            db.session.flush()
            groups_by_name[g_key] = group

        sg_label = parsed_sg
        sg_size = row.subgroup_size
        if is_lab and sg_label and not sg_size:
            sgs = calculate_lab_subgroups(group.size)
            sg_size = sgs[1]["size"] if "2" in sg_label else sgs[0]["size"]

        # 4. Course lookup / create
        c_code = safe_text(row.course_id) or f"GEN{row.id}"
        c_key = normalize_lookup_text(c_code)
        c_name = safe_text(row.course_name) or c_code
        course = courses_by_code.get(c_key)
        if not course:
            course = Course(
                code=c_code,
                name=c_name,
                credits=int(row.credits or 6),
                is_lab=is_lab,
                teacher_id=teacher.id,
                faculty_id=row.faculty_id or (default_fac.id if default_fac else None),
                university_id=university.id,
                color="#0f8f5f" if not is_lab else "#7c3aed",
            )
            db.session.add(course)
            db.session.flush()
            courses_by_code[c_key] = course
        else:
            course.name = c_name
            course.is_lab = bool(course.is_lab or is_lab)
            if not course.teacher_id:
                course.teacher_id = teacher.id
            if not course.university_id:
                course.university_id = university.id

        ensure_teacher_competency(teacher.id, course.id)
        sg_no, _ = normalize_subgroup_pair(sg_label)
        db.session.add(ScheduleEntry(
            course_id=course.id,
            teacher_id=teacher.id,
            room_id=room.id,
            group_id=group.id,
            day=safe_text(row.day),
            time_start=safe_text(row.start_time),
            time_end=safe_text(row.end_time),
            class_type="Laboratoriya" if is_lab else "Mühazirə",
            subgroup=sg_no,
            subgroup_size=sg_size,
            status="confirmed",
            semester="Generated Timetable",
        ))
        group_course_pairs.setdefault(group.id, set()).add(course.id)
        sent_count += 1

    # Sync student enrollments for their group's courses
    existing_enr = {(e.student_id, e.course_id) for e in Enrollment.query.all()}
    for student in User.query.filter_by(role="student").all():
        if student.group_id and student.group_id in group_course_pairs:
            for cid in group_course_pairs[student.group_id]:
                if (student.id, cid) not in existing_enr:
                    db.session.add(Enrollment(student_id=student.id, course_id=cid, grade=None, attendance=100.0))
                    existing_enr.add((student.id, cid))

    settings = get_or_create_settings()
    settings.is_timetable_published = sent_count > 0
    if sent_count > 0:
        record_schedule_audit_log(
            "CONFIRM",
            schedule_id=None,
            before_dict={"source": "generated_draft"},
            after_dict={"status": "confirmed", "sent_count": sent_count},
            summary=f"Confirmed and synced {sent_count} generated timetable entries into active schedule.",
        )
    db.session.commit()
    return sent_count

def sort_master_rows(rows):
    day_order = {day: idx for idx, day in enumerate(WEEKDAYS)}
    return sorted(rows, key=lambda row: (
        day_order.get(row["day"], 99),
        row["time_start"],
        row["time_end"],
        row["course_code"],
        row["group_name"],
        row.get("subgroup") or "",
    ))

def build_generated_master_rows(generated_rows):
    courses_by_code = {normalize_lookup_text(c.code): c for c in Course.query.all()}
    faculties_map = {f.id: f for f in Faculty.query.all()}
    rows = []
    for row in generated_rows:
        is_lab = normalize_lookup_text(row.course_type) == "lab"
        c_obj = courses_by_code.get(normalize_lookup_text(row.course_id))
        credits_val = row.credits or (c_obj.credits if c_obj else 6)
        fac_id = row.faculty_id or (c_obj.faculty_id if c_obj else None)
        fac_obj = faculties_map.get(fac_id) if fac_id else None
        base_g, sg_label = split_group_and_subgroup_label(row.group_name, row.subgroup)
        rows.append({
            "id": row.id,
            "schedule_id": None,
            "is_schedule_entry": False,
            "day": safe_text(row.day),
            "time_start": safe_text(row.start_time),
            "time_end": safe_text(row.end_time),
            "course_code": safe_text(row.course_id),
            "course_name": safe_text(row.course_name),
            "credits": credits_val,
            "faculty_id": fac_id,
            "faculty_name": fac_obj.name if fac_obj else "",
            "faculty_code": fac_obj.code if fac_obj else "",
            "teacher_name": safe_text(row.teacher_name),
            "room_name": safe_text(row.room_name),
            "group_name": safe_text(base_g),
            "subgroup": safe_text(sg_label),
            "subgroup_size": row.subgroup_size,
            "course_type": safe_text(row.course_type) or "lecture",
            "class_type": "Laboratoriya" if is_lab else "Mühazirə",
            "status": "draft",
            "is_lab": is_lab,
            "course_color": "#7c3aed" if is_lab else "#0f766e",
        })
    return sort_master_rows(rows)

def build_schedule_master_rows(schedule):
    rows = []
    for item in build_timetable_context(schedule):
        entry = item["entry"]
        course = item["course"]
        teacher = item["teacher"]
        room = item["room"]
        group = item["group"]
        c_type_label = getattr(entry, "class_type", None) or ("Laboratoriya" if (course and course.is_lab) else "Mühazirə")
        is_lab = "lab" in c_type_label.lower() or bool(room and room.is_lab)
        fac_obj = course.faculty if (course and course.faculty) else (group.faculty if (group and group.faculty) else None)
        rows.append({
            "id": entry.id,
            "schedule_id": entry.schedule_id,
            "is_schedule_entry": True,
            "course_id_num": entry.course_id,
            "group_id_num": entry.group_id,
            "room_id_num": entry.room_id,
            "teacher_id_num": entry.teacher_id,
            "timeslot_id": entry.timeslot_id,
            "day": safe_text(entry.day),
            "time_start": safe_text(entry.time_start),
            "time_end": safe_text(entry.time_end),
            "course_code": safe_text(course.code if course else ""),
            "course_name": safe_text(course.name if course else "Unknown Course"),
            "credits": course.credits if course else 6,
            "faculty_id": fac_obj.id if fac_obj else None,
            "faculty_name": fac_obj.name if fac_obj else "",
            "faculty_code": fac_obj.code if fac_obj else "",
            "teacher_name": safe_text(teacher.full_name if teacher else "Unassigned Teacher"),
            "room_name": safe_text(room.name if room else "Unassigned Room"),
            "building": safe_text(room.building if room else ""),
            "group_name": safe_text(group.name if group else "Unassigned Group"),
            "subgroup": safe_text(entry.subgroup_label),
            "subgroup_no": int(entry.subgroup or 0),
            "subgroup_size": entry.subgroup_size,
            "course_type": "lab" if is_lab else "lecture",
            "class_type": c_type_label,
            "status": safe_text(entry.status) or "confirmed",
            "is_lab": is_lab,
            "course_color": course.color if course and course.color else "#0f766e",
        })
    return sort_master_rows(rows)

def detect_master_row_conflicts(rows):
    conflicts = []
    seen = {}
    for idx, row in enumerate(rows):
        for resource in ("teacher_name", "room_name"):
            value = normalize_lookup_text(row[resource])
            if not value:
                continue
            key = (resource, value, row["day"], row["time_start"])
            if key in seen:
                conflicts.append((seen[key], idx, key))
            else:
                seen[key] = idx

        # Subgroup-aware group conflict check:
        # Subgroup 1 and Subgroup 2 of the same group do NOT conflict with each other when in separate rooms with separate teachers
        g_val = normalize_lookup_text(row.get("group_name"))
        if g_val:
            sg_val = normalize_lookup_text(row.get("subgroup"))
            tokens = ["all", "subgroup 1", "subgroup 2"] if not sg_val else ["all", sg_val]
            conflict_found = False
            for tok in tokens:
                g_key = ("group_name", f"{g_val}::{tok}", row["day"], row["time_start"])
                if g_key in seen and not conflict_found:
                    conflicts.append((seen[g_key], idx, g_key))
                    conflict_found = True
            mark_tokens = ["all", "subgroup 1", "subgroup 2"] if not sg_val else [sg_val]
            for tok in mark_tokens:
                seen[("group_name", f"{g_val}::{tok}", row["day"], row["time_start"])] = idx
    return conflicts

def build_timetable_context(schedule):
    courses_map = {c.id: c for c in Course.query.all()}
    users_map = {u.id: u for u in User.query.all()}
    rooms_map = {r.id: r for r in Room.query.all()}
    groups_map = {g.id: g for g in Group.query.all()}
    entries = []
    for e in schedule:
        entries.append({
            "entry": e,
            "course": courses_map.get(e.course_id),
            "teacher": users_map.get(e.teacher_id),
            "room": rooms_map.get(e.room_id),
            "group": groups_map.get(e.group_id),
        })
    return entries

def detect_conflicts(schedule):
    conflicts = []
    seen = {}
    for e in schedule:
        keys = [
            f"teacher_{e.teacher_id}_{e.day}_{e.time_start}",
            f"room_{e.room_id}_{e.day}_{e.time_start}",
        ]
        for k in keys:
            if k in seen:
                conflicts.append((seen[k], e.id, k))
            else:
                seen[k] = e.id
        sg_val = normalize_lookup_text(e.subgroup_label)
        check_tokens = ["all", "subgroup 1", "subgroup 2"] if not sg_val else ["all", sg_val]
        for tok in check_tokens:
            gk = f"group_{e.group_id}_{tok}_{e.day}_{e.time_start}"
            if gk in seen:
                conflicts.append((seen[gk], e.id, gk))
                break
        mark_tokens = ["all", "subgroup 1", "subgroup 2"] if not sg_val else [sg_val]
        for tok in mark_tokens:
            seen[f"group_{e.group_id}_{tok}_{e.day}_{e.time_start}"] = e.id
    return conflicts


# ─────────────── HYBRID SMART EXAM SCHEDULING MODULE ───────────────
def _detect_exam_conflicts(exam_date, start_time, end_time, group_name, room_name, teacher_name, exclude_exam_id=None):
    s_min = parse_time_value(start_time) or 540
    e_min = parse_time_value(end_time) or 660
    conflicts = []
    if e_min <= s_min:
        conflicts.append("End time must be after start time.")
        return conflicts

    g_norm = normalize_lookup_text(group_name)
    r_norm = normalize_lookup_text(room_name)
    t_norm = normalize_lookup_text(teacher_name)

    for ex in ExamSchedule.query.filter_by(exam_date=exam_date).all():
        if exclude_exam_id and ex.id == exclude_exam_id:
            continue
        ex_s = parse_time_value(ex.start_time) or 540
        ex_e = parse_time_value(ex.end_time) or 660
        if intervals_overlap(s_min, e_min, ex_s, ex_e):
            if g_norm and normalize_lookup_text(ex.group_name) == g_norm:
                conflicts.append(
                    f"Group '{group_name}' already has exam '{ex.course_code} ({ex.course_name})' on {exam_date} at {ex.start_time}–{ex.end_time}."
                )
            if r_norm and normalize_lookup_text(ex.room_name) == r_norm:
                conflicts.append(
                    f"Room '{room_name}' is already occupied by '{ex.course_code}' ({ex.group_name}) on {exam_date} at {ex.start_time}–{ex.end_time}."
                )
            if t_norm and t_norm not in ("tba", "unassigned teacher", "") and normalize_lookup_text(ex.teacher_name) == t_norm:
                conflicts.append(
                    f"Invigilator/Teacher '{teacher_name}' is already assigned to '{ex.course_code}' ({ex.group_name}) on {exam_date} at {ex.start_time}–{ex.end_time}."
                )
    return conflicts

@app.route("/admin/exams", methods=["GET"])
@role_required("admin")
def admin_exams():
    user = db.session.get(User, session["user_id"])
    uni = get_default_university()
    exams = Exam.query.order_by(Exam.exam_date.asc(), Exam.start_time.asc(), Exam.id.asc()).all()
    courses = Course.query.order_by(Course.code.asc()).all()
    groups = Group.query.order_by(Group.name.asc()).all()
    rooms = Room.query.order_by(Room.name.asc()).all()
    teachers = User.query.filter_by(role="teacher").order_by(User.full_name.asc()).all()

    is_exam_published = get_exam_publish_status()
    default_start = (datetime.utcnow().date() + timedelta(days=7)).isoformat()
    default_end = (datetime.utcnow().date() + timedelta(days=20)).isoformat()

    exam_dates = sorted(list({ex.exam_date for ex in exams if ex.exam_date}))
    exam_groups = sorted(list({ex.group_name for ex in exams if ex.group_name}))
    exam_rooms = sorted(list({ex.room_name for ex in exams if ex.room_name}))
    manual_count = sum(1 for ex in exams if ex.mode == "manual")
    smart_count = sum(1 for ex in exams if ex.mode == "smart")

    return render_template(
        "admin_exams.html",
        user=user,
        uni=uni,
        exams=exams,
        courses=courses,
        groups=groups,
        rooms=rooms,
        teachers=teachers,
        is_exam_published=is_exam_published,
        default_start=default_start,
        default_end=default_end,
        exam_dates=exam_dates,
        exam_groups=exam_groups,
        exam_rooms=exam_rooms,
        manual_count=manual_count,
        smart_count=smart_count,
    )

@app.route("/admin/exams/manual", methods=["POST"])
@role_required("admin")
def save_manual_exam():
    is_json = request.is_json or request.headers.get("X-Requested-With") == "XMLHttpRequest"
    payload = request.get_json(silent=True) if is_json else request.form

    exam_id = int(payload.get("exam_id", 0) or 0)
    course_id_val = payload.get("course_id", "")
    custom_code = (payload.get("course_code") or "").strip().upper()
    custom_name = (payload.get("course_name") or "").strip()
    group_id_val = payload.get("group_id", "")
    custom_group = (payload.get("group_name") or "").strip()
    teacher_id_val = payload.get("teacher_id", "")
    custom_teacher = (payload.get("teacher_name") or "").strip()
    room_id_val = payload.get("room_id", "")
    custom_room = (payload.get("room_name") or "").strip()
    exam_date = (payload.get("exam_date") or "").strip()
    start_time = (payload.get("start_time") or "09:00").strip()[:5]
    end_time = (payload.get("end_time") or "11:00").strip()[:5]
    exam_type = (payload.get("exam_type") or "Final").strip()
    notes = (payload.get("notes") or "").strip()
    force_save = str(payload.get("force_save", "")).lower() in ("true", "1", "on", "yes")

    course_obj = db.session.get(Course, int(course_id_val)) if str(course_id_val).isdigit() else None
    group_obj = db.session.get(Group, int(group_id_val)) if str(group_id_val).isdigit() else None
    teacher_obj = db.session.get(User, int(teacher_id_val)) if str(teacher_id_val).isdigit() else None
    room_obj = db.session.get(Room, int(room_id_val)) if str(room_id_val).isdigit() else None

    if not teacher_obj and course_obj and course_obj.teacher_id:
        teacher_obj = db.session.get(User, course_obj.teacher_id)

    course_code = custom_code or (course_obj.code if course_obj else "EXAM")
    course_name = custom_name or (course_obj.name if course_obj else course_code)
    group_name = custom_group or (group_obj.name if group_obj else "KOM24A")
    group_size = group_obj.size if group_obj else int(payload.get("group_size", 25) or 25)
    teacher_name = custom_teacher or (teacher_obj.full_name if teacher_obj else "TBA")
    room_name = custom_room or (room_obj.name if room_obj else "A-101")
    room_cap = room_obj.capacity if room_obj else int(payload.get("room_capacity", 35) or 35)

    try:
        parsed_date = datetime.strptime(exam_date, "%Y-%m-%d").date()
        weekday_name = parsed_date.strftime("%A")
    except ValueError:
        msg = "Please provide a valid exam date (YYYY-MM-DD)."
        if is_json:
            return jsonify({"success": False, "error": msg}), 400
        flash(msg, "error")
        return redirect(url_for("admin_exams"))

    conflicts = _detect_exam_conflicts(
        exam_date=exam_date,
        start_time=start_time,
        end_time=end_time,
        group_name=group_name,
        room_name=room_name,
        teacher_name=teacher_name,
        exclude_exam_id=exam_id if exam_id > 0 else None,
    )

    if conflicts and not force_save:
        msg = " | ".join(conflicts)
        if is_json:
            return jsonify({"success": False, "conflicts": conflicts, "error": msg}), 409
        flash(f"Exam Conflict Detected: {msg} (Check 'Force Save / Override Conflict' if intentional.)", "error")
        return redirect(url_for("admin_exams"))

    if not course_obj and course_code:
        course_obj = Course.query.filter(db.func.upper(Course.code) == course_code).first() or Course.query.first()
    if not group_obj and group_name:
        group_obj = Group.query.filter(db.func.lower(Group.name) == group_name.lower()).first() or Group.query.first()
    if not teacher_obj and teacher_name:
        teacher_obj = User.query.filter_by(role="teacher").filter(db.func.lower(User.full_name) == teacher_name.lower()).first()
    if not teacher_obj and course_obj and course_obj.teacher_id:
        teacher_obj = db.session.get(User, course_obj.teacher_id)
    if not teacher_obj:
        teacher_obj = User.query.filter_by(role="teacher").first()
    if not room_obj and room_name:
        room_obj = Room.query.filter(db.func.lower(Room.name) == room_name.lower()).first() or Room.query.first()

    if not (course_obj and group_obj and teacher_obj and room_obj):
        msg = "Please select valid Course, Group, Teacher, and Room records."
        if is_json:
            return jsonify({"success": False, "error": msg}), 400
        flash(msg, "error")
        return redirect(url_for("admin_exams"))

    if exam_id > 0:
        exam_rec = db.session.get(Exam, exam_id)
        if not exam_rec:
            if is_json:
                return jsonify({"success": False, "error": "Exam record not found."}), 404
            flash("Exam record not found.", "error")
            return redirect(url_for("admin_exams"))
    else:
        exam_rec = Exam()
        db.session.add(exam_rec)

    exam_rec.course_id = course_obj.id
    exam_rec.group_id = group_obj.id
    exam_rec.teacher_id = teacher_obj.id
    exam_rec.room_id = room_obj.id
    exam_rec.exam_date = exam_date
    exam_rec.start_time = start_time
    exam_rec.end_time = end_time
    exam_rec.exam_type = exam_type
    exam_rec.mode = "manual"
    exam_rec.notes = notes

    db.session.commit()
    action_word = "updated" if exam_id > 0 else "added"
    if is_json:
        return jsonify({
            "success": True,
            "message": f"Exam {course_code} ({group_name}) {action_word} for {exam_date} {start_time}-{end_time} in {room_name}.",
            "exam_id": exam_rec.id,
        })
    flash(f"Exam '{course_code} — {course_name}' ({group_name}) {action_word} on {exam_date} ({weekday_name}) {start_time}–{end_time} in Room {room_name}.", "success")
    return redirect(url_for("admin_exams"))

@app.route("/admin/exams/delete/<int:exam_id>", methods=["POST"])
@role_required("admin")
def delete_exam(exam_id):
    ex = ExamSchedule.query.get_or_404(exam_id)
    label = f"{ex.course_code} ({ex.group_name})"
    db.session.delete(ex)
    db.session.commit()
    if request.is_json or request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": True, "message": f"Exam {label} deleted."})
    flash(f"Exam '{label}' removed.", "success")
    return redirect(url_for("admin_exams"))

@app.route("/admin/exams/clear", methods=["POST"])
@role_required("admin")
def clear_exams():
    scope = (request.form.get("scope") or "all").strip()
    if scope == "smart":
        deleted = ExamSchedule.query.filter_by(mode="smart").delete()
        msg = f"Cleared {deleted} smart-generated exam(s). Manual exams were kept."
    else:
        deleted = ExamSchedule.query.delete()
        msg = f"Cleared all {deleted} exam entries."
    db.session.commit()
    flash(msg, "success")
    return redirect(url_for("admin_exams"))

@app.route("/admin/exams/generate-smart", methods=["POST"])
@role_required("admin")
def generate_smart_exams():
    """
    Smart Mode: Intelligent Auto-Generation of the University Exam Schedule.
    """
    is_json = request.is_json or request.headers.get("X-Requested-With") == "XMLHttpRequest"
    payload = request.get_json(silent=True) if is_json else request.form

    start_date_str = (payload.get("start_date") or "").strip()
    end_date_str = (payload.get("end_date") or "").strip()
    exam_type = (payload.get("exam_type") or "Final").strip()
    duration_min = max(45, min(240, int(payload.get("duration_minutes", 120) or 120)))
    min_days_gap = max(0, min(7, int(payload.get("min_days_gap", 1) or 0)))
    max_per_day = max(1, min(3, int(payload.get("max_per_day", 1) or 1)))
    include_saturday = str(payload.get("include_saturday", "")).lower() in ("true", "1", "on", "yes")
    keep_manual = str(payload.get("keep_manual", "true")).lower() in ("true", "1", "on", "yes")

    slot_starts = payload.getlist("slot_starts") if hasattr(payload, "getlist") else (payload.get("slot_starts") or [])
    if not slot_starts:
        slot_starts = ["09:00", "12:00", "15:00"]

    try:
        start_dt = datetime.strptime(start_date_str, "%Y-%m-%d").date() if start_date_str else (datetime.utcnow().date() + timedelta(days=7))
        end_dt = datetime.strptime(end_date_str, "%Y-%m-%d").date() if end_date_str else (start_dt + timedelta(days=13))
    except ValueError:
        start_dt = datetime.utcnow().date() + timedelta(days=7)
        end_dt = start_dt + timedelta(days=13)

    if end_dt < start_dt:
        end_dt = start_dt + timedelta(days=10)

    exam_days = []
    curr_dt = start_dt
    allowed_weekdays = {0, 1, 2, 3, 4, 5} if include_saturday else {0, 1, 2, 3, 4}
    while curr_dt <= end_dt:
        if curr_dt.weekday() in allowed_weekdays:
            exam_days.append({
                "date_str": curr_dt.isoformat(),
                "day_name": curr_dt.strftime("%A"),
                "ordinal": curr_dt.toordinal(),
            })
        curr_dt += timedelta(days=1)

    if not exam_days:
        msg = "No valid weekdays found in the selected date range."
        if is_json:
            return jsonify({"success": False, "error": msg}), 400
        flash(msg, "error")
        return redirect(url_for("admin_exams"))

    daily_windows = []
    for st in sorted(set(slot_starts)):
        s_m = parse_time_value(st) or 540
        e_m = s_m + duration_min
        daily_windows.append({
            "start": format_time_minutes(s_m),
            "end": format_time_minutes(e_m),
            "s_min": s_m,
            "e_min": e_m,
        })

    if keep_manual:
        ExamSchedule.query.filter_by(mode="smart").delete()
        preserved_exams = ExamSchedule.query.filter_by(mode="manual").all()
    else:
        ExamSchedule.query.delete()
        preserved_exams = []
    db.session.flush()

    db_rooms = Room.query.order_by(Room.capacity.asc(), Room.name.asc()).all()
    rooms_list = [
        {"id": r.id, "name": r.name, "capacity": r.capacity, "is_lab": bool(r.is_lab)}
        for r in db_rooms
    ]
    if not rooms_list:
        rooms_list = [
            {"id": None, "name": "A-101", "capacity": 40, "is_lab": False},
            {"id": None, "name": "A-204", "capacity": 35, "is_lab": False},
            {"id": None, "name": "Lab-1", "capacity": 30, "is_lab": True},
        ]

    course_by_code = {normalize_lookup_text(c.code): c for c in Course.query.all()}
    group_by_name = {normalize_lookup_text(g.name): g for g in Group.query.all()}
    teacher_by_id = {t.id: t for t in User.query.filter_by(role="teacher").all()}
    teacher_by_name = {normalize_lookup_text(t.full_name): t for t in teacher_by_id.values()}

    exam_tasks_map = {}

    for se in ScheduleEntry.query.all():
        c = db.session.get(Course, se.course_id)
        g = db.session.get(Group, se.group_id)
        t = db.session.get(User, se.teacher_id)
        if not c or not g:
            continue
        key = (normalize_lookup_text(c.code), normalize_lookup_text(g.name))
        if key not in exam_tasks_map:
            exam_tasks_map[key] = {
                "course_id": c.id,
                "course_code": c.code,
                "course_name": c.name,
                "is_lab": bool(c.is_lab),
                "group_id": g.id,
                "group_name": g.name,
                "group_size": g.size or 25,
                "teacher_id": t.id if t else c.teacher_id,
                "teacher_name": t.full_name if t else "TBA",
            }

    if not exam_tasks_map:
        for ge in GeneratedTimetable.query.filter_by(status="scheduled").all():
            c_code = (ge.course_id or ge.course_name or "COURSE").strip()
            g_name = (ge.group_name or "KOM24A").strip()
            key = (normalize_lookup_text(c_code), normalize_lookup_text(g_name))
            if key not in exam_tasks_map:
                c_obj = course_by_code.get(normalize_lookup_text(c_code))
                g_obj = group_by_name.get(normalize_lookup_text(g_name))
                t_obj = teacher_by_name.get(normalize_lookup_text(ge.teacher_name))
                exam_tasks_map[key] = {
                    "course_id": c_obj.id if c_obj else None,
                    "course_code": c_code,
                    "course_name": ge.course_name or (c_obj.name if c_obj else c_code),
                    "is_lab": normalize_lookup_text(ge.course_type) == "lab" or (c_obj.is_lab if c_obj else False),
                    "group_id": g_obj.id if g_obj else None,
                    "group_name": g_name,
                    "group_size": g_obj.size if g_obj else 25,
                    "teacher_id": t_obj.id if t_obj else (c_obj.teacher_id if c_obj else None),
                    "teacher_name": ge.teacher_name or (t_obj.full_name if t_obj else "TBA"),
                }

    if not exam_tasks_map:
        all_courses = Course.query.all()
        all_groups = Group.query.all()
        for idx, c in enumerate(all_courses):
            if not all_groups:
                break
            g = all_groups[idx % len(all_groups)]
            t = teacher_by_id.get(c.teacher_id)
            key = (normalize_lookup_text(c.code), normalize_lookup_text(g.name))
            exam_tasks_map[key] = {
                "course_id": c.id,
                "course_code": c.code,
                "course_name": c.name,
                "is_lab": bool(c.is_lab),
                "group_id": g.id,
                "group_name": g.name,
                "group_size": g.size or 25,
                "teacher_id": t.id if t else None,
                "teacher_name": t.full_name if t else "TBA",
            }

    for man_ex in preserved_exams:
        m_key = (normalize_lookup_text(man_ex.course_code), normalize_lookup_text(man_ex.group_name))
        exam_tasks_map.pop(m_key, None)

    tasks = list(exam_tasks_map.values())
    lab_rooms = [r for r in rooms_list if r["is_lab"]]
    lec_rooms = [r for r in rooms_list if not r["is_lab"]] or rooms_list

    for task in tasks:
        need_lab = bool(task["is_lab"] and exam_type.lower() == "practical")
        pool = (lab_rooms or rooms_list) if need_lab else (lec_rooms or rooms_list)
        strict = [r for r in pool if r["capacity"] >= task["group_size"]]
        task["valid_rooms"] = sorted(strict, key=lambda r: r["capacity"]) if strict else sorted(pool, key=lambda r: r["capacity"], reverse=True)

    group_exam_totals = {}
    for t in tasks:
        gk = normalize_lookup_text(t["group_name"])
        group_exam_totals[gk] = group_exam_totals.get(gk, 0) + 1

    tasks.sort(key=lambda t: (
        len(t["valid_rooms"]),
        -group_exam_totals.get(normalize_lookup_text(t["group_name"]), 0),
        -t["group_size"],
        t["course_code"],
    ))

    busy_entries = []
    group_exam_ordinals = {}
    date_ordinal_map = {d["date_str"]: d["ordinal"] for d in exam_days}

    for man_ex in preserved_exams:
        ord_val = date_ordinal_map.get(man_ex.exam_date)
        if ord_val is None:
            try:
                ord_val = datetime.strptime(man_ex.exam_date, "%Y-%m-%d").date().toordinal()
            except ValueError:
                ord_val = 0
        g_n = normalize_lookup_text(man_ex.group_name)
        busy_entries.append({
            "date_str": man_ex.exam_date,
            "ordinal": ord_val,
            "s_min": parse_time_value(man_ex.start_time) or 540,
            "e_min": parse_time_value(man_ex.end_time) or 660,
            "g_norm": g_n,
            "r_norm": normalize_lookup_text(man_ex.room_name),
            "t_norm": normalize_lookup_text(man_ex.teacher_name),
        })
        if ord_val:
            group_exam_ordinals.setdefault(g_n, []).append(ord_val)

    def can_schedule_exam(task, day_info, win, room_dict, effective_min_gap, effective_max_per_day):
        d_str = day_info["date_str"]
        ord_val = day_info["ordinal"]
        s_m, e_m = win["s_min"], win["e_min"]
        g_n = normalize_lookup_text(task["group_name"])
        r_n = normalize_lookup_text(room_dict["name"])
        t_n = normalize_lookup_text(task["teacher_name"])

        existing_ords = group_exam_ordinals.get(g_n, [])
        if sum(1 for o in existing_ords if o == ord_val) >= effective_max_per_day:
            return False
        if effective_min_gap > 0 and any(abs(ord_val - o) <= effective_min_gap for o in existing_ords):
            return False

        for b in busy_entries:
            if b["date_str"] == d_str and intervals_overlap(s_m, e_m, b["s_min"], b["e_min"]):
                if b["g_norm"] == g_n or b["r_norm"] == r_n:
                    return False
                if t_n and t_n not in ("tba", "") and b["t_norm"] == t_n:
                    return False
        return True

    def score_exam_slot(task, day_info, win, room_dict, day_idx):
        ord_val = day_info["ordinal"]
        g_n = normalize_lookup_text(task["group_name"])
        existing_ords = group_exam_ordinals.get(g_n, [])
        score = 0.0
        if existing_ords:
            min_dist = min(abs(ord_val - o) for o in existing_ords)
            score += min(min_dist, 6) * 20.0
        else:
            score -= day_idx * 1.5
        total_on_date = sum(1 for b in busy_entries if b["date_str"] == day_info["date_str"])
        score -= total_on_date * 4.0
        if win["s_min"] <= 600:
            score += 3.0
        cap_diff = room_dict["capacity"] - task["group_size"]
        score -= (cap_diff * 0.1) if cap_diff >= 0 else (abs(cap_diff) * 2.0)
        return score

    generated_count = 0
    unplaced_tasks = []

    for task in tasks:
        placed = False
        gap_attempts = []
        for ga in [(min_days_gap, max_per_day), (max(0, min_days_gap - 1), max_per_day), (0, max_per_day), (0, max(2, max_per_day))]:
            if ga not in gap_attempts:
                gap_attempts.append(ga)

        for eff_gap, eff_max_day in gap_attempts:
            best_choice = None
            best_score = -1e9
            for d_idx, day_info in enumerate(exam_days):
                for win in daily_windows:
                    for r_dict in task["valid_rooms"]:
                        if can_schedule_exam(task, day_info, win, r_dict, eff_gap, eff_max_day):
                            sc = score_exam_slot(task, day_info, win, r_dict, d_idx)
                            if sc > best_score:
                                best_score = sc
                                best_choice = (day_info, win, r_dict)
                            break
            if best_choice:
                day_info, win, r_dict = best_choice
                g_n = normalize_lookup_text(task["group_name"])
                busy_entries.append({
                    "date_str": day_info["date_str"],
                    "ordinal": day_info["ordinal"],
                    "s_min": win["s_min"],
                    "e_min": win["e_min"],
                    "g_norm": g_n,
                    "r_norm": normalize_lookup_text(r_dict["name"]),
                    "t_norm": normalize_lookup_text(task["teacher_name"]),
                })
                group_exam_ordinals.setdefault(g_n, []).append(day_info["ordinal"])

                c_id_val = task["course_id"] or (Course.query.first().id if Course.query.first() else None)
                g_id_val = task["group_id"] or (Group.query.first().id if Group.query.first() else None)
                t_id_val = task["teacher_id"] or (User.query.filter_by(role="teacher").first().id if User.query.filter_by(role="teacher").first() else None)
                r_id_val = r_dict["id"] or (Room.query.first().id if Room.query.first() else None)
                if not (c_id_val and g_id_val and t_id_val and r_id_val):
                    continue
                db.session.add(Exam(
                    course_id=c_id_val,
                    group_id=g_id_val,
                    teacher_id=t_id_val,
                    room_id=r_id_val,
                    exam_date=day_info["date_str"],
                    start_time=win["start"],
                    end_time=win["end"],
                    exam_type=exam_type,
                    mode="smart",
                    notes=f"Auto-scheduled ({duration_min} min)",
                ))
                generated_count += 1
                placed = True
                break

        if not placed:
            unplaced_tasks.append(f"{task['course_code']} ({task['group_name']})")

    settings = get_or_create_settings()
    settings.is_exam_published = True
    db.session.add(Announcement(
        title=f"Smart Exam Schedule generated: {generated_count} {exam_type} exams scheduled ({start_dt.strftime('%d %b %Y')} - {end_dt.strftime('%d %b %Y')}).",
        announcement_type="important",
        audience="all",
        source_type="exam_schedule",
        source_id=generated_count,
    ))
    db.session.commit()

    if is_json:
        return jsonify({
            "success": True,
            "generated": generated_count,
            "preserved_manual": len(preserved_exams),
            "unplaced": unplaced_tasks,
            "message": f"Smart Exam Generator scheduled {generated_count} exams ({len(preserved_exams)} manual exams preserved).",
        })

    if unplaced_tasks:
        flash(
            f"Smart Mode generated {generated_count} exams ({len(preserved_exams)} manual kept). "
            f"{len(unplaced_tasks)} could not fit in the date window: {', '.join(unplaced_tasks[:5])}",
            "error"
        )
    else:
        flash(
            f"Smart Exam Schedule generated! {generated_count} conflict-free {exam_type} exams scheduled "
            f"({len(preserved_exams)} manual exams preserved).",
            "success"
        )
    return redirect(url_for("admin_exams"))

@app.route("/admin/exams/publish", methods=["POST"])
@role_required("admin")
def publish_exams():
    settings = get_or_create_settings()
    action = request.form.get("publish", "toggle")
    if action == "true":
        settings.is_exam_published = True
    elif action == "false":
        settings.is_exam_published = False
    else:
        settings.is_exam_published = not bool(settings.is_exam_published)
    db.session.commit()
    status_label = "published to all portals" if settings.is_exam_published else "unpublished"
    flash(f"Exam schedule is now {status_label}.", "success")
    return redirect(url_for("admin_exams"))

@app.route("/admin/exams/export")
@login_required
def export_exams_excel():
    if not EXCEL_AVAILABLE:
        flash("Excel export requires pandas and openpyxl.", "error")
        return redirect(url_for("exams_portal"))

    user = db.session.get(User, session["user_id"])
    exam_q = Exam.query
    if user and user.role == "student":
        exam_q = exam_q.filter_by(group_id=user.group_id) if user.group_id else exam_q.filter(False)
    exams = exam_q.order_by(Exam.exam_date.asc(), Exam.start_time.asc(), Exam.id.asc()).all()
    wb = openpyxl.Workbook()
    ws = wb.active; ws.title = "Exam Schedule"
    hdr_fill = PatternFill("solid", fgColor="0284C7")
    hdr_font = Font(bold=True, color="FFFFFF")
    headers = ["Date", "Day", "Start Time", "End Time", "Subject Code", "Subject Name", "Exam Type", "Group", "Group Size", "Room", "Room Capacity", "Invigilator / Teacher", "Mode", "Notes"]
    ws.append(headers)
    for cell in ws[1]:
        cell.fill = hdr_fill; cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center")
    for ex in exams:
        ws.append([
            ex.exam_date, ex.day, ex.start_time, ex.end_time,
            ex.course_code, ex.course_name, ex.exam_type,
            ex.group_name, ex.group_size, ex.room_name, ex.room_capacity,
            ex.teacher_name, (ex.mode or "manual").capitalize(), ex.notes or ""
        ])
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = max(len(str(c.value or "")) for c in col) + 4
    buf = io.BytesIO()
    wb.save(buf); buf.seek(0)
    return send_file(
        buf,
        as_attachment=True,
        download_name=f"smart_exam_schedule_{datetime.utcnow().strftime('%Y%m%d')}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

@app.route("/exams")
@login_required
def exams_portal():
    user = db.session.get(User, session["user_id"])
    if user.role == "admin" and request.args.get("view") != "portal":
        return redirect(url_for("admin_exams"))

    if user.role == "student":
        req_gid = request.args.get("group_id")
        if req_gid is not None and str(req_gid).strip() != "":
            if not str(req_gid).isdigit() or int(req_gid) != (user.group_id or -1):
                return render_forbidden_response(
                    "Access denied (BR9): Students can only view exams belonging to their own academic group."
                )

    uni = get_default_university()
    is_exam_published = get_exam_publish_status()
    scope = "my" if user.role == "student" else request.args.get("scope", "my")

    all_exams = (
        Exam.query
        .order_by(Exam.exam_date.asc(), Exam.start_time.asc(), Exam.id.asc())
        .all()
        if is_exam_published else []
    )

    my_exams = []
    student_group = None
    if is_exam_published:
        if user.role == "student":
            student_group = db.session.get(Group, user.group_id) if user.group_id else None
            my_exams = [ex for ex in all_exams if user.group_id and ex.group_id == user.group_id]
        elif user.role == "teacher":
            my_cids = {c.id for c in Course.query.filter_by(teacher_id=user.id).all()}
            my_exams = [ex for ex in all_exams if ex.teacher_id == user.id or ex.course_id in my_cids]
        else:
            my_exams = all_exams

    displayed_exams = my_exams if (user.role == "student" or scope != "all") else all_exams
    exam_dates = sorted(list({ex.exam_date for ex in displayed_exams if ex.exam_date}))
    exam_groups = sorted(list({ex.group_name for ex in displayed_exams if ex.group_name}))
    today_str = datetime.utcnow().date().isoformat()

    return render_template(
        "exams.html",
        user=user,
        uni=uni,
        exams=displayed_exams,
        my_exams_count=len(my_exams),
        all_exams_count=len(my_exams) if user.role == "student" else len(all_exams),
        scope=scope,
        is_exam_published=is_exam_published,
        student_group=student_group,
        exam_dates=exam_dates,
        exam_groups=exam_groups,
        today_str=today_str,
    )


# ─────────────── CONTEXT PROCESSORS ───────────────
@app.context_processor
def inject_globals():
    university_name = session.get("university_name")
    session_email = ""
    sidebar_counts = {}
    user = None
    if session.get("user_id"):
        user = db.session.get(User, session["user_id"])
        uni = db.session.get(University, user.university_id) if user and user.university_id else University.query.first()
        if uni:
            university_name = uni.name
            session["university_name"] = university_name
        if user:
            session_email = user.email or ""
            try:
                if user.role == "admin":
                    sidebar_counts = {
                        "students": User.query.filter_by(role="student").count(),
                        "teachers": User.query.filter_by(role="teacher").count(),
                        "courses": Course.query.count(),
                        "groups": Group.query.count(),
                        "rooms": Room.query.count(),
                        "exams": Exam.query.count(),
                        "schedule_entries": ScheduleEntry.query.count(),
                    }
                elif user.role == "teacher":
                    assigned_ids = {
                        r[0]
                        for r in db.session.query(TeachingAssignment.course_id)
                        .filter(TeachingAssignment.teacher_id == user.id)
                        .all()
                    }
                    my_courses_count = Course.query.filter(
                        db.or_(
                            Course.teacher_id == user.id,
                            Course.id.in_(assigned_ids) if assigned_ids else db.false(),
                        )
                    ).count()
                    sidebar_counts = {"my_courses": my_courses_count}
                elif user.role == "student":
                    sidebar_counts = {
                        "my_courses": Enrollment.query.filter_by(student_id=user.id).count()
                    }
            except Exception:
                sidebar_counts = {}

    return {
        "current_year": datetime.now().year,
        "session_role": session.get("role"),
        "session_name": session.get("full_name"),
        "session_email": session_email,
        "session_uni": university_name or "EMM",
        "session_avatar": session.get("avatar"),
        "default_password": DEFAULT_PASSWORD,
        "sidebar_counts": sidebar_counts,
    }


# ─────────────── INIT ───────────────
with app.app_context():
    seed_database()

def _startup_flag_default_password_users():
    """Runs off the main thread: bcrypt checks over all users are slow and must not delay startup."""
    with app.app_context():
        try:
            flag_default_password_users()
        except Exception as exc:
            db.session.rollback()
            print(f"[WARN] default-password sync failed: {exc}")


import threading
threading.Thread(target=_startup_flag_default_password_users, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
