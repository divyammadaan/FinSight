# settings.py
# -----------------------------------------------
# Secrets and keys come from environment variables, never from code.
# -----------------------------------------------
import os
import secrets

# Signs login tokens. If not set, a random one is made at startup
# (fine for a demo: users just log in again after a restart).
SECRET_KEY = os.getenv("JWT_SECRET") or secrets.token_urlsafe(32)
ALGORITHM = "HS256"

# Optional. Without it the route optimizer uses its Haversine fallback.
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

# Demo admin login shown on the login page.
DEMO_ADMIN_USER = os.getenv("DEMO_ADMIN_USER", "admin")
DEMO_ADMIN_PASSWORD = os.getenv("DEMO_ADMIN_PASSWORD", "admin123")

# Comma-separated list of allowed frontend origins, or * for any.
CORS_ORIGINS = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]
