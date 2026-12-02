import { Markdown } from "../components/Markdown";

export function ChapterReader({ chapter }) {
  if (!chapter) return null;
  return (
    <article className="card p-5 sm:p-7">
      <p className="text-xs font-semibold uppercase tracking-wide text-clay">
        Chapter {chapter.chapter_number}
      </p>
      {chapter.from_textbook && (
        <p className="mt-2 text-sm text-navy/70">These notes were written from the class textbook. The tutor answers from the same book.</p>
      )}
      <div className="mt-3">
        <Markdown text={chapter.content_md} />
      </div>
    </article>
  );
}
