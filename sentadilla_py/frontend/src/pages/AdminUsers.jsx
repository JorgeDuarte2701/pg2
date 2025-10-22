import { useEffect, useState } from "react";
import { API } from "../api/client";
import { Card, Button, Input, Select } from "../components/UI";

export default function AdminUsers() {
  const [users, setUsers] = useState([]);
  const [f, setF] = useState({username:"", email:"", password:"", role:"USER"});
  const [msg, setMsg] = useState("");

  async function load(){ const {data} = await API.get("/users"); setUsers(data); }
  useEffect(()=>{ load(); }, []);

  async function create(e){
    e.preventDefault(); setMsg("");
    try{
      await API.post("/users", f);
      setF({username:"", email:"", password:"", role:"USER"});
      setMsg("Usuario creado."); load();
    }catch(e){ setMsg(e?.response?.data?.detail || "Error al crear"); }
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <h2 className="text-2xl font-bold mb-4">Administración de usuarios</h2>
      <div className="grid md:grid-cols-2 gap-6">
        <Card className="p-5">
          <form onSubmit={create} className="space-y-3">
            <Input placeholder="Usuario" value={f.username} onChange={e=>setF({...f, username:e.target.value})}/>
            <Input placeholder="Email" value={f.email} onChange={e=>setF({...f, email:e.target.value})}/>
            <Input type="password" placeholder="Contraseña" value={f.password} onChange={e=>setF({...f, password:e.target.value})}/>
            <Select value={f.role} onChange={e=>setF({...f, role:e.target.value})}>
              <option value="USER">USER</option>
              <option value="ADMIN">ADMIN</option>
            </Select>
            {msg && <p className="text-emerald-300 text-sm">{msg}</p>}
            <Button className="w-full">Crear usuario</Button>
          </form>
        </Card>

        <Card className="p-0 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full text-sm">
              <thead className="bg-white/5 border-b border-white/10">
                <tr className="text-left">
                  <th className="py-3 px-4">ID</th>
                  <th className="px-4">Usuario</th>
                  <th className="px-4">Email</th>
                  <th className="px-4">Rol</th>
                  <th className="px-4">Activo</th>
                </tr>
              </thead>
              <tbody>
                {users.map(u=>(
                  <tr key={u.id} className="border-b border-white/5">
                    <td className="py-3 px-4">{u.id}</td>
                    <td className="px-4">{u.username}</td>
                    <td className="px-4">{u.email}</td>
                    <td className="px-4">{u.role}</td>
                    <td className="px-4">{u.is_active ? "Sí" : "No"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      </div>
    </div>
  );
}
