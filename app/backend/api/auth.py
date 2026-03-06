from http import HTTPStatus
import re

from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token

from models import db
from models.user import User


auth_bp = Blueprint("auth", __name__)


PASSWORD_REGEX = re.compile(
  r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$"
)


def _validate_password(password: str) -> bool:
  """Enforce basic password complexity rules."""
  return bool(PASSWORD_REGEX.match(password or ""))


@auth_bp.route("/auth/signup", methods=["POST"])
@auth_bp.route("/api/signup", methods=["POST"])
def signup():
  """Register a new user."""
  data = request.get_json(silent=True) or {}
  username = (data.get("username") or "").strip()
  email = (data.get("email") or "").strip().lower()
  password = data.get("password") or ""

  if not username or not email or not password:
    return (
      jsonify({"message": "username, email and password are required"}),
      HTTPStatus.BAD_REQUEST,
    )

  if not _validate_password(password):
    return (
      jsonify(
        {
          "message": (
            "Password must be at least 8 characters long and include "
            "uppercase, lowercase, and a number."
          )
        }
      ),
      HTTPStatus.BAD_REQUEST,
    )

  # Check uniqueness
  if User.query.filter_by(username=username).first() is not None:
    return (
      jsonify({"message": "Username already exists"}),
      HTTPStatus.BAD_REQUEST,
    )

  if User.query.filter_by(email=email).first() is not None:
    return (
      jsonify({"message": "Email already exists"}),
      HTTPStatus.BAD_REQUEST,
    )

  user = User(username=username, email=email)
  user.password_hash = generate_password_hash(password)

  db.session.add(user)
  db.session.commit()

  return (
    jsonify({"message": "User created successfully"}),
    HTTPStatus.CREATED,
  )


@auth_bp.route("/auth/login", methods=["POST"])
@auth_bp.route("/api/login", methods=["POST"])
def login():
  """Authenticate user and return JWT access token."""
  data = request.get_json(silent=True) or {}
  identifier = (data.get("username") or data.get("email") or "").strip()
  password = data.get("password") or ""

  if not identifier or not password:
    return (
      jsonify({"message": "username/email and password are required"}),
      HTTPStatus.BAD_REQUEST,
    )

  user = User.query.filter(
    (User.username == identifier) | (User.email == identifier.lower())
  ).first()

  if user is None or not check_password_hash(user.password_hash, password):
    return (
      jsonify({"message": "Invalid credentials"}),
      HTTPStatus.UNAUTHORIZED,
    )

  access_token = create_access_token(identity=user.id)

  return (
    jsonify(
      {
        "access_token": access_token,
        "user": {
          "id": user.id,
          "username": user.username,
          "email": user.email,
        },
      }
    ),
    HTTPStatus.OK,
  )
