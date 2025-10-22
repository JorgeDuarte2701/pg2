import { useState } from "react";
import { API } from "../api/client";
import { Link, useNavigate } from "react-router-dom";
import { Card, Button, Input } from "../components/UI";

export default function Register() {
  const [f,setF] = useState({username:"", email:"", password:""});
  const [err,setErr] = useState("");
  const [ok,setOk] = useState(false);
  const nav = useNavigate();

  async function submit(e){
    e.preventDefault(); setErr(""); setOk(false);
    try{
      await API.post("/auth/register", f);
      setOk(true); setTimeout(()=>nav("/login"), 700);
    }catch(e){ setErr(e?.response?.data?.detail || "Error al registrar"); }
  }

  return (
    <div className="min-h-[calc(100vh-72px)] grid place-items-center px-4 py-10">
      <Card className="w-full max-w-md p-6">
        <h1 className="text-2xl font-bold">Crear cuenta</h1>
        <p className="text-white/60 text-sm">Únete y guarda tu progreso de postura</p>
        <form onSubmit={submit} className="space-y-3 mt-5">
          <Input placeholder="Usuario" value={f.username} onChange={e=>setF({...f, username:e.target.value})}/>
          <Input placeholder="Email" value={f.email} onChange={e=>setF({...f, email:e.target.value})}/>
          <Input type="password" placeholder="Contraseña" value={f.password} onChange={e=>setF({...f, password:e.target.value})}/>
          {err && <p className="text-rose-400 text-sm">{err}</p>}
          {ok && <p className="text-emerald-300 text-sm">Cuenta creada, redirigiendo…</p>}
          <Button className="w-full">Registrarme</Button>
        </form>
        <p className="text-sm text-white/70 mt-4 text-center">
          ¿Ya tienes cuenta? <Link to="/login" className="text-emerald-300 hover:text-emerald-200">Inicia sesión</Link>
        </p>
      </Card>
    </div>
  );
}
