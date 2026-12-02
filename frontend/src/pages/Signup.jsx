import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { BrandBar } from "../components/Layout";
import { useAuth } from "../context/AuthContext";

export default function Signup() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to="/" replace />;

  async function onSubmit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const data = await api("/auth/signup", { method: "POST", body: { name, email, password } });
      login(data.access_token, data.user);
      navigate("/");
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
          <h1 className="font-serif text-5xl leading-tight">Start a class desk.</h1>
          <p className="mt-4 max-w-sm text-lg text-navy/80">
            One account can hold more than one class. Bookmarks, scores, and tutor chats stay with the class you opened.
          </p>
        </div>
        <form className="card space-y-4 p-6" onSubmit={onSubmit}>
          <h2 className="font-serif text-2xl">Sign up</h2>
          <label className="block text-sm">
            Name
            <input className="field mt-1" value={name} onChange={(e) => setName(e.target.value)} required minLength={2} />
          </label>
          <label className="block text-sm">
            Email
            <input className="field mt-1" type="email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </label>
          <label className="block text-sm">
            Password
            <input className="field mt-1" type="password" autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} required minLength={6} />
          </label>
          {error && <p className="text-sm text-clay">{error}</p>}
          <button className="btn w-full" disabled={busy}>
            {busy ? "Creating…" : "Create account"}
          </button>
          <p className="text-sm text-navy/70">
            Already have an account? <Link className="font-semibold text-clay" to="/login">Log in</Link>
          </p>
        </form>
      </div>
    </div>
  );
}
