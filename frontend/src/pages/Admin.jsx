import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { BrandBar } from "../components/Layout";
import { useAuth } from "../context/AuthContext";

const STANDARDS = [6, 7, 8, 9, 10];
const MODELS = {
  groq: "openai/gpt-oss-120b",
  gemini: "gemini-3.8-flash",
  openai: "gpt-4o-mini",
};
const GROQ_MODELS = [
  "openai/gpt-oss-120b",
  "openai/gpt-oss-20b",
  "llama-3.3-70b-versatile",
  "llama-3.1-8b-instant",
];

export default function Admin() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [status, setStatus] = useState(null);
  const [provider, setProvider] = useState("groq");
  const [model, setModel] = useState(MODELS.groq);
  const [apiKey, setApiKey] = useState("");
  const [board, setBoard] = useState("CBSE");
  const [standard, setStandard] = useState(9);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState("");

  async function load() {
    const data = await api("/admin/status");
    setStatus(data);
    setProvider(data.llm.provider);
    setModel(data.llm.model);
  }

  useEffect(() => {
    load().catch((err) => setError(err.message));
  }, []);

  function onProvider(next) {
    setProvider(next);
    setModel(MODELS[next] || MODELS.groq);
  }

  async function saveKey(event) {
    event.preventDefault();
    setBusy("key");
    setError("");
    setNotice("");
    try {
      const data = await api("/admin/llm", {
        method: "POST",
        body: { provider, model, api_key: apiKey },
      });
      setStatus((prev) => ({ ...prev, llm: data.llm }));
      setApiKey("");
      setNotice("The model key is saved. The tutor, chapter notes, and practice questions use it.");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy("");
    }
  }

  async function uploadBook(event) {
    event.preventDefault();
    const file = event.target.elements.textbook.files?.[0];
    if (!file) {
      setError("Choose the textbook PDF first.");
      return;
    }
    const form = new FormData();
    form.append("board", board);
    form.append("standard", String(standard));
    form.append("file", file);
    setBusy("book");
    setError("");
    setNotice("");
    try {
      await api("/admin/textbooks", { method: "POST", form });
      await load();
      event.target.reset();
      setNotice(`${board} Standard ${standard} textbook is ready for students and the tutor.`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy("");
    }
  }

  async function removeBook(item) {
    if (!window.confirm(`Remove the ${item.board} Standard ${item.standard} textbook?`)) return;
    setError("");
    await api(`/admin/textbooks/${item.board}/${item.standard}`, { method: "DELETE" });
    await load();
  }

  const books = status?.textbooks || [];

  return (
    <div className="min-h-screen">
      <BrandBar>
        <span className="rounded-full bg-sand px-3 py-1 font-semibold text-navy">Admin</span>
        <span className="hidden text-navy/80 sm:inline">{user?.name}</span>
        <Link className="btn-ghost" to="/">Student view</Link>
        <button className="btn-ghost" onClick={() => { logout(); navigate("/login"); }}>Log out</button>
      </BrandBar>
      <div className="mx-auto max-w-5xl space-y-6 px-4 py-8">
        <div>
          <h1 className="font-serif text-4xl">Textbook library</h1>
          <p className="mt-2 max-w-2xl text-navy/70">
            Upload one textbook PDF for a board and standard. Chapter notes, practice questions, and the tutor are written from that file.
          </p>
        </div>
        {error && <p className="text-sm text-clay">{error}</p>}
        {notice && <p className="text-sm font-semibold text-moss">{notice}</p>}

        <form className="card space-y-4 p-5" onSubmit={saveKey}>
          <div>
            <h2 className="font-serif text-2xl">Open-source model</h2>
            <p className="mt-1 text-sm text-navy/70">
              This key writes chapter notes, new practice questions, and tutor answers from the textbook. Groq hosts open models. Get a key at console.groq.com. It stays in <span className="font-semibold">backend/.env</span> on this computer and is never shown to students.
              {status?.llm.configured ? ` A key is already saved (${status.llm.key_hint}). Leave the key blank to keep it and only change the model.` : " No key is saved yet."}
            </p>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <label className="text-sm">
              Provider
              <select className="field mt-1" value={provider} onChange={(event) => onProvider(event.target.value)}>
                <option value="groq">Groq</option>
                <option value="gemini">Gemini</option>
                <option value="openai">OpenAI</option>
              </select>
            </label>
            <label className="text-sm">
              Model
              {provider === "groq" ? (
                <select className="field mt-1" value={GROQ_MODELS.includes(model) ? model : "custom"} onChange={(event) => setModel(event.target.value === "custom" ? "" : event.target.value)}>
                  {GROQ_MODELS.map((item) => (
                    <option key={item} value={item}>{item}</option>
                  ))}
                  <option value="custom">Other open model</option>
                </select>
              ) : (
                <input className="field mt-1" value={model} onChange={(event) => setModel(event.target.value)} required />
              )}
            </label>
          </div>
          {provider === "groq" && !GROQ_MODELS.includes(model) && (
            <label className="block text-sm">
              Model name
              <input className="field mt-1" value={model} onChange={(event) => setModel(event.target.value)} placeholder="provider/model" required />
            </label>
          )}
          <label className="block text-sm">
            API key
            <input
              className="field mt-1"
              type="password"
              autoComplete="off"
              placeholder={status?.llm.configured ? "Leave blank to keep the saved key" : "Paste the key"}
              value={apiKey}
              onChange={(event) => setApiKey(event.target.value)}
            />
          </label>
          <button className="btn" disabled={busy === "key" || !model.trim()}>
            {busy === "key" ? "Checking the key…" : "Save model"}
          </button>
        </form>

        <form className="card space-y-4 p-5" onSubmit={uploadBook}>
          <h2 className="font-serif text-2xl">Upload a textbook</h2>
          <div className="grid gap-3 sm:grid-cols-2">
            <label className="text-sm">
              Board
              <select className="field mt-1" value={board} onChange={(event) => setBoard(event.target.value)}>
                <option>CBSE</option>
                <option>GSEB</option>
              </select>
            </label>
            <label className="text-sm">
              Standard
              <select className="field mt-1" value={standard} onChange={(event) => setStandard(Number(event.target.value))}>
                {STANDARDS.map((item) => (
                  <option key={item} value={item}>{item}</option>
                ))}
              </select>
            </label>
          </div>
          <label className="block text-sm">
            PDF file
            <input className="field mt-1" name="textbook" type="file" accept="application/pdf,.pdf" required />
          </label>
          <button className="btn" disabled={busy === "book"}>
            {busy === "book" ? "Reading the textbook…" : "Upload textbook"}
          </button>
        </form>

        <section className="space-y-3">
          <h2 className="font-serif text-2xl">Uploaded books</h2>
          {books.length === 0 && <p className="text-navy/70">None yet.</p>}
          {books.map((item) => (
            <article key={`${item.board}-${item.standard}`} className="card flex flex-wrap items-center justify-between gap-3 p-4">
              <div>
                <p className="font-semibold text-navy">{item.board} · Standard {item.standard}</p>
                <p className="text-sm text-navy/70">
                  {item.original_name} · {item.page_count} pages · {item.chunk_count} passages
                </p>
              </div>
              <button className="btn-ghost" onClick={() => removeBook(item)}>Remove</button>
            </article>
          ))}
        </section>
      </div>
    </div>
  );
}
