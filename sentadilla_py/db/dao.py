# db/dao.py
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from .models import User, Role

def get_user_by_username_or_email(db: Session, identifier: str):
    stmt = select(User).where(or_(User.username == identifier, User.email == identifier))
    return db.execute(stmt).scalars().first()

def create_user(db: Session, username: str, email: str, password_hash: str, role: Role = Role.USER):
    user = User(username=username, email=email, password_hash=password_hash, role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def list_users(db: Session):
    return db.query(User).all()
