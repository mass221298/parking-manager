import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    load_dotenv()
    app = Flask(__name__, template_folder="../templates", static_folder="../static")

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")

    # ✅ Base SQLite dans le dossier principal (pas d’instance)
    db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "parking.db"))
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    from .models import User
    with app.app_context():
        db.create_all()
        # ✅ Création de l’admin par défaut
        if User.query.count() == 0:
            email = os.getenv("DEFAULT_ADMIN_EMAIL", "admin@example.com")
            pwd = os.getenv("DEFAULT_ADMIN_PASSWORD", "admin123")
            admin = User(email=email, password_hash=generate_password_hash(pwd))
            db.session.add(admin)
            db.session.commit()
            print(f"[INFO] Admin créé : {email} / {pwd}")

    # Blueprints
    from .routes import ui_bp, api_bp
    from .auth import auth_bp
    app.register_blueprint(ui_bp)
    app.register_blueprint(api_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/auth")

    return app

