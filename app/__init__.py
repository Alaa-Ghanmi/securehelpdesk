"""Application factory.

Corrected version of the laboratory (the four initial flaws are fixed).
This does not mean the application is secure: keep it local.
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

    from . import admin, auth, cli, models, tickets

    app.register_blueprint(auth.bp)
    app.register_blueprint(tickets.bp)
    app.register_blueprint(admin.bp)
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

    @app.after_request
    def security_headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; object-src 'none'; "
            "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        return response

    return app
