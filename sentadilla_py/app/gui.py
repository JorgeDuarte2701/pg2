import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from PIL import Image, ImageTk
import cv2
import threading
import time
import os

from app.cv_stream import PoseStream
from app.rules import RuleEngine
from app.session import SessionManager
from app.auth import login
from config import CONFIG

from db.dao import init_db

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sentadilla IA – MVP Python")
        self.geometry("1100x720")
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # -------- UI --------
        self.video_label = ttk.Label(self); self.video_label.pack(side=tk.LEFT, padx=10, pady=10)

        right = ttk.Frame(self); right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.status_var = tk.StringVar(value="Estado: –")
        ttk.Label(right, textvariable=self.status_var, font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=10, pady=(10,0))

        self.msg_box = tk.Text(right, height=14, width=50); self.msg_box.pack(padx=10, pady=10)

        ctl = ttk.Frame(right); ctl.pack(fill=tk.X, padx=10)
        ttk.Button(ctl, text="Iniciar Sesión", command=self.start_session).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctl, text="Terminar Sesión", command=self.finish_session).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctl, text="Nueva Serie", command=self.new_series).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctl, text="Guardar Rep", command=self.save_rep).pack(side=tk.LEFT, padx=5)
        ttk.Button(ctl, text="Exportar CSV", command=self.export_csv).pack(side=tk.LEFT, padx=5)

        th = ttk.LabelFrame(right, text="Umbrales"); th.pack(fill=tk.X, padx=10, pady=10)
        self.th_valgus = tk.DoubleVar(value=CONFIG.thresholds.knee_valgus_deg)
        self.th_trunk  = tk.DoubleVar(value=CONFIG.thresholds.trunk_incl_deg)
        self.th_depth  = tk.DoubleVar(value=CONFIG.thresholds.target_depth_ratio)
        self._mk_slider(th, "Valgo rodilla (°)", self.th_valgus, 0, 30)
        self._mk_slider(th, "Inclinación tronco (°)", self.th_trunk, 0, 45)
        self._mk_slider(th, "Profundidad objetivo", self.th_depth, 0.7, 1.1, 0.01)

        # -------- Estado / rutas --------
        self.stream = PoseStream(CONFIG.cam_index, CONFIG.fps_smooth_alpha)
        self.rules = RuleEngine()
        self.manager = SessionManager()

        self.features = {}
        self.label = "–"
        self.msgs = []
        self.running = True

        self.current_user_id = None
        self.last_frame_bgr = None
        self.export_dir = os.path.join(CONFIG.evidence.media_root, "csv")
        self.snap_dir = None
        self.vw = None
        self.clip_end_time = 0

        os.makedirs(self.export_dir, exist_ok=True)
        os.makedirs(CONFIG.evidence.media_root, exist_ok=True)

        # Base de datos lista
        init_db()

        # Login al arrancar
        self._dialogo_login()

        threading.Thread(target=self._loop, daemon=True).start()

    # ---------- UI helpers ----------
    def _mk_slider(self, parent, text, var, frm, to, res=1.0):
        row = ttk.Frame(parent); row.pack(fill=tk.X, pady=3)
        ttk.Label(row, text=text, width=22).pack(side=tk.LEFT)
        s = ttk.Scale(row, variable=var, from_=frm, to=to, orient=tk.HORIZONTAL)
        s.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)
        e = ttk.Entry(row, textvariable=var, width=6); e.pack(side=tk.LEFT)

    def _status(self, txt): self.status_var.set(f"Estado: {txt}")

    def _log_msgs(self):
        self.msg_box.insert(tk.END, f"\n{time.strftime('%H:%M:%S')} → {self.label}:\n")
        for m in self.msgs: self.msg_box.insert(tk.END, f"  - {m}\n")
        self.msg_box.see(tk.END)

    # ---------- Login ----------
    def _dialogo_login(self):
        usuario = simpledialog.askstring("Inicio de sesión", "Usuario:")
        if not usuario:
            messagebox.showerror("Inicio de sesión", "Debes ingresar el usuario."); self.destroy(); return
        pwd = simpledialog.askstring("Inicio de sesión", "Contraseña:", show="*")
        if not pwd:
            messagebox.showerror("Inicio de sesión", "Debes ingresar la contraseña."); self.destroy(); return
        u = login(usuario, pwd)
        if not u:
            messagebox.showerror("Error de inicio de sesión", "Usuario o contraseña inválidos.")
            self.destroy(); return
        self.current_user_id = u.usuario_id
        self._status(f"Conectado: {u.nombre} {u.apellido} ({u.rol})")

    # ---------- Loop de cámara ----------
    def _loop(self):
        while self.running:
            frame, res = self.stream.get_frame()
            if frame is None:
                time.sleep(0.02); continue

            pts = self.stream.extract_points(res, frame.shape)
            if pts:
                self.features = self.stream.compute_features(pts) or {}
                # umbrales en caliente
                CONFIG.thresholds.knee_valgus_deg = float(self.th_valgus.get())
                CONFIG.thresholds.trunk_incl_deg  = float(self.th_trunk.get())
                CONFIG.thresholds.target_depth_ratio = float(self.th_depth.get())
                # evalúa
                self.label, self.msgs = self.rules.evaluate(self.features)
                frame = self.stream.draw_overlay(frame, pts, self.features, self.label, self.msgs)

            # guarda último frame (BGR) para evidencia
            self.last_frame_bgr = frame.copy()

            # snapshots automáticos si hay advertencia / riesgo
            if CONFIG.evidence.enable_snapshots and self.manager.sesion_id and self.label in ("Advertencia", "Riesgo"):
                self._save_snapshot()

            # clips opcionales
            if CONFIG.evidence.enable_clips:
                self._handle_clip(frame)

            # pinta en Tk
            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            imgtk = ImageTk.PhotoImage(Image.fromarray(img))
            self.video_label.configure(image=imgtk)
            self._imgtk = imgtk  # evita GC
            self.video_label.configure(image=self._imgtk)

    # ---------- Acciones ----------
    def start_session(self):
        try:
            if not self.current_user_id:
                self._status("Primero inicia sesión de usuario"); return
            sid = self.manager.start_session(usuario_id=self.current_user_id)
            self.snap_dir = None  # nueva carpeta por sesión
            self._status(f"Sesión iniciada (ID {sid})")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def finish_session(self):
        try:
            self.manager.finish_session()
            self._status("Sesión terminada")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def new_series(self):
        try:
            if not self.manager.sesion_id:
                self._status("Primero inicia una sesión"); return
            sid = self.manager.start_serie(numero_serie=1)
            self._status(f"Serie creada (ID {sid})")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def save_rep(self):
        try:
            if not self.manager.serie_id:
                self._status("Crea una serie antes de guardar rep"); return
            rep_id = self.manager.save_rep(self.features, self.label)
            self._status(f"Repetición guardada (ID {rep_id})")
            for m in self.msgs:
                self.manager.save_alert(mensaje=m, rep_id=rep_id)
            self._log_msgs()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def export_csv(self):
        try:
            if not self.manager.sesion_id:
                messagebox.showwarning("Exportar CSV", "No hay sesión activa. Inicia una sesión primero.")
                return
            path = self.manager.export_session_csv(self.manager.sesion_id, self.export_dir)
            messagebox.showinfo("Exportar CSV", f"Datos exportados a:\n{path}")
        except Exception as e:
            messagebox.showerror("Exportar CSV", str(e))

    # ---------- Evidencia ----------
    def _save_snapshot(self):
        try:
            if self.last_frame_bgr is None:
                return
            if not self.snap_dir:
                self.snap_dir = os.path.join(CONFIG.evidence.media_root, f"sesion_{self.manager.sesion_id}")
                os.makedirs(self.snap_dir, exist_ok=True)
            fname = os.path.join(self.snap_dir, f"frame_{int(time.time())}.jpg")
            # evita guardar 20 imágenes iguales en 1s (simple rate limit)
            if not os.path.exists(fname):
                cv2.imwrite(fname, self.last_frame_bgr)
        except Exception as e:
            print("Snapshot error:", e)

    def _handle_clip(self, frame):
        now = time.time()
        if self.label == "Riesgo" and self.manager.sesion_id:
            if self.vw is None:
                if not self.snap_dir:
                    self.snap_dir = os.path.join(CONFIG.evidence.media_root, f"sesion_{self.manager.sesion_id}")
                    os.makedirs(self.snap_dir, exist_ok=True)
                h, w = frame.shape[:2]
                fourcc = cv2.VideoWriter_fourcc(*"mp4v")  # type: ignore[attr-defined]
                clip_name = os.path.join(self.snap_dir, f"clip_{int(now)}.mp4")
                self.vw = cv2.VideoWriter(clip_name, fourcc, 20, (w, h))
                self.clip_end_time = now + CONFIG.evidence.clip_seconds
        if self.vw is not None:
            self.vw.write(frame)
            if time.time() >= self.clip_end_time:
                self.vw.release(); self.vw = None

    # ---------- Cierre ----------
    def on_close(self):
        self.running = False
        try:
            self.stream.release()
        except:
            pass
        if self.vw is not None:
            try: self.vw.release()
            except: pass
        self.destroy()
