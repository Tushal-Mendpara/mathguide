import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api/client";
import { ChatPanel } from "../components/ChatPanel";

const SUGGESTIONS = [
  "Solve 2x + 3 = 11",
  "What is the formula for the area of a circle?",
  "Give me a similar problem",
  "Who is the president?",
];

const BOOK_SUGGESTIONS = [
  "What is a zero of a polynomial?",
  "What is the angle sum of a triangle?",
  "What is the area of a circle?",
  "Who is the president?",
];

export default function Tutor() {
  const { classId } = useParams();
  const [messages, setMessages] = useState([]);
  const [book, setBook] = useState(null);
  const [draft, setDraft] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let live = true;
    api(`/classes/${classId}/chat`)
      .then((rows) => live && setMessages(rows))
      .catch((err) => live && setError(err.message));
    api(`/classes/${classId}/textbook`)
      .then((data) => live && setBook(data))
      .catch(() => {});
    return () => {
      live = false;
    };
  }, [classId]);

  async function send(text) {
    const message = (text ?? draft).trim();
    if (!message) return;
    setBusy(true);
    setError("");
    const optimistic = { id: `local-${Date.now()}`, role: "user", content: message, rejected: false };
    setMessages((prev) => [...prev, optimistic]);
    setDraft("");
    try {
      await api(`/classes/${classId}/chat`, { method: "POST", body: { message } });
      const history = await api(`/classes/${classId}/chat`);
      setMessages(history);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  const prompts = book?.available ? BOOK_SUGGESTIONS : SUGGESTIONS;

  return (
    <div className="space-y-4">
      <div>
        <h1 className="font-serif text-4xl">Maths tutor</h1>
        <p className="mt-1 max-w-2xl text-navy/70">
          {book?.available
            ? "Ask a doubt from this class textbook. A question the book does not cover is turned away."
            : "The tutor answers from this class only. A question outside maths, or outside this standard, is turned away."}
        </p>
      </div>
      <div className="flex flex-wrap gap-2">
        {prompts.map((prompt) => (
          <button key={prompt} className="btn-ghost" disabled={busy} onClick={() => send(prompt)}>
            {prompt}
          </button>
        ))}
      </div>
      {error && <p className="text-sm text-clay">{error}</p>}
      <ChatPanel messages={messages} draft={draft} setDraft={setDraft} onSend={() => send()} busy={busy} />
    </div>
  );
}
