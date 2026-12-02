export function QuestionCard({ index, item, value, onChange, reveal }) {
  const correct = reveal && item.is_correct;
  return (
    <article className={`card p-4 ${reveal ? (correct ? "ring-1 ring-moss" : "ring-1 ring-clay/50") : ""}`}>
      <p className="text-xs font-semibold uppercase tracking-wide text-navy/60">Question {index}</p>
      <p className="mt-2 text-base leading-7">{item.prompt}</p>
      {item.options ? (
        <div className="mt-3 space-y-2">
          {item.options.map((option) => (
            <label key={option} className="flex items-center gap-2 text-sm">
              <input
                type="radio"
                name={`q-${item.id}`}
                checked={value === option}
                disabled={reveal}
                onChange={() => onChange(option)}
              />
              <span>{option}</span>
            </label>
          ))}
        </div>
      ) : (
        <input
          className="field mt-3"
          value={value}
          disabled={reveal}
          inputMode="decimal"
          placeholder="Your answer"
          onChange={(event) => onChange(event.target.value)}
        />
      )}
      {reveal && (
        <div className="mt-3 rounded-lg bg-sand/70 p-3 text-sm leading-6">
          <p className={correct ? "font-semibold text-moss" : "font-semibold text-clay"}>
            {correct ? "Correct" : "Not quite"}
          </p>
          <p className="mt-1">Answer: {item.correct_answer}</p>
          {item.student_answer ? <p>Your answer: {item.student_answer}</p> : <p>No answer submitted.</p>}
          <p className="mt-2 whitespace-pre-wrap">{item.solution_text}</p>
        </div>
      )}
    </article>
  );
}
