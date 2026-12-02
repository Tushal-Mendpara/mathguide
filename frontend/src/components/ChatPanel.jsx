import { useEffect, useRef } from "react";

export function ChatPanel({ messages, draft, setDraft, onSend, busy }) {
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <div className="card flex h-[68vh] flex-col">
      <div className="flex-1 space-y-3 overflow-auto p-4">
        {messages.length === 0 && (
          <p className="text-sm text-navy/70">
            Ask for a formula, a step-by-step solution, or a similar problem from this class.
          </p>
        )}
        {messages.map((message) => (
          <div
            key={message.id}
            className={`max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-3 text-sm leading-6 ${
              message.role === "user"
                ? "ml-auto bg-navy text-paper"
                : message.rejected
                  ? "border border-clay/40 bg-[#f8efe8] text-ink"
                  : "bg-sand text-ink"
            }`}
          >
            {message.content}
          </div>
        ))}
        <div ref={endRef} />
      </div>
      <form
        className="flex gap-2 border-t border-line p-3"
        onSubmit={(event) => {
          event.preventDefault();
          onSend();
        }}
      >
        <input
          className="field"
          value={draft}
          placeholder="Ask a maths question from this class"
          onChange={(event) => setDraft(event.target.value)}
        />
        <button className="btn" disabled={busy || !draft.trim()}>
          {busy ? "Thinking…" : "Send"}
        </button>
      </form>
    </div>
  );
}
