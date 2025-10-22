from sqlalchemy.orm import Session
from db.dao import SessionLocal
from db.models import Sesion, Serie, Repeticion, Metrica, Alerta, Usuario
from datetime import datetime
import pandas as pd
import os

class SessionManager:
    def __init__(self):
        self.db: Session | None = None
        self.sesion_id: int | None = None
        self.serie_id: int | None = None
        self.rep_counter = 0

    def open(self):
        if not self.db:
            self.db = SessionLocal()

    def close(self):
        if self.db:
            self.db.close()
            self.db = None

    def start_session(self, usuario_id=1):
        self.open()
        s = Sesion(usuario_id=usuario_id, fecha_inicio=datetime.utcnow())
        self.db.add(s); self.db.commit(); self.db.refresh(s)
        self.sesion_id = s.sesion_id
        self.rep_counter = 0
        return s.sesion_id

    def finish_session(self):
        if not self.db or not self.sesion_id:
            return
        s = self.db.get(Sesion, self.sesion_id)
        if s:
            s.fecha_fin = datetime.utcnow()
            self.db.commit()

    def start_serie(self, numero_serie=1, repeticiones_objetivo=10, carga_kg=0.0):
        if not self.db or not self.sesion_id:
            return None
        serie = Serie(sesion_id=self.sesion_id, numero_serie=numero_serie,
                      repeticiones_objetivo=repeticiones_objetivo, carga_kg=carga_kg)
        self.db.add(serie); self.db.commit(); self.db.refresh(serie)
        self.serie_id = serie.serie_id
        self.rep_counter = 0
        return self.serie_id

    def save_rep(self, features: dict, label: str):
        if not self.db or not self.serie_id:
            return None
        self.rep_counter += 1
        rep = Repeticion(
            serie_id=self.serie_id,
            numero_rep=self.rep_counter,
            profundidad_ratio=features.get('depth_ratio', 0.0),
            inclinacion_tronco=features.get('trunk_incl', 0.0),
            valgo_rodilla=max(features.get('knee_valgus_L', 0.0), features.get('knee_valgus_R', 0.0)),
            vel_exc=0.0, vel_conc=0.0,
            etiqueta=label
        )
        self.db.add(rep); self.db.commit(); self.db.refresh(rep)
        for k,v in features.items():
            m = Metrica(rep_id=rep.rep_id, nombre=k, valor=float(v), unidad="u")
            self.db.add(m)
        self.db.commit()
        return rep.rep_id

    def save_alert(self, mensaje: str, severidad="Media", rep_id=None):
        if not self.db or not self.sesion_id:
            return
        a = Alerta(rep_id=rep_id, sesion_id=self.sesion_id, tipo="Regla", severidad=severidad, mensaje=mensaje)
        self.db.add(a); self.db.commit()

    # ---------- Exportar CSV ----------
    def export_session_csv(self, sesion_id: int, out_folder: str) -> str:
        os.makedirs(out_folder, exist_ok=True)
        db: Session = self.db or SessionLocal()

        ses = db.get(Sesion, sesion_id)
        if not ses:
            raise ValueError("Sesión no encontrada.")
        user = db.get(Usuario, ses.usuario_id)

        series = db.query(Serie).filter(Serie.sesion_id == sesion_id).all()
        reps, mets = [], []

        for se in series:
            _reps = db.query(Repeticion).where(Repeticion.serie_id == se.serie_id).all()
            for r in _reps:
                reps.append({
                    "SesionId": sesion_id,
                    "SerieId": se.serie_id,
                    "NumeroSerie": se.numero_serie,
                    "RepId": r.rep_id,
                    "NumeroRep": r.numero_rep,
                    "ProfundidadRatio": r.profundidad_ratio,
                    "InclinacionTronco": r.inclinacion_tronco,
                    "ValgoRodilla": r.valgo_rodilla,
                    "VelExc": r.vel_exc,
                    "VelConc": r.vel_conc,
                    "Etiqueta": r.etiqueta,
                    "Timestamp": r.timestamp,
                    "UsuarioId": ses.usuario_id,
                    "Usuario": f"{user.nombre} {user.apellido}" if user else None
                })
                _mets = db.query(Metrica).where(Metrica.rep_id == r.rep_id).all()
                for m in _mets:
                    mets.append({"RepId": r.rep_id, "Nombre": m.nombre, "Valor": m.valor, "Unidad": m.unidad})

        df_reps = pd.DataFrame(reps)
        df_mets = pd.DataFrame(mets)

        base = os.path.join(out_folder, f"sesion_{sesion_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        rep_path = base + "_reps.csv"
        met_path = base + "_metricas.csv"

        df_reps.to_csv(rep_path, index=False, encoding="utf-8")
        if not df_mets.empty:
            df_mets.to_csv(met_path, index=False, encoding="utf-8")

        return rep_path
