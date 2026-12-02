import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { BrandBar } from "../components/Layout";
import { useAuth } from "../context/AuthContext";

export default function Classes() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [classes, setClasses] = useState([]);
  const [board, setBoard] = useState("CBSE");
  const [standard, setStandard] = useState(8);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function load() {
    const data = await api("/classes");
    setClasses(data);
  }

  useEffect(() => {
    load().catch((err) => setError(err.message));
  }, []);

  async function addClass(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const created = await api("/classes", { method: "POST", body: { board, standard: Number(standard) } });
      await load();
      navigate(`/class/${created.id}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function removeClass(id) {
    if (!window.confirm("Remove this class and its saved progress?")) return;
    await api(`/classes/${id}`, { method: "DELETE" });
    await load();
  }

  return (
    <div className="min-h-screen">
      <BrandBar>
        {user?.role === "admin" && (
          <Link className="btn" to="/admin">Textbook library</Link>
        )}
        <span className="text-navy/80">{user?.name}</span>
        <button className="btn-ghost" onClick={() => { logout(); navigate("/login"); }}>
          Log out
        </button>
      </BrandBar>
      <div className="mx-auto max-w-5xl px-4 py-8">
        <h1 className="font-serif text-4xl">Your classes</h1>
        <p className="mt-2 text-navy/70">Add a board and a standard. Each class keeps its own desk.</p>
        <form className="card mt-6 grid gap-3 p-4 sm:grid-cols-[1fr_1fr_auto]" onSubmit={addClass}>
          <label className="text-sm">
            Board
            <select className="field mt-1" value={board} onChange={(e) => setBoard(e.target.value)}>
              <option>CBSE</option>
              <option>GSEB</option>
            </select>
          </label>
          <label className="text-sm">
            Standard
            <select className="field mt-1" value={standard} onChange={(e) => setStandard(e.target.value)}>
              {[6, 7, 8, 9, 10].map((n) => (
                <option key={n} value={n}>{n}</option>
              ))}
            </select>
          </label>
          <button className="btn self-end" disabled={busy}>{busy ? "Adding…" : "Add class"}</button>
        </form>
        {error && <p className="mt-3 text-sm text-clay">{error}</p>}
        <div className="mt-6 grid gap-4 sm:grid-cols-2">
          {classes.length === 0 && <p className="text-navy/70">No classes yet. Add CBSE 8 or GSEB 10 to begin.</p>}
          {classes.map((item) => (
            <article key={item.id} className="card p-5">
              <p className="text-xs font-semibold uppercase tracking-wide text-clay">{item.board}</p>
              <h2 className="font-serif text-3xl">Standard {item.standard}</h2>
              <p className="mt-2 text-sm text-navy/70">
                {item.stats.completed} of {item.stats.chapters} chapters marked done · {item.stats.tests} tests
              </p>
              <div className="mt-4 flex gap-2">
                <Link className="btn" to={`/class/${item.id}`}>Open desk</Link>
                <button className="btn-ghost" onClick={() => removeClass(item.id)}>Remove</button>
              </div>
            </article>
          ))}
        </div>
      </div>
    </div>
  );
}
