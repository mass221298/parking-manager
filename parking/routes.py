from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required
from .models import ParkingLot, Ticket
from .utils import compute_amount
from . import db

ui_bp = Blueprint("ui", __name__, template_folder="../templates")
api_bp = Blueprint("api", __name__)

@ui_bp.route("/")
@login_required
def dashboard():
    lots = ParkingLot.query.order_by(ParkingLot.created_at.desc()).all()
    # KPIs
    open_tickets = Ticket.query.filter(Ticket.ended_at.is_(None)).all()
    today = datetime.utcnow().date()
    today_revenue = db.session.query(db.func.sum(Ticket.amount)).filter(
        Ticket.ended_at.isnot(None),
        db.func.date(Ticket.ended_at) == today
    ).scalar() or 0.0
    return render_template("dashboard.html", lots=lots, open_tickets=open_tickets, today_revenue=today_revenue)

# Lots CRUD
@ui_bp.route("/lots")
@login_required
def lots_list():
    lots = ParkingLot.query.order_by(ParkingLot.created_at.desc()).all()
    return render_template("lots.html", lots=lots)

@ui_bp.route("/lots/new", methods=["POST"])
@login_required
def lots_new():
    name = request.form.get("name","").strip()
    capacity = int(request.form.get("capacity", "0") or 0)
    rate = float(request.form.get("hourly_rate", "0") or 0)
    if not name or capacity <= 0 or rate < 0:
        flash("Données invalides.", "warning")
        return redirect(url_for("ui.lots_list"))
    lot = ParkingLot(name=name, capacity=capacity, hourly_rate=rate)
    db.session.add(lot)
    db.session.commit()
    flash("Parking créé.", "success")
    return redirect(url_for("ui.lots_list"))

@ui_bp.route("/lots/<int:lot_id>/delete", methods=["POST"])
@login_required
def lots_delete(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    if Ticket.query.filter_by(lot_id=lot.id, ended_at=None).count() > 0:
        flash("Impossible de supprimer : tickets ouverts.", "danger")
        return redirect(url_for("ui.lots_list"))
    db.session.delete(lot)
    db.session.commit()
    flash("Parking supprimé.", "success")
    return redirect(url_for("ui.lots_list"))

# Tickets
@ui_bp.route("/tickets/new", methods=["POST"])
@login_required
def ticket_new():
    lot_id = int(request.form.get("lot_id"))
    plate = request.form.get("plate","").upper().strip()
    if not plate:
        flash("Plaque requise.", "warning")
        return redirect(url_for("ui.dashboard"))
    lot = ParkingLot.query.get_or_404(lot_id)
    # capacity check
    open_count = Ticket.query.filter_by(lot_id=lot.id, ended_at=None).count()
    if open_count >= lot.capacity:
        flash("Parking plein.", "danger")
        return redirect(url_for("ui.dashboard"))
    t = Ticket(lot_id=lot.id, plate=plate)
    db.session.add(t)
    db.session.commit()
    flash("Ticket créé (entrée).", "success")
    return redirect(url_for("ui.dashboard"))

@ui_bp.route("/tickets/<int:tid>/close", methods=["POST"])
@login_required
def ticket_close(tid):
    t = Ticket.query.get_or_404(tid)
    if not t.is_open():
        flash("Ticket déjà clôturé.", "warning")
        return redirect(url_for("ui.dashboard"))
    now = datetime.utcnow()
    amount = compute_amount(t.started_at, now, t.lot.hourly_rate)
    t.ended_at = now
    t.amount = amount
    t.paid = True
    db.session.commit()
    flash(f"Ticket clôturé. Montant: {amount:.2f} €", "success")
    return redirect(url_for("ui.dashboard"))

@ui_bp.route("/tickets/<int:tid>/delete", methods=["POST"])
@login_required
def ticket_delete(tid):
    t = Ticket.query.get_or_404(tid)
    db.session.delete(t)
    db.session.commit()
    flash("Ticket supprimé.", "success")
    return redirect(url_for("ui.dashboard"))

# API JSON
@api_bp.get("/lots")
def api_lots():
    lots = ParkingLot.query.all()
    return jsonify([{"id": l.id, "name": l.name, "capacity": l.capacity, "hourly_rate": l.hourly_rate} for l in lots])

@api_bp.get("/tickets")
def api_tickets():
    status = request.args.get("status")
    q = Ticket.query
    if status == "open":
        q = q.filter(Ticket.ended_at.is_(None))
    elif status == "closed":
        q = q.filter(Ticket.ended_at.isnot(None))
    tickets = q.order_by(Ticket.started_at.desc()).all()
    def serialize(t):
        return {
            "id": t.id,
            "lot_id": t.lot_id,
            "lot_name": t.lot.name if t.lot else None,
            "plate": t.plate,
            "started_at": t.started_at.isoformat(),
            "ended_at": t.ended_at.isoformat() if t.ended_at else None,
            "amount": t.amount,
            "paid": t.paid,
        }
    return jsonify([serialize(t) for t in tickets])

@api_bp.post("/tickets")
def api_ticket_new():
    data = request.get_json(force=True, silent=True) or {}
    lot_id = int(data.get("lot_id", 0))
    plate = (data.get("plate") or "").upper().strip()
    if not (lot_id and plate):
        return jsonify({"error": "lot_id et plate requis"}), 400
    lot = ParkingLot.query.get(lot_id)
    if not lot:
        return jsonify({"error": "lot introuvable"}), 404
    open_count = Ticket.query.filter_by(lot_id=lot.id, ended_at=None).count()
    if open_count >= lot.capacity:
        return jsonify({"error": "parking plein"}), 409
    t = Ticket(lot_id=lot.id, plate=plate)
    db.session.add(t)
    db.session.commit()
    return jsonify({"id": t.id, "message": "ticket créé"}), 201

@api_bp.post("/tickets/<int:tid>/close")
def api_ticket_close(tid):
    t = Ticket.query.get_or_404(tid)
    if not t.is_open():
        return jsonify({"error": "déjà clôturé"}), 400
    now = datetime.utcnow()
    amount = compute_amount(t.started_at, now, t.lot.hourly_rate)
    t.ended_at = now
    t.amount = amount
    t.paid = True
    db.session.commit()
    return jsonify({"id": t.id, "amount": amount, "message": "ticket clôturé"}), 200
