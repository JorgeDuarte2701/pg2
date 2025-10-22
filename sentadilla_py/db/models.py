from sqlalchemy.orm import declarative_base, Mapped, mapped_column
from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, Boolean
from datetime import datetime

Base = declarative_base()

class Usuario(Base):
    __tablename__ = "Usuarios"
    usuario_id: Mapped[int] = mapped_column("UsuarioId", Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column("Nombre", String(80), nullable=False)
    apellido: Mapped[str] = mapped_column("Apellido", String(80), nullable=False)
    rol: Mapped[str] = mapped_column("Rol", String(20), nullable=False, default="Usuario")
    username: Mapped[str] = mapped_column("Username", String(60), nullable=False)
    hash_password: Mapped[str | None] = mapped_column("HashPassword", String(200), default=None)
    creado_en: Mapped[datetime] = mapped_column("FechaCreacion", DateTime, default=datetime.utcnow)

class Perfil(Base):
    __tablename__ = "Perfiles"
    perfil_id: Mapped[int] = mapped_column("PerfilId", Integer, primary_key=True, autoincrement=True)
    usuario_id: Mapped[int] = mapped_column("UsuarioId", ForeignKey("Usuarios.UsuarioId"), nullable=False)
    altura_cm: Mapped[float] = mapped_column("AlturaCm", Float, default=170.0)
    peso_kg: Mapped[float] = mapped_column("PesoKg", Float, default=70.0)
    nivel: Mapped[str] = mapped_column("Nivel", String(30), default="Intermedio")

class Sesion(Base):
    __tablename__ = "Sesiones"
    sesion_id: Mapped[int] = mapped_column("SesionId", Integer, primary_key=True, autoincrement=True)
    usuario_id: Mapped[int] = mapped_column("UsuarioId", ForeignKey("Usuarios.UsuarioId"), nullable=False)
    fecha_inicio: Mapped[datetime] = mapped_column("FechaInicio", DateTime, default=datetime.utcnow)
    fecha_fin: Mapped[datetime] = mapped_column("FechaFin", DateTime, default=None)
    dispositivo: Mapped[str] = mapped_column("Dispositivo", String(80), default="PC-Local")
    resultado_global: Mapped[str] = mapped_column("ResultadoGlobal", String(20), default=None)
    notas: Mapped[str] = mapped_column("Notas", String(400), default=None)

class Serie(Base):
    __tablename__ = "Series"
    serie_id: Mapped[int] = mapped_column("SerieId", Integer, primary_key=True, autoincrement=True)
    sesion_id: Mapped[int] = mapped_column("SesionId", ForeignKey("Sesiones.SesionId"), nullable=False)
    numero_serie: Mapped[int] = mapped_column("NumeroSerie", Integer, nullable=False)
    repeticiones_objetivo: Mapped[int] = mapped_column("RepeticionesObjetivo", Integer, default=10)
    carga_kg: Mapped[float] = mapped_column("CargaKg", Float, default=0.0)

class Repeticion(Base):
    __tablename__ = "Repeticiones"
    rep_id: Mapped[int] = mapped_column("RepId", Integer, primary_key=True, autoincrement=True)
    serie_id: Mapped[int] = mapped_column("SerieId", ForeignKey("Series.SerieId"), nullable=False)
    numero_rep: Mapped[int] = mapped_column("NumeroRep", Integer, nullable=False)
    profundidad_ratio: Mapped[float] = mapped_column("ProfundidadRatio", Float)
    inclinacion_tronco: Mapped[float] = mapped_column("InclinacionTronco", Float)
    valgo_rodilla: Mapped[float] = mapped_column("ValgoRodilla", Float)
    vel_exc: Mapped[float] = mapped_column("VelExc", Float)
    vel_conc: Mapped[float] = mapped_column("VelConc", Float)
    etiqueta: Mapped[str] = mapped_column("Etiqueta", String(20))
    timestamp: Mapped[datetime] = mapped_column("Timestamp", DateTime, default=datetime.utcnow)

class Metrica(Base):
    __tablename__ = "Metricas"
    metrica_id: Mapped[int] = mapped_column("MetricaId", Integer, primary_key=True, autoincrement=True)
    rep_id: Mapped[int] = mapped_column("RepId", ForeignKey("Repeticiones.RepId"), nullable=False)
    nombre: Mapped[str] = mapped_column("Nombre", String(60))
    valor: Mapped[float] = mapped_column("Valor", Float)
    unidad: Mapped[str] = mapped_column("Unidad", String(20))

class Alerta(Base):
    __tablename__ = "Alertas"
    alerta_id: Mapped[int] = mapped_column("AlertaId", Integer, primary_key=True, autoincrement=True)
    rep_id: Mapped[int] = mapped_column("RepId", ForeignKey("Repeticiones.RepId"), default=None)
    sesion_id: Mapped[int] = mapped_column("SesionId", ForeignKey("Sesiones.SesionId"), default=None)
    tipo: Mapped[str] = mapped_column("Tipo", String(60))
    severidad: Mapped[str] = mapped_column("Severidad", String(20))
    mensaje: Mapped[str] = mapped_column("Mensaje", String(200))
    atendida: Mapped[bool] = mapped_column("Atendida", Boolean, default=False)
    timestamp: Mapped[datetime] = mapped_column("Timestamp", DateTime, default=datetime.utcnow)
# db/models.py
from datetime import datetime
from enum import Enum
from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, Enum as SAEnum, JSON, ForeignKey
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Role(str, Enum):
    ADMIN = "ADMIN"
    USER = "USER"
    GUEST = "GUEST"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SAEnum(Role), default=Role.USER, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

# Dejado listo para etapas futuras (histórico de posturas)
class PostureEvent(Base):
    __tablename__ = "posture_events"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    level = Column(String(20))  # "bad" | "critical"
    details = Column(JSON)      # ángulos, joints, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
