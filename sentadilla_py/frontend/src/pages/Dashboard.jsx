import { Card } from "../components/UI";

export default function Dashboard() {
  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h2 className="text-2xl font-bold mb-4">Tu panel</h2>
      <div className="grid md:grid-cols-2 gap-6">
        <Card className="p-5">
          <h3 className="font-semibold">Histórico de malas/críticas</h3>
          <p className="text-white/70 text-sm mt-2">Aquí aparecerán tus eventos con ángulos (Etapa 2).</p>
        </Card>
        <Card className="p-5">
          <h3 className="font-semibold">Estado</h3>
          <p className="text-white/70 text-sm mt-2">Conexión con cámara/IA pendiente de integrar.</p>
        </Card>
      </div>
    </div>
  );
}
