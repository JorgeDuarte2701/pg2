from config import CONFIG

class RuleEngine:
    def __init__(self):
        self.th = CONFIG.thresholds

    def evaluate(self, features: dict):
        msgs = []
        label = "OK"

        if features.get("knee_valgus_L", 0) > (180 - self.th.knee_valgus_deg):
            msgs.append("Evita colapso medial de rodilla izquierda")
            label = "Advertencia"
        if features.get("knee_valgus_R", 0) > (180 - self.th.knee_valgus_deg):
            msgs.append("Evita colapso medial de rodilla derecha")
            label = "Advertencia"

        if features.get("trunk_incl", 0) > self.th.trunk_incl_deg:
            msgs.append("Reduce la inclinación del tronco")
            label = "Advertencia"

        if features.get("depth_ratio", 0) < self.th.target_depth_ratio:
            msgs.append("Mayor profundidad (baja más la cadera)")
            label = "Advertencia"

        if len(msgs) >= 2:
            label = "Riesgo"

        return label, msgs
