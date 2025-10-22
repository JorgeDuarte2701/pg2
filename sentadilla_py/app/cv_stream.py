import cv2
import mediapipe as mp
from app.angles import trunk_inclination, knee_valgus, depth_ratio

mp_pose = mp.solutions.pose
POSE_LANDMARKS = mp_pose.PoseLandmark


class PoseStream:
    def __init__(self, cam_index=0, smooth_alpha=0.6):
        # Cámara
        self.cap = cv2.VideoCapture(cam_index)
        # MediaPipe Pose
        self.pose = mp_pose.Pose(model_complexity=1, enable_segmentation=False)
        # Suavizado exponencial
        self.alpha = smooth_alpha
        self.smoothed = {}

    def release(self):
        try:
            if self.cap:
                self.cap.release()
        except Exception:
            pass
        try:
            if self.pose:
                self.pose.close()
        except Exception:
            pass

    def get_frame(self):
        ok, frame = self.cap.read()
        if not ok:
            return None, None
        # espejo (más natural para el usuario)
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        res = self.pose.process(rgb)
        return frame, res

    def extract_points(self, res, frame_shape):
        if not res or not res.pose_landmarks:
            return None
        h, w, _ = frame_shape
        pts = {}
        for lm in POSE_LANDMARKS:
            p = res.pose_landmarks.landmark[lm]
            pts[lm.name] = (int(p.x * w), int(p.y * h))
        return pts

    def smooth(self, key, value):
        # suavizado exponencial simple
        if key not in self.smoothed:
            self.smoothed[key] = float(value)
        else:
            self.smoothed[key] = float(self.alpha * self.smoothed[key] + (1.0 - self.alpha) * float(value))
        return self.smoothed[key]

    def compute_features(self, pts):
        """
        Calcula features clave para la sentadilla:
        - trunk_incl: grados de inclinación del tronco (0 = vertical)
        - knee_valgus_L/R: 180 - ángulo del valgo (mientras mayor, más colapso)
        - depth_ratio: proxy de profundidad relativa
        """
        try:
            hipL = pts['LEFT_HIP'];  hipR = pts['RIGHT_HIP']
            kneeL = pts['LEFT_KNEE']; kneeR = pts['RIGHT_KNEE']
            ankleL = pts['LEFT_ANKLE']; ankleR = pts['RIGHT_ANKLE']
            shL = pts['LEFT_SHOULDER']; shR = pts['RIGHT_SHOULDER']

            # puntos medios
            hip_mid  = ((hipL[0] + hipR[0]) // 2, (hipL[1] + hipR[1]) // 2)
            sh_mid   = ((shL[0] + shR[0]) // 2, (shL[1] + shR[1]) // 2)
            knee_mid = ((kneeL[0] + kneeR[0]) // 2, (kneeL[1] + kneeR[1]) // 2)

            trunk = trunk_inclination(hip_mid, sh_mid)
            valgL = knee_valgus(kneeL, ankleL, hipL)
            valgR = knee_valgus(kneeR, ankleR, hipR)
            depth = depth_ratio(hip_mid, knee_mid)

            # convertir a medida de "colapso" (0 = sin colapso, sube cuando hay valgo)
            kL = 180.0 - float(valgL)
            kR = 180.0 - float(valgR)

            f = {
                'trunk_incl':     float(self.smooth('trunk', trunk)),
                'knee_valgus_L':  float(self.smooth('kL', kL)),
                'knee_valgus_R':  float(self.smooth('kR', kR)),
                'depth_ratio':    float(self.smooth('depth', depth)),
            }
            return f
        except Exception:
            # si falta algún punto, devolvemos None y el caller lo maneja
            return None

    def draw_overlay(self, frame, pts, features, label, msgs):
        """
        Dibuja puntos, métricas y mensajes sobre el frame.
        Definimos y0 ANTES para que Pylance no diga 'possibly unbound'.
        """
        # Dibuja landmarks
        if pts:
            for (x, y) in pts.values():
                cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)

        # Texto (arranque)
        y0 = 30

        # Métricas
        if features:
            for k, v in features.items():
                cv2.putText(
                    frame, f"{k}: {v:.2f}", (10, y0),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1
                )
                y0 += 22

        # Estado
        color = (0, 255, 0) if label == 'OK' else ((0, 200, 255) if label == 'Advertencia' else (0, 0, 255))
        cv2.putText(
            frame, f"Estado: {label}", (10, y0 + 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2
        )
        y0 += 35

        # Mensajes
        for m in msgs[:3]:
            cv2.putText(
                frame, f"- {m}", (10, y0),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (50, 200, 255), 1
            )
            y0 += 22

        return frame
