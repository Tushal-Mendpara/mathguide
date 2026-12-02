import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, apiBlob } from "../api/client";

export default function Book() {
  const { classId } = useParams();
  const [book, setBook] = useState(null);
  const [pdfUrl, setPdfUrl] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    let live = true;
    api(`/classes/${classId}/textbook`)
      .then((data) => {
        if (live) setBook(data);
      })
      .catch((err) => {
        if (live) setError(err.message);
      });
    return () => {
      live = false;
    };
  }, [classId]);

  useEffect(() => {
    if (!book?.available) return undefined;
    let live = true;
    let url = "";
    apiBlob(`/classes/${classId}/textbook/file`)
      .then((blob) => {
        if (!live) return;
        url = URL.createObjectURL(blob);
        setPdfUrl(url);
      })
      .catch((err) => {
        if (live) setError(err.message);
      });
    return () => {
      live = false;
      if (url) URL.revokeObjectURL(url);
    };
  }, [book, classId]);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="font-serif text-4xl">Class textbook</h1>
          <p className="mt-1 max-w-2xl text-navy/70">
            {book?.available
              ? `${book.original_name} · ${book.page_count} pages. The short notes stay on the Textbook tab.`
              : "The short chapter notes are still available. A full textbook appears here after an admin uploads it."}
          </p>
        </div>
        <Link className="btn-ghost" to={`/class/${classId}/textbook`}>Short notes</Link>
      </div>
      {error && <p className="text-sm text-clay">{error}</p>}
      {book && !book.available && (
        <div className="card p-5 text-navy/80">
          No textbook PDF is attached to this board and standard yet.
        </div>
      )}
      {book?.available && !pdfUrl && !error && <p className="text-navy">Opening the textbook…</p>}
      {pdfUrl && (
        <iframe title="Class textbook" src={pdfUrl} className="h-[78vh] w-full rounded-2xl border border-line bg-white" />
      )}
    </div>
  );
}
