import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api, apiBlob, downloadBlob, formatWhen } from "../api/client";

export default function Practice() {
  const { classId } = useParams();
  const navigate = useNavigate();
  const [chapters, setChapters] = useState([]);
  const [tests, setTests] = useState([]);
  const [hasBook, setHasBook] = useState(false);
  const [chapterId, setChapterId] = useState("");
  const [count, setCount] = useState(5);
  const [timed, setTimed] = useState(false);
  const [minutes, setMinutes] = useState(10);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let live = true;
    Promise.all([
      api(`/classes/${classId}/chapters`),
      api(`/classes/${classId}/tests`),
      api(`/classes/${classId}/textbook`),
    ])
      .then(([chapterRows, testRows, book]) => {
        if (!live) return;
        setChapters(chapterRows);
        setTests(testRows);
        setHasBook(Boolean(book?.available));
      })
      .catch((err) => live && setError(err.message));
    return () => {
      live = false;
    };
  }, [classId]);

  async function start(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const test = await api(`/classes/${classId}/tests`, {
        method: "POST",
        body: {
          chapter_id: chapterId ? Number(chapterId) : null,
          count: Number(count),
          timed,
          time_limit_sec: timed ? Number(minutes) * 60 : null,
        },
      });
      navigate(`/class/${classId}/test/${test.id}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function downloadSheet() {
    const query = new URLSearchParams({ count: String(count) });
    if (chapterId) query.set("chapter_id", chapterId);
    const blob = await apiBlob(`/classes/${classId}/practice-sheet?${query}`);
    downloadBlob(blob, "practice-sheet.md");
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="font-serif text-4xl">Practice</h1>
        <p className="mt-1 max-w-2xl text-navy/70">
          {hasBook
            ? "Each test is newly written from that chapter’s theory in the textbook. It is not taken from a saved question bank."
            : "No textbook is uploaded for this class yet, so a test uses the built-in patterns. The numbers change each time you start."}
        </p>
      </div>
      <form className="card grid gap-3 p-4 md:grid-cols-2" onSubmit={start}>
        <label className="text-sm md:col-span-2">
          Chapter
          <select className="field mt-1" value={chapterId} onChange={(e) => setChapterId(e.target.value)}>
            <option value="">Mixed from this class</option>
            {chapters.map((chapter) => (
              <option key={chapter.id} value={chapter.id}>
                {chapter.chapter_number}. {chapter.title}
              </option>
            ))}
          </select>
        </label>
        <label className="text-sm">
          Questions
          <input className="field mt-1" type="number" min={1} max={15} value={count} onChange={(e) => setCount(e.target.value)} />
        </label>
        <label className="text-sm">
          Minutes, if timed
          <input className="field mt-1" type="number" min={1} max={60} value={minutes} onChange={(e) => setMinutes(e.target.value)} />
        </label>
        <label className="flex items-center gap-2 text-sm md:col-span-2">
          <input type="checkbox" checked={timed} onChange={(e) => setTimed(e.target.checked)} />
          Timed test
        </label>
        {error && <p className="text-sm text-clay md:col-span-2">{error}</p>}
        <div className="flex gap-2 md:col-span-2">
          <button className="btn" disabled={busy}>{busy ? "Writing questions…" : "Start test"}</button>
          <button type="button" className="btn-ghost" onClick={downloadSheet}>Download practice sheet</button>
        </div>
      </form>
      <section className="card p-4">
        <h2 className="font-serif text-2xl">Score history</h2>
        <ul className="mt-3 space-y-2 text-sm">
          {tests.filter((test) => test.submitted_at).length === 0 && <li className="text-navy/70">No submitted tests yet.</li>}
          {tests.filter((test) => test.submitted_at).map((test) => (
            <li key={test.id} className="flex items-center justify-between border-t border-line pt-2">
              <Link to={`/class/${classId}/test/${test.id}`}>{test.chapter_title || "Mixed practice"}</Link>
              <span>{test.score}/{test.total} · {formatWhen(test.submitted_at)}</span>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
