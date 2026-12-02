import { useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client";
import { QuestionCard } from "../components/QuestionCard";

export default function Test() {
  const { classId, testId } = useParams();
  const [test, setTest] = useState(null);
  const [answers, setAnswers] = useState({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [left, setLeft] = useState(null);
  const answersRef = useRef({});
  const once = useRef(false);

  useEffect(() => {
    once.current = false;
    api(`/classes/${classId}/tests/${testId}`)
      .then((data) => {
        setTest(data);
        const seed = {};
        data.items.forEach((item) => {
          if (item.student_answer) seed[item.id] = item.student_answer;
        });
        setAnswers(seed);
        answersRef.current = seed;
      })
      .catch((err) => setError(err.message));
  }, [classId, testId]);

  useEffect(() => {
    answersRef.current = answers;
  }, [answers]);

  async function submit() {
    if (!test || test.submitted_at || once.current) return;
    once.current = true;
    setBusy(true);
    setError("");
    try {
      const payload = {
        answers: test.items.map((item) => ({
          item_id: item.id,
          answer: answersRef.current[item.id] || "",
        })),
      };
      const graded = await api(`/classes/${classId}/tests/${testId}/submit`, { method: "POST", body: payload });
      setTest(graded);
    } catch (err) {
      once.current = false;
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    if (!test?.timed || test.submitted_at || !test.time_limit_sec) return;
    const end = new Date(test.started_at).getTime() + test.time_limit_sec * 1000;
    const tick = () => {
      const seconds = Math.max(0, Math.round((end - Date.now()) / 1000));
      setLeft(seconds);
      if (seconds <= 0) submit();
    };
    tick();
    const id = setInterval(tick, 400);
    return () => clearInterval(id);
  }, [test]);

  if (error && !test) return <p className="text-clay">{error}</p>;
  if (!test) return <p>Building the test…</p>;

  const reveal = Boolean(test.submitted_at);
  const percent = test.total ? Math.round((test.score / test.total) * 100) : 0;
  const clock = left === null ? "" : `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}`;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="font-serif text-4xl">{reveal ? "Result" : "Practice test"}</h1>
          <p className="text-navy/70">{test.chapter_title || "Mixed from this class"}</p>
        </div>
        {test.timed && !reveal && <p className="font-serif text-3xl text-clay">{clock}</p>}
      </div>
      {reveal && (
        <div className="card p-4">
          <p className="font-serif text-3xl">{test.score}/{test.total}</p>
          <p className="text-sm text-navy/70">{percent}% correct. The steps are under each question.</p>
        </div>
      )}
      {test.items.map((item, index) => (
        <QuestionCard
          key={item.id}
          index={index + 1}
          item={item}
          value={answers[item.id] || ""}
          reveal={reveal}
          onChange={(value) => setAnswers((prev) => ({ ...prev, [item.id]: value }))}
        />
      ))}
      {error && <p className="text-sm text-clay">{error}</p>}
      <div className="flex gap-2">
        {!reveal && (
          <button className="btn" disabled={busy} onClick={submit}>
            {busy ? "Marking…" : "Submit answers"}
          </button>
        )}
        <Link className="btn-ghost" to={`/class/${classId}/practice`}>Back to practice</Link>
      </div>
    </div>
  );
}
