"""
Email Warmup — Web UI

Flask application providing a browser-based interface for the email warmup tool.
Wraps existing CLI modules: state, schedule, content, sender.
"""

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify,
)
from datetime import date
import os

import state
import schedule
import content
import sender

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "warmup-dev-key-change-in-prod")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _account_summary(config: dict) -> dict:
    """Build a display-ready summary dict from an account config."""
    email = config["email"]
    init_date_str = config.get("init_date")
    log = config.get("log", {})
    today = date.today()

    if init_date_str:
        init_date = date.fromisoformat(init_date_str)
        day = schedule.day_number(init_date, today)
        target = schedule.emails_for_day(day)
        status = schedule.account_status(init_date, log, today)
        sent_today_flag = schedule.already_sent_today(log, today)
        tip = schedule.tip_for_day(day)
    else:
        day = 0
        target = 0
        status = "not started"
        sent_today_flag = False
        tip = ""

    sent_today = log.get(today.isoformat(), 0)
    total_sent = sum(log.values())

    # Phase info
    if day <= 7:
        phase, phase_name = 1, "Foundation"
    elif day <= 14:
        phase, phase_name = 2, "Ramp Up"
    elif day <= 21:
        phase, phase_name = 3, "Scale"
    elif day <= 30:
        phase, phase_name = 4, "Full Volume"
    else:
        phase, phase_name = 4, "Complete"

    progress_pct = min(100, round((day / 30) * 100)) if day > 0 else 0

    return {
        "email": email,
        "smtp_host": config.get("smtp_host", ""),
        "day": day,
        "target": target,
        "status": status,
        "sent_today": sent_today,
        "sent_today_flag": sent_today_flag,
        "total_sent": total_sent,
        "tip": tip,
        "phase": phase,
        "phase_name": phase_name,
        "progress": progress_pct,
        "seed_count": len(config.get("seed_list", [])),
        "init_date": init_date_str or "",
        "log": log,
        "seed_list": config.get("seed_list", []),
    }


# ---------------------------------------------------------------------------
# Routes — Pages
# ---------------------------------------------------------------------------


@app.route("/")
def dashboard():
    configs = state.list_accounts()
    accounts = [_account_summary(c) for c in configs]
    return render_template("dashboard.html", accounts=accounts)


@app.route("/accounts/new")
def add_account():
    return render_template("add_account.html")


@app.route("/accounts", methods=["POST"])
def create_account():
    email_addr = request.form.get("email", "").strip()
    smtp_host = request.form.get("smtp_host", "").strip()
    smtp_port = request.form.get("smtp_port", "587")
    smtp_mode = request.form.get("smtp_mode", "starttls")
    password = request.form.get("password", "")
    seed_text = request.form.get("seed_list", "").strip()

    # Validate
    errors = []
    if not email_addr:
        errors.append("Email address is required.")
    if not smtp_host:
        errors.append("SMTP host is required.")
    if not password:
        errors.append("Password is required.")
    if not seed_text:
        errors.append("At least one seed email is required.")

    try:
        port = int(smtp_port)
    except ValueError:
        errors.append("SMTP port must be a number.")
        port = 587

    if errors:
        for e in errors:
            flash(e, "error")
        return redirect(url_for("add_account"))

    seeds = [
        s.strip()
        for s in seed_text.replace("\n", ",").split(",")
        if s.strip() and "@" in s.strip()
    ]
    if not seeds:
        flash("Please provide valid seed email addresses.", "error")
        return redirect(url_for("add_account"))

    config = {
        "email": email_addr,
        "smtp_host": smtp_host,
        "smtp_port": port,
        "smtp_mode": smtp_mode,
        "password_b64": state.encode_password(password),
        "seed_list": seeds,
        "init_date": date.today().isoformat(),
        "log": {},
    }

    state.save_config(config)
    flash(f"Account {email_addr} added successfully!", "success")
    return redirect(url_for("dashboard"))


@app.route("/accounts/<path:email>")
def account_detail(email):
    config = state.load_config(email)
    if not config:
        flash("Account not found.", "error")
        return redirect(url_for("dashboard"))

    account = _account_summary(config)

    # Build schedule reference for all 30 days
    schedule_data = [
        {"day": d, "target": schedule.emails_for_day(d)} for d in range(1, 31)
    ]

    # Build send history from log
    init_date_str = config.get("init_date", date.today().isoformat())
    init_dt = date.fromisoformat(init_date_str)
    log = config.get("log", {})

    send_history = []
    for date_str in sorted(log.keys()):
        day_num = schedule.day_number(init_dt, date.fromisoformat(date_str))
        send_history.append(
            {
                "date": date_str,
                "day": day_num,
                "sent": log[date_str],
                "target": schedule.emails_for_day(day_num),
            }
        )

    return render_template(
        "account_detail.html",
        account=account,
        schedule_data=schedule_data,
        send_history=send_history,
    )


# ---------------------------------------------------------------------------
# Routes — Actions (AJAX + form POST)
# ---------------------------------------------------------------------------


@app.route("/accounts/<path:email>/run", methods=["POST"])
def run_warmup(email):
    config = state.load_config(email)
    if not config:
        return jsonify({"error": "Account not found"}), 404

    today = date.today()
    init_date = date.fromisoformat(config["init_date"])
    log = config.get("log", {})
    day = schedule.day_number(init_date, today)

    if day > 30:
        return jsonify({"error": "Account is fully warmed up!", "status": "warmed"})

    force = False
    if request.is_json:
        force = request.json.get("force", False)

    if schedule.already_sent_today(log, today) and not force:
        return jsonify(
            {
                "status": "already_sent",
                "message": "Already sent today. Use force to send again.",
                "sent_today": log.get(today.isoformat(), 0),
            }
        )

    target = schedule.emails_for_day(day)
    batch = content.get_batch(target)
    seeds = config.get("seed_list", [])

    sent = 0
    errors = []

    for i, (subject, body) in enumerate(batch):
        to_addr = seeds[i % len(seeds)]
        try:
            sender.send_one(config, to_addr, subject, body)
            sent += 1
        except sender.SendError as e:
            errors.append(str(e))
            break

    if sent > 0:
        state.log_send(email, today.isoformat(), sent)

    return jsonify(
        {
            "status": "success" if not errors else "partial",
            "sent": sent,
            "target": target,
            "day": day,
            "errors": errors,
        }
    )


@app.route("/accounts/<path:email>/delete", methods=["POST"])
def delete_account(email):
    state.delete_config(email)
    flash(f"Account {email} has been removed.", "success")
    return redirect(url_for("dashboard"))


# ---------------------------------------------------------------------------
# API — JSON endpoints for AJAX polling
# ---------------------------------------------------------------------------


@app.route("/api/accounts")
def api_accounts():
    configs = state.list_accounts()
    summaries = []
    for c in configs:
        s = _account_summary(c)
        # Strip sensitive fields
        s.pop("log", None)
        s.pop("seed_list", None)
        summaries.append(s)
    return jsonify(summaries)


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
