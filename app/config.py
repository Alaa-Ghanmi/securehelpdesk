"""Runtime configuration. Every value that varies or is secret comes from the environment."""
import os


def _required(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing environment variable {name}. See README.md.")
    return value


def load_config():
    # Safety latch: this application is vulnerable on purpose, so it refuses to
    # start unless the operator explicitly acknowledges it.
    if os.environ.get("LAB_MODE") != "1":
        raise RuntimeError(
            "This application is INTENTIONALLY VULNERABLE. "
            "Set LAB_MODE=1 to run it, on your own machine only."
        )
    return {
        "SECRET_KEY": _required("SECRET_KEY"),
        "SQLALCHEMY_DATABASE_URI": _required("DATABASE_URL"),
        # Only answer to local host names (limits accidental exposure).
        "TRUSTED_HOSTS": ["localhost", "127.0.0.1"],
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        # The lab has its own cookie name so it does not clash with other local apps.
        "SESSION_COOKIE_NAME": "helpdesk_lab_session",
        "MAX_CONTENT_LENGTH": 64 * 1024,
    }
