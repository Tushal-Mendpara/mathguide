import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { BrandBar } from "../components/Layout";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to={user.role === "admin" ? "/admin" : "/"} replace />;

  async function onSubmit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const data = await api("/auth/login", { method: "POST", body: { email, password } });
      login(data.access_token, data.user);
      navigate(data.user.role === "admin" ? "/admin" : "/");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen">
      <BrandBar />
      <div className="mx-auto grid max-w-5xl items-center gap-10 px-6 py-12 md:grid-cols-2">
        <div>
          <h1 className="font-serif text-5xl leading-tight">Your class maths desk.</h1>
          <p className="mt-4 max-w-sm text-lg text-navy/80">
            CBSE and GSEB, Standards 6 to 10. Textbook notes, pictures of the maths, practice tests, and a tutor that stays on the syllabus.
          </p>
        </div>
        <form className="card space-y-4 p-6" onSubmit={onSubmit}>
          <h2 className="font-serif text-2xl">Log in</h2>
          <label className="block text-sm">
            Email
            <input className="field mt-1" type="email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </label>
          <label className="block text-sm">
            Password
            <input className="field mt-1" type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          </label>
          {error && <p className="text-sm text-clay">{error}</p>}
          <button className="btn w-full" disabled={busy}>
            {busy ? "Checking…" : "Log in"}
          </button>
          <p className="text-sm text-navy/70">
            New here? <Link className="font-semibold text-clay" to="/signup">Create an account</Link>
          </p>
        </form>
      </div>
    </div>
  );
}
