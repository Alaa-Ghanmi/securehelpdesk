"""Create a .env file with random laboratory secrets (never committed to Git)."""
import secrets
from pathlib import Path

path = Path(__file__).with_name(".env")
if path.exists():
    raise SystemExit(".env already exists: delete it first to generate new values.")

db_password = secrets.token_hex(16)
admin_password = secrets.token_hex(16)
base = f"postgresql+psycopg://helpdesk:{db_password}@localhost:5432"
path.write_text(
    "LAB_MODE=1\n"
    f"SECRET_KEY={secrets.token_hex(32)}\n"
    f"SEED_PASSWORD=Lab-{secrets.token_hex(6)}\n"
    f"POSTGRES_ADMIN_PASSWORD={admin_password}\n"
    f"DB_PASSWORD={db_password}\n"
    f"DATABASE_URL={base}/helpdesk\n"
    f"TEST_DATABASE_URL={base}/helpdesk_test\n",
    encoding="utf-8",
)
path.chmod(0o600)
print("Created .env. SEED_PASSWORD in that file is the password of the demo accounts.")
