import { useMemo, useState } from "react";

const X_MIN = -8;
const X_MAX = 8;
const Y_MIN = -8;
const Y_MAX = 8;

function Slider({ label, min, max, step, value, onChange }) {
  return (
    <label className="block text-sm">
      <span className="flex justify-between font-semibold text-navy">
        <span>{label}</span>
        <span>{Number(value).toFixed(step < 1 ? 1 : 0)}</span>
      </span>
      <input
        className="mt-1 w-full accent-clay"
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(event) => onChange(Number(event.target.value))}
      />
    </label>
  );
}

export function AlgebraBoard() {
  const [mode, setMode] = useState("linear");
  const [m, setM] = useState(1);
  const [c, setC] = useState(1);
  const [a, setA] = useState(1);
  const [b, setB] = useState(0);
  const [qc, setQc] = useState(-2);

  const width = 640;
  const height = 380;
  const pad = 28;
  const xOf = (x) => pad + ((x - X_MIN) / (X_MAX - X_MIN)) * (width - pad * 2);
  const yOf = (y) => pad + ((Y_MAX - y) / (Y_MAX - Y_MIN)) * (height - pad * 2);

  const equation =
    mode === "linear"
      ? `y = ${formatTerm(m, "x", true)} ${formatConst(c)}`
      : `y = ${formatTerm(a, "x²", true)} ${formatTerm(b, "x")} ${formatConst(qc)}`;

  const segments = useMemo(() => {
    const fn = mode === "linear" ? (x) => m * x + c : (x) => a * x * x + b * x + qc;
    const built = [];
    let current = [];
    for (let i = 0; i <= 200; i += 1) {
      const x = X_MIN + ((X_MAX - X_MIN) * i) / 200;
      const y = fn(x);
      if (!Number.isFinite(y) || y < Y_MIN - 4 || y > Y_MAX + 4) {
        if (current.length > 1) built.push(current);
        current = [];
        continue;
      }
      current.push(`${xOf(x)},${yOf(y)}`);
    }
    if (current.length > 1) built.push(current);
    return built;
  }, [mode, m, c, a, b, qc]);

  const grid = [];
  for (let tick = X_MIN; tick <= X_MAX; tick += 1) {
    grid.push(
      <line
        key={`vx${tick}`}
        x1={xOf(tick)}
        y1={yOf(Y_MIN)}
        x2={xOf(tick)}
        y2={yOf(Y_MAX)}
        stroke={tick === 0 ? "#24344d" : "#e3d9c6"}
        strokeWidth={tick === 0 ? 1.5 : 1}
      />,
    );
    grid.push(
      <line
        key={`hy${tick}`}
        x1={xOf(X_MIN)}
        y1={yOf(tick)}
        x2={xOf(X_MAX)}
        y2={yOf(tick)}
        stroke={tick === 0 ? "#24344d" : "#e3d9c6"}
        strokeWidth={tick === 0 ? 1.5 : 1}
      />,
    );
  }

  return (
    <div className="grid gap-4 lg:grid-cols-[220px_minmax(0,1fr)]">
      <div className="space-y-4">
        <div className="flex gap-2">
          <button className={mode === "linear" ? "btn" : "btn-ghost"} onClick={() => setMode("linear")}>
            Linear
          </button>
          <button className={mode === "quadratic" ? "btn" : "btn-ghost"} onClick={() => setMode("quadratic")}>
            Quadratic
          </button>
        </div>
        {mode === "linear" ? (
          <>
            <Slider label="Slope m" min={-4} max={4} step={0.5} value={m} onChange={setM} />
            <Slider label="Intercept c" min={-6} max={6} step={0.5} value={c} onChange={setC} />
          </>
        ) : (
          <>
            <Slider label="a" min={-2} max={2} step={0.1} value={a} onChange={setA} />
            <Slider label="b" min={-5} max={5} step={0.5} value={b} onChange={setB} />
            <Slider label="c" min={-6} max={6} step={0.5} value={qc} onChange={setQc} />
          </>
        )}
        <p className="font-serif text-2xl text-navy">{equation}</p>
      </div>
      <svg viewBox={`0 0 ${width} ${height}`} className="card h-auto w-full bg-white">
        {grid}
        {segments.map((points) => (
          <polyline key={points[0]} fill="none" stroke="#c0562a" strokeWidth="2.5" points={points.join(" ")} />
        ))}
      </svg>
    </div>
  );
}

function formatTerm(value, variable, first = false) {
  const number = Number(value);
  if (Math.abs(number) < 0.05) return first ? "0" : "";
  const sign = number < 0 ? "− " : first ? "" : "+ ";
  const mag = Math.abs(number);
  const shown = Number.isInteger(mag) ? String(mag) : mag.toFixed(1);
  const coeff = shown === "1" ? "" : shown;
  return `${sign}${coeff}${variable}`;
}

function formatConst(value) {
  const number = Number(value);
  if (Math.abs(number) < 0.05) return "";
  const sign = number < 0 ? "−" : "+";
  const mag = Math.abs(number);
  const shown = Number.isInteger(mag) ? String(mag) : mag.toFixed(1);
  return `${sign} ${shown}`;
}
