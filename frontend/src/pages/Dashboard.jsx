import { Link, useOutletContext, useParams } from "react-router-dom";
import { formatWhen } from "../api/client";

export default function Dashboard() {
  const { classId } = useParams();
  const { info } = useOutletContext();
  const cls = info.class;
  const stats = info.stats;
  const percent = stats.chapters ? Math.round((stats.completed / stats.chapters) * 100) : 0;

  return (
    <div className="space-y-5">
      <div>
        <p className="text-xs font-semibold uppercase tracking-wide text-clay">{cls.board}</p>
        <h1 className="font-serif text-4xl">Standard {cls.standard}</h1>
      </div>
      <div className="grid gap-3 sm:grid-cols-4">
        <Stat label="Chapters" value={stats.chapters} />
        <Stat label="Done" value={`${stats.completed}`} hint={`${percent}%`} />
        <Stat label="Bookmarks" value={stats.bookmarks} />
        <Stat label="Average" value={stats.average_score === null ? "—" : `${stats.average_score}%`} />
      </div>
      <div className="h-2 overflow-hidden rounded-full bg-sand">
        <div className="h-full bg-moss" style={{ width: `${percent}%` }} />
      </div>
      {info.continue_chapter && (
        <Link className="card block p-5" to={`/class/${classId}/textbook/${info.continue_chapter.id}`}>
          <p className="text-xs font-semibold uppercase tracking-wide text-clay">Continue</p>
          <p className="font-serif text-2xl">
            Chapter {info.continue_chapter.chapter_number}: {info.continue_chapter.title}
          </p>
        </Link>
      )}
      <div className="grid gap-4 lg:grid-cols-2">
        <section className="card p-4">
          <h2 className="font-serif text-2xl">Chapters</h2>
          <ul className="mt-3 max-h-80 space-y-1 overflow-auto text-sm">
            {info.chapters.map((chapter) => (
              <li key={chapter.id}>
                <Link className="flex justify-between rounded-lg px-2 py-1 hover:bg-sand" to={`/class/${classId}/textbook/${chapter.id}`}>
                  <span>{chapter.chapter_number}. {chapter.title}</span>
                  <span className="text-navy/50">{chapter.completed ? "done" : chapter.bookmarked ? "saved" : ""}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
        <section className="card p-4">
          <h2 className="font-serif text-2xl">Recent scores</h2>
          {info.recent_scores.length === 0 && <p className="mt-3 text-sm text-navy/70">No tests yet.</p>}
          <ul className="mt-3 space-y-2 text-sm">
            {info.recent_scores.map((score) => (
              <li key={score.id} className="flex items-center justify-between border-t border-line pt-2">
                <span>{score.chapter_title || "Mixed practice"}</span>
                <span className="font-semibold">{score.score}/{score.total}</span>
              </li>
            ))}
          </ul>
          {info.recent_scores[0] && (
            <p className="mt-3 text-xs text-navy/50">{formatWhen(info.recent_scores[0].submitted_at)}</p>
          )}
          <Link className="btn mt-4" to={`/class/${classId}/practice`}>Start practice</Link>
        </section>
      </div>
    </div>
  );
}

function Stat({ label, value, hint }) {
  return (
    <div className="card p-4">
      <p className="text-xs uppercase tracking-wide text-navy/60">{label}</p>
      <p className="font-serif text-3xl">{value}</p>
      {hint && <p className="text-xs text-navy/60">{hint}</p>}
    </div>
  );
}
