import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api, apiBlob, downloadBlob } from "../api/client";
import { ChapterNav } from "../components/ChapterNav";
import { FormulaCard } from "../components/FormulaCard";
import { ChapterReader } from "./Chapter";

export default function Textbook() {
  const { classId, chapterId } = useParams();
  const navigate = useNavigate();
  const [chapters, setChapters] = useState([]);
  const [chapter, setChapter] = useState(null);
  const [note, setNote] = useState("");
  const [book, setBook] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    let live = true;
    api(`/classes/${classId}/chapters`)
      .then((rows) => {
        if (!live) return;
        setChapters(rows);
        if (!chapterId && rows[0]) navigate(`/class/${classId}/textbook/${rows[0].id}`, { replace: true });
      })
      .catch((err) => live && setError(err.message));
    api(`/classes/${classId}/textbook`)
      .then((data) => live && setBook(data))
      .catch(() => {});
    return () => {
      live = false;
    };
  }, [classId, chapterId, navigate]);

  useEffect(() => {
    if (!chapterId) return undefined;
    let live = true;
    setChapter(null);
    api(`/classes/${classId}/chapters/${chapterId}`)
      .then((data) => {
        if (!live) return;
        setChapter(data);
        setNote(data.bookmark?.note || "");
      })
      .catch((err) => live && setError(err.message));
    return () => {
      live = false;
    };
  }, [classId, chapterId]);

  function patchList(id, patch) {
    setChapters((rows) => rows.map((row) => (row.id === id ? { ...row, ...patch } : row)));
  }

  async function saveBookmark() {
    setBusy(true);
    setError("");
    try {
      await api(`/classes/${classId}/chapters/${chapter.id}/bookmark`, { method: "POST", body: { note } });
      setChapter({ ...chapter, bookmark: { note } });
      patchList(chapter.id, { bookmarked: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function removeBookmark() {
    await api(`/classes/${classId}/chapters/${chapter.id}/bookmark`, { method: "DELETE" });
    setChapter({ ...chapter, bookmark: null });
    setNote("");
    patchList(chapter.id, { bookmarked: false });
  }

  async function toggleDone() {
    const completed = !chapter.completed;
    await api(`/classes/${classId}/chapters/${chapter.id}/progress`, {
      method: "POST",
      body: { completed },
    });
    setChapter({ ...chapter, completed });
    patchList(chapter.id, { completed });
  }

  async function downloadNotes() {
    const blob = await apiBlob(`/classes/${classId}/chapters/${chapter.id}/notes`);
    downloadBlob(blob, `chapter-${chapter.chapter_number}.md`);
  }

  const index = chapters.findIndex((item) => item.id === chapter?.id);
  const prev = index > 0 ? chapters[index - 1] : null;
  const next = index >= 0 && index < chapters.length - 1 ? chapters[index + 1] : null;

  return (
    <div className="space-y-4">
      {error && <p className="text-sm text-clay">{error}</p>}
      {book?.available && (
        <div className="card flex flex-wrap items-center justify-between gap-3 p-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-clay">Class textbook</p>
            <p className="text-sm text-navy/80">Notes are written from this textbook. The tutor answers from the same book.</p>
          </div>
          <Link className="btn" to={`/class/${classId}/book`}>Open textbook PDF</Link>
        </div>
      )}
      <div className="grid items-start gap-4 lg:grid-cols-[220px_minmax(0,1fr)_240px]">
        <ChapterNav classId={classId} chapters={chapters} activeId={chapter?.id} />
        <div className="space-y-4">
          {chapter && (
            <div className="flex flex-wrap gap-2">
              <button className="btn-ghost" onClick={toggleDone}>
                {chapter.completed ? "Mark as not done" : "Mark chapter done"}
              </button>
              <button className="btn-ghost" onClick={downloadNotes}>Download notes</button>
            </div>
          )}
          {!chapter && chapterId && !error && (
            <p className="text-sm text-navy/70">
              {book?.available ? "Reading this chapter from the textbook…" : "Opening this chapter…"}
            </p>
          )}
          <ChapterReader chapter={chapter} />
          {chapter && (
            <div className="card space-y-3 p-4">
              <p className="text-xs font-semibold uppercase tracking-wide text-clay">Bookmark</p>
              <textarea
                className="field min-h-20"
                placeholder="A short note for this chapter"
                value={note}
                onChange={(event) => setNote(event.target.value)}
              />
              <div className="flex gap-2">
                <button className="btn" disabled={busy} onClick={saveBookmark}>
                  {chapter.bookmark ? "Update bookmark" : "Save bookmark"}
                </button>
                {chapter.bookmark && (
                  <button className="btn-ghost" onClick={removeBookmark}>Remove</button>
                )}
              </div>
            </div>
          )}
          <div className="flex justify-between text-sm">
            {prev ? <Link className="font-semibold text-navy" to={`/class/${classId}/textbook/${prev.id}`}>← {prev.title}</Link> : <span />}
            {next ? <Link className="font-semibold text-navy" to={`/class/${classId}/textbook/${next.id}`}>{next.title} →</Link> : <span />}
          </div>
        </div>
        <FormulaCard formulas={chapter?.formulas || []} />
      </div>
    </div>
  );
}
