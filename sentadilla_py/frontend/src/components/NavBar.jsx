import { Link, useNavigate } from "react-router-dom";
import { auth } from "../auth";
import { Button } from "./UI";

export default function NavBar({ user }) {
  const nav = useNavigate();
  return (
    <header className="sticky top-0 z-50">
      <nav className="max-w-6xl mx-auto px-4 py-4 flex items-center gap-4">
        <Link to="/" className="flex items-center gap-2">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-emerald-500 to-cyan-500 grid place-items-center shadow-lg shadow-emerald-500/30">
            <span className="font-extrabold">SI</span>
          </div>
          <span className="font-semibold tracking-wide">Sentadilla&nbsp;IA</span>
        </Link>
        <div className="ml-auto flex items-center gap-3">
          {user ? (
            <>
              <span className="text-white/70 text-sm">{user.username} · {user.role}</span>
              <Button onClick={() => { auth.clear(); nav("/login"); }} className="bg-white/10 hover:bg-white/20 text-white border border-white/10 shadow-none">
                Salir
              </Button>
            </>
          ) : (
            <Link to="/login"><Button>Entrar</Button></Link>
          )}
        </div>
      </nav>
    </header>
  );
}
