import re
import uuid
from datetime import datetime, timezone


def utcnow():
    """Agora em UTC, sem timezone, para comparar com colunas DateTime do banco."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def format_date(date_obj):
    return str(date_obj) if date_obj else None


def calculate_percentage(part, total):
    if total == 0:
        return 0
    return round((part / total) * 100, 2)


def validate_email(email):
    return bool(email and re.match(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$", email))


def sanitize_string(s):
    return s.strip() if s else s


def generate_id():
    return str(uuid.uuid4())


def parse_date(date_string):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(date_string, fmt)
        except (ValueError, TypeError):
            continue
    return None


def is_valid_color(color):
    return bool(color and len(color) == 7 and color[0] == "#")
