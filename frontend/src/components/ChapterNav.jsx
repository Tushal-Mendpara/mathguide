import { Link } from "react-router-dom";

export function ChapterNav({ classId, chapters, activeId }) {
  return (
    <nav className="card max-h-[70vh] overflow-auto p-2">
      {chapters.map((chapter) => {
        const active = chapter.id === activeId;
        return (
          <Link
            key={chapter.id}
            to={`/class/${classId}/textbook/${chapter.id}`}
            className={`mb-1 block rounded-lg px-3 py-2 text-sm ${
              active ? "bg-navy text-paper" : "hover:bg-sand"
            }`}
          >
            <span className="flex items-start justify-between gap-2">
              <span>
                <span className={`mr-2 text-xs ${active ? "text-paper/70" : "text-navy/50"}`}>
                  {chapter.chapter_number}
                </span>
                {chapter.title}
              </span>
              <span className="shrink-0 text-xs">
                {chapter.completed ? "✓" : ""}
                {chapter.bookmarked ? " •" : ""}
              </span>
            </span>
          </Link>
        );
      })}
    </nav>
  );
}
