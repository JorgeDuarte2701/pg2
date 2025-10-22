import { BrowserRouter, Routes, Route } from "react-router-dom";
import { useEffect, useState } from "react";
import { API } from "./api/client";
import { auth } from "./auth";
import NavBar from "./components/NavBar";
import { Protected, AdminOnly } from "./components/Protected";

import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import Guest from "./pages/Guest";
import AdminUsers from "./pages/AdminUsers";

export default function App() {
  const [user, setUser] = useState(null);

  useEffect(()=>{
    (async ()=>{
      const t = localStorage.getItem("token");
      if (!t) return;
      try { setUser(await auth.me(API)); } catch { auth.clear(); }
    })();
  }, []);

  return (
    <BrowserRouter>
      <NavBar user={user} />
      <Routes>
        <Route path="/" element={<Home/>} />
        <Route path="/login" element={<Login setUser={setUser} />} />
        <Route path="/register" element={<Register />} />
        <Route path="/guest" element={<Protected user={user}><Guest /></Protected>} />
        <Route path="/dashboard" element={<Protected user={user}><Dashboard /></Protected>} />
        <Route path="/admin/users" element={<AdminOnly user={user}><AdminUsers /></AdminOnly>} />
      </Routes>
    </BrowserRouter>
  );
}
