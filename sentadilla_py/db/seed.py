# db/seed.py
from sqlalchemy.orm import Session
from passlib.hash import argon2
from . import SessionLocal, init_db
from .dao import get_user_by_username_or_email, create_user
from .models import Role

def seed_admin():
    init_db()
    with SessionLocal() as db:  # type: Session
        if not get_user_by_username_or_email(db, "admin"):
            create_user(db, "admin", "admin@example.com", argon2.hash("admin123"), Role.ADMIN)
        if not get_user_by_username_or_email(db, "invitado1"):
            create_user(db, "invitado1", "invitado1@example.com", argon2.hash("guest"), Role.GUEST)
    print("Seed listo: admin/admin123, invitado1/guest")
