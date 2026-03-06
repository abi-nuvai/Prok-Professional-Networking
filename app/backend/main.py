from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv

from config import Config
from models import db
from models.user import User  # noqa: F401  (imported for table creation)
from api import (
  auth_bp,
  profile_bp,
  posts_bp,
  feed_bp,
  jobs_bp,
  messaging_bp,
)

# Load environment variables
load_dotenv()


def create_app() -> Flask:
  """Application factory function."""
  app = Flask(__name__)
  app.config.from_object(Config)

  # Extensions
  CORS(
    app,
    resources={r"/*": {"origins": ["http://localhost:5173", "http://localhost:3000"]}},
  )
  db.init_app(app)
  JWTManager(app)

  # Blueprints
  app.register_blueprint(auth_bp)
  app.register_blueprint(profile_bp, url_prefix="/api")
  app.register_blueprint(posts_bp, url_prefix="/api")
  app.register_blueprint(feed_bp, url_prefix="/api")
  app.register_blueprint(jobs_bp, url_prefix="/api")
  app.register_blueprint(messaging_bp, url_prefix="/api")

  # Create tables (for development/demo; in production prefer Flask-Migrate)
  with app.app_context():
    db.create_all()

  return app


app = create_app()


if __name__ == "__main__":
  import os
  port = int(os.environ.get("PORT", 5000))
  app.run(debug=True, port=port)
