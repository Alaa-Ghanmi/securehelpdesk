"""Entry point used by `flask --app wsgi` and by gunicorn."""
from dotenv import load_dotenv

load_dotenv()  # reads .env when present; real environment variables win

from app import create_app  # noqa: E402

app = create_app()
