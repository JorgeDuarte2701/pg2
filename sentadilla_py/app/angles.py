import numpy as np

def angle_3pts(a, b, c):
    a, b, c = np.array(a), np.array(b), np.array(c)
    ba = a - b
    bc = c - b
    cosang = float(np.dot(ba, bc)) / (float(np.linalg.norm(ba)) * float(np.linalg.norm(bc)) + 1e-9)
    cosang = np.clip(cosang, -1.0, 1.0)
    return float(np.degrees(np.arccos(cosang)))

def trunk_inclination(hip, shoulder):
    x1, y1 = shoulder
    x2, y2 = hip
    vx, vy = x2 - x1, y2 - y1
    ang = np.degrees(np.arctan2(abs(vx), abs(vy) + 1e-9))
    return float(ang)

def knee_valgus(knee, ankle, hip):
    return angle_3pts(hip, knee, ankle)

def depth_ratio(hip, knee):
    y_hip, y_knee = hip[1], knee[1]
    dy = (y_hip - y_knee)
    return float(0.9 + dy * 0.001)
