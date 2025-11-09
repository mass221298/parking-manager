from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from werkzeug.security import generate_password_hash
from .models import User
from . import db

auth_bp = Blueprint("auth", __name__, template_folder="../templates")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("ui.dashboard"))
        flash("Identifiants invalides.", "danger")
    return render_template("login.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    # Optionnel: simple inscription supplémentaire
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not email or not password:
            flash("Email et mot de passe requis.", "warning")
        elif User.query.filter_by(email=email).first():
            flash("Un utilisateur avec cet email existe déjà.", "warning")
        else:
            u = User(email=email, password_hash=generate_password_hash(password))
            db.session.add(u)
            db.session.commit()
            flash("Compte créé, vous pouvez vous connecter.", "success")
            return redirect(url_for("auth.login"))
    return render_template("register.html")
