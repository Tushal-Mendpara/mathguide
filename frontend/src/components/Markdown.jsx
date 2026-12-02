function inline(text, keyPrefix) {
  const parts = [];
  const pattern = /(\*\*[^*]+\*\*|`[^`]+`)/g;
  let last = 0;
  let match;
  while ((match = pattern.exec(text))) {
    if (match.index > last) parts.push(text.slice(last, match.index));
    const token = match[0];
    if (token.startsWith("**")) {
      parts.push(
        <strong key={`${keyPrefix}-${match.index}`} className="font-semibold">
          {token.slice(2, -2)}
        </strong>,
      );
    } else {
      parts.push(
        <code key={`${keyPrefix}-${match.index}`} className="rounded bg-sand px-1 py-0.5 text-[0.92em]">
          {token.slice(1, -1)}
        </code>,
      );
    }
    last = match.index + token.length;
  }
  if (last < text.length) parts.push(text.slice(last));
  return parts;
}

export function Markdown({ text }) {
  const lines = (text || "").replace(/\r\n/g, "\n").split("\n");
  const blocks = [];
  let list = [];
  let paragraph = [];

  function flushParagraph() {
    if (!paragraph.length) return;
    const content = paragraph.join(" ");
    blocks.push(
      <p key={`p-${blocks.length}`} className="leading-7 text-ink/90">
        {inline(content, `p-${blocks.length}`)}
      </p>,
    );
    paragraph = [];
  }

  function flushList() {
    if (!list.length) return;
    blocks.push(
      <ul key={`ul-${blocks.length}`} className="list-disc space-y-1 pl-5 text-ink/90">
        {list.map((item, index) => (
          <li key={index}>{inline(item, `li-${blocks.length}-${index}`)}</li>
        ))}
      </ul>,
    );
    list = [];
  }

  lines.forEach((line) => {
    const trimmed = line.trim();
    if (!trimmed) {
      flushParagraph();
      flushList();
      return;
    }
    if (trimmed.startsWith("- ")) {
      flushParagraph();
      list.push(trimmed.slice(2));
      return;
    }
    flushList();
    if (trimmed.startsWith("### ")) {
      flushParagraph();
      blocks.push(
        <h3 key={`h-${blocks.length}`} className="font-serif text-xl text-navy">
          {trimmed.slice(4)}
        </h3>,
      );
      return;
    }
    if (trimmed.startsWith("## ")) {
      flushParagraph();
      blocks.push(
        <h2 key={`h-${blocks.length}`} className="font-serif text-2xl text-navy">
          {trimmed.slice(3)}
        </h2>,
      );
      return;
    }
    if (trimmed.startsWith("# ")) {
      flushParagraph();
      blocks.push(
        <h1 key={`h-${blocks.length}`} className="font-serif text-4xl text-ink">
          {trimmed.slice(2)}
        </h1>,
      );
      return;
    }
    if (/^\d+\.\s/.test(trimmed)) {
      flushParagraph();
      paragraph.push(trimmed);
      flushParagraph();
      return;
    }
    paragraph.push(trimmed);
  });
  flushParagraph();
  flushList();

  return <div className="space-y-4">{blocks}</div>;
}
