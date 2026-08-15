import sys
import os

# Biar Python bisa nemuin folder backend/app dari lokasi api/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.main import app  # noqa: E402

# Vercel otomatis detect variable "app" ini sebagai ASGI application