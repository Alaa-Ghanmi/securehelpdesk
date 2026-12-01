"""Application factory.

WARNING: educational laboratory containing intentional vulnerabilities.
Never deploy it on a public or shared network.
"""
from flask import Flask, redirect, render_template, url_for
from flask_login import current_user

from .config import load_config
from .extensions import csrf, db, login_manager


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.update(load_config())
    app.config.update(overrides or {})

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"

    from . import admin, auth, cli, debug, models, tickets

    app.register_blueprint(auth.bp)
    app.register_blueprint(tickets.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(debug.bp)  # VULN-04, see debug.py
    cli.register(app)

    @app.context_processor
    def inject_choices():
        return {
            "STATUS_LABELS": models.STATUS_LABELS,
            "PRIORITY_LABELS": models.PRIORITY_LABELS,
        }

    @app.get("/")
    def index():
        endpoint = "tickets.list_tickets" if current_user.is_authenticated else "auth.login"
        return redirect(url_for(endpoint))

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("error.html", code=403, message="Access denied."), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, message="Page not found."), 404

    # VULN-04 (Security misconfiguration): no security headers are added
    # (no Content-Security-Policy, X-Frame-Options, X-Content-Type-Options...).
    # See security/04-misconfiguration.md.

    return app
