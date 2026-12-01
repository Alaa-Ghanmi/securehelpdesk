"""Diagnostic page left enabled.

VULN-04 (Security misconfiguration) - INTENTIONAL,
see security/04-misconfiguration.md.
"""
import platform

from flask import Blueprint, current_app, jsonify

bp = Blueprint("debug", __name__)


@bp.get("/debug/config")
def show_config():
    # VULN-04: no authentication, and secrets are returned to anyone.
    return jsonify(
        python_version=platform.python_version(),
        platform=platform.platform(),
        secret_key=current_app.config["SECRET_KEY"],
        database_url=current_app.config["SQLALCHEMY_DATABASE_URI"],
    )
