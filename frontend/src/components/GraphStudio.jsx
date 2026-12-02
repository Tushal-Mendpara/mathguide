import { useEffect, useMemo, useRef, useState } from "react";
import {
  formatNumber,
  intersections,
  niceStep,
  panBy,
  parseLine,
  rootsOf,
  sampleDerivative,
  sampleExplicit,
  sampleImplicit,
  samplePolar,
  zoomAt,
} from "../graph/engine";

const COLORS = ["#c0562a", "#24344d", "#2d6a4f", "#8a4b2f", "#3d5a80", "#9a3b4a", "#6b5b2a", "#3f6f8a"];

const EXAMPLES = [
  { name: "Line and parabola", lines: ["y = x", "y = x^2 - 2"] },
  { name: "Circle", lines: ["x^2 + y^2 = 16", "(3, 2)"] },
  { name: "Sine and cosine", lines: ["y = sin(x)", "y = cos(x)"] },
  { name: "Sine family", lines: ["a = 1", "b = 2", "y = a sin(b x)"] },
  { name: "Absolute value", lines: ["y = abs(x)", "y = 3 - abs(x)"] },
  { name: "Shaded region", lines: ["y < 4 - x^2"] },
  { name: "Polar rose", lines: ["r = 2 + sin(4 theta)"] },
];

let nextId = 3;

function blankRow(text, index) {
  nextId += 1;
  return { id: nextId, text, color: COLORS[index % COLORS.length], hidden: false };
}

function toMath(x, y, view, width, height) {
  return {
    x: view.xMin + (x / width) * (view.xMax - view.xMin),
    y: view.yMax - (y / height) * (view.yMax - view.yMin),
  };
}

function toPixel(x, y, view, width, height) {
  return {
    x: ((x - view.xMin) / (view.xMax - view.xMin)) * width,
    y: ((view.yMax - y) / (view.yMax - view.yMin)) * height,
  };
}

export function GraphStudio() {
  const frameRef = useRef(null);
  const canvasRef = useRef(null);
  const overlayRef = useRef(null);
  const [rows, setRows] = useState([
    { id: 1, text: "y = x^2 - 2", color: COLORS[0], hidden: false },
    { id: 2, text: "y = x", color: COLORS[1], hidden: false },
  ]);
  const [params, setParams] = useState({});
  const [view, setView] = useState({ xMin: -10, xMax: 10, yMin: -6.5, yMax: 6.5 });
  const [derivative, setDerivative] = useState(false);
  const [gridOn, setGridOn] = useState(true);
  const [readout, setReadout] = useState("Move over the grid");
  const drag = useRef(null);

  const compiled = useMemo(
    () => rows.map((row) => ({ ...row, model: row.hidden ? { kind: "empty", params: [] } : parseLine(row.text) })),
    [rows],
  );

  useEffect(() => {
    const needed = new Set();
    for (const row of compiled) {
      for (const name of row.model.params || []) needed.add(name);
    }
    setParams((current) => {
      const next = {};
      for (const name of needed) next[name] = current[name] ?? 1;
      const same =
        Object.keys(current).length === needed.size &&
        [...needed].every((name) => current[name] === next[name]);
      return same ? current : next;
    });
  }, [compiled]);

  const scope = useMemo(() => {
    const next = { ...params };
    for (const row of compiled) {
      if (row.model.kind === "slider") next[row.model.name] = row.model.value;
    }
    return next;
  }, [compiled, params]);

  useEffect(() => {
    const explicits = compiled.filter((row) => row.model.kind === "explicit" && row.model.yAt && !row.hidden);
    if (!explicits.length) return;
    let lo = Infinity;
    let hi = -Infinity;
    let finite = 0;
    for (const row of explicits) {
      for (let i = 0; i <= 60; i += 1) {
        const x = -10 + (20 * i) / 60;
        const y = row.model.yAt(x, scope);
        if (!Number.isFinite(y) || Math.abs(y) > 30) continue;
        lo = Math.min(lo, y);
        hi = Math.max(hi, y);
        finite += 1;
      }
    }
    if (finite < 8 || hi - lo >= 8 || hi - lo < 0.05) return;
    const pad = Math.max(0.6, (hi - lo) * 0.35);
    setView((current) => {
      const yMin = lo - pad;
      const yMax = hi + pad;
      if (Math.abs(current.yMin - yMin) < 0.2 && Math.abs(current.yMax - yMax) < 0.2) return current;
      return { ...current, yMin, yMax };
    });
  }, [compiled, scope]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const ratio = window.devicePixelRatio || 1;
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    canvas.width = Math.floor(width * ratio);
    canvas.height = Math.floor(height * ratio);
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = "#fffdf8";
    ctx.fillRect(0, 0, width, height);
    drawGrid(ctx, width, height, view, gridOn);
    for (const row of compiled) {
      drawModel(ctx, row, view, scope, width, height, derivative);
    }
  }, [compiled, view, scope, derivative, gridOn]);

  function pointerMath(event) {
    const rect = canvasRef.current.getBoundingClientRect();
    return {
      px: event.clientX - rect.left,
      py: event.clientY - rect.top,
      ...toMath(event.clientX - rect.left, event.clientY - rect.top, view, rect.width, rect.height),
      width: rect.width,
      height: rect.height,
    };
  }

  function onPointerDown(event) {
    const point = pointerMath(event);
    const hit = nearestPoint(compiled, point, view);
    drag.current = hit ? { kind: "point", id: hit.id, ...point } : { kind: "pan", ...point };
    event.currentTarget.setPointerCapture(event.pointerId);
  }

  function onPointerMove(event) {
    const point = pointerMath(event);
    if (drag.current?.kind === "pan") {
      setView((current) => panBy(current, point.px - drag.current.px, point.py - drag.current.py, point.width, point.height));
      drag.current = { ...drag.current, px: point.px, py: point.py };
    } else if (drag.current?.kind === "point") {
      setRows((current) =>
        current.map((row) =>
          row.id === drag.current.id
            ? { ...row, text: row.text.replace(/\(.*\)/, `(${formatNumber(point.x)}, ${formatNumber(point.y)})`) }
            : row,
        ),
      );
    }
    const traced = traceCurve(compiled, point, view, scope);
    setReadout(
      traced
        ? `x = ${formatNumber(traced.x)}    y = ${formatNumber(traced.y)}`
        : `x = ${formatNumber(point.x)}    y = ${formatNumber(point.y)}`,
    );
    drawOverlay(traced, point);
  }

  function drawOverlay(traced, point) {
    const canvas = overlayRef.current;
    const base = canvasRef.current;
    if (!canvas || !base) return;
    const ratio = window.devicePixelRatio || 1;
    canvas.width = Math.floor(base.clientWidth * ratio);
    canvas.height = Math.floor(base.clientHeight * ratio);
    const ctx = canvas.getContext("2d");
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, base.clientWidth, base.clientHeight);
    ctx.strokeStyle = "rgba(36,52,77,0.25)";
    ctx.setLineDash([3, 4]);
    ctx.beginPath();
    ctx.moveTo(point.px, 0);
    ctx.lineTo(point.px, base.clientHeight);
    ctx.moveTo(0, point.py);
    ctx.lineTo(base.clientWidth, point.py);
    ctx.stroke();
    ctx.setLineDash([]);
    if (!traced) return;
    const pixel = toPixel(traced.x, traced.y, view, base.clientWidth, base.clientHeight);
    ctx.fillStyle = traced.color;
    ctx.beginPath();
    ctx.arc(pixel.x, pixel.y, 4.5, 0, Math.PI * 2);
    ctx.fill();
  }

  function onPointerUp() {
    drag.current = null;
  }

  useEffect(() => {
    const node = frameRef.current;
    if (!node) return undefined;
    const listener = (event) => {
      event.preventDefault();
      const rect = node.getBoundingClientRect();
      const factor = event.deltaY > 0 ? 1.08 : 0.92;
      setView((current) => zoomAt(current, event.clientX - rect.left, event.clientY - rect.top, rect.width, rect.height, factor));
    };
    node.addEventListener("wheel", listener, { passive: false });
    return () => node.removeEventListener("wheel", listener);
  }, []);

  function onDoubleClick(event) {
    const point = pointerMath(event);
    setRows((current) => [
      ...current,
      blankRow(`(${formatNumber(point.x)}, ${formatNumber(point.y)})`, current.length),
    ]);
  }

  const analysis = useMemo(() => describe(compiled, view, scope), [compiled, view, scope]);
  const sliders = sliderList(compiled, params);

  return (
    <div className="grid gap-4 xl:grid-cols-[300px_minmax(0,1fr)]">
      <aside className="card space-y-3 p-3">
        <div className="flex items-center justify-between">
          <h2 className="font-serif text-2xl">Expressions</h2>
          <button className="btn" onClick={() => setRows((current) => [...current, blankRow("", current.length)])}>
            Add
          </button>
        </div>
        <ul className="space-y-2">
          {rows.map((row) => {
            const model = compiled.find((item) => item.id === row.id)?.model;
            return (
              <li key={row.id} className="rounded-xl border border-line bg-white p-2">
                <div className="flex items-center gap-2">
                  <button
                    aria-label={row.hidden ? "Show expression" : "Hide expression"}
                    className="h-4 w-4 shrink-0 rounded-full border border-white shadow"
                    style={{ background: row.hidden ? "#e3d9c6" : row.color }}
                    onClick={() =>
                      setRows((current) => current.map((item) => (item.id === row.id ? { ...item, hidden: !item.hidden } : item)))
                    }
                  />
                  <input
                    className="field font-mono"
                    value={row.text}
                    placeholder="y = sin(x)"
                    onChange={(event) =>
                      setRows((current) => current.map((item) => (item.id === row.id ? { ...item, text: event.target.value } : item)))
                    }
                  />
                  <button
                    className="btn-ghost px-2"
                    aria-label="Remove expression"
                    onClick={() => setRows((current) => current.filter((item) => item.id !== row.id))}
                  >
                    ×
                  </button>
                </div>
                {model?.kind === "error" && <p className="mt-1 text-xs text-clay">{model.message}</p>}
              </li>
            );
          })}
        </ul>
        {sliders.length > 0 && (
          <div className="space-y-3 border-t border-line pt-3">
            <p className="text-xs font-semibold uppercase tracking-wide text-navy/60">Parameters</p>
            {sliders.map((slider) => (
              <label key={slider.name} className="block text-sm">
                <span className="flex justify-between font-semibold text-navy">
                  <span>{slider.name}</span>
                  <span>{formatNumber(slider.value)}</span>
                </span>
                <input
                  className="mt-1 w-full accent-clay"
                  type="range"
                  min={-8}
                  max={8}
                  step={0.1}
                  value={slider.value}
                  onChange={(event) => {
                    const value = Number(event.target.value);
                    const written = compiled.some((row) => row.model.kind === "slider" && row.model.name === slider.name);
                    if (written) {
                      setRows((current) =>
                        current.map((row) => {
                          const model = parseLine(row.text);
                          return model.kind === "slider" && model.name === slider.name
                            ? { ...row, text: `${slider.name} = ${formatNumber(value)}` }
                            : row;
                        }),
                      );
                    } else {
                      setParams((current) => ({ ...current, [slider.name]: value }));
                    }
                  }}
                />
              </label>
            ))}
          </div>
        )}
        <label className="block text-sm">
          <span className="font-semibold text-navy">Examples</span>
          <select
            className="field mt-1"
            defaultValue=""
            onChange={(event) => {
              const example = EXAMPLES.find((item) => item.name === event.target.value);
              if (!example) return;
              setRows(example.lines.map((line, index) => blankRow(line, index)));
              setParams({});
              setView({ xMin: -10, xMax: 10, yMin: -6.5, yMax: 6.5 });
            }}
          >
            <option value="">Load an example</option>
            {EXAMPLES.map((example) => (
              <option key={example.name}>{example.name}</option>
            ))}
          </select>
        </label>
        <p className="text-xs leading-5 text-navy/60">
          Type y = sin(x), y = sinx, y = cos x, or y = |x|. x is in radians. A circle is x^2 + y^2 = 16. Scroll to zoom, drag to pan, double-click to drop a point.
        </p>
      </aside>
      <div className="space-y-3">
        <div className="relative" ref={frameRef}>
          <canvas ref={canvasRef} className="card h-[520px] w-full cursor-crosshair" />
          <canvas
            ref={overlayRef}
            className="absolute inset-0 h-[520px] w-full cursor-crosshair"
            onPointerDown={onPointerDown}
            onPointerMove={onPointerMove}
            onPointerUp={onPointerUp}
            onDoubleClick={onDoubleClick}
          />
          <div className="pointer-events-none absolute left-3 top-3 rounded-lg bg-card/90 px-3 py-1 font-mono text-xs text-navy shadow-desk">
            {readout}
          </div>
          <div className="absolute right-3 top-3 flex gap-2">
            <button className="btn-ghost bg-card" onClick={() => setView((current) => zoomAbout(current, 0.8))}>
              +
            </button>
            <button className="btn-ghost bg-card" onClick={() => setView((current) => zoomAbout(current, 1.25))}>
              −
            </button>
            <button className="btn-ghost bg-card" onClick={() => setView({ xMin: -10, xMax: 10, yMin: -6.5, yMax: 6.5 })}>
              Reset
            </button>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <button className={derivative ? "btn" : "btn-ghost"} onClick={() => setDerivative((current) => !current)}>
            Derivative
          </button>
          <button className={gridOn ? "btn" : "btn-ghost"} onClick={() => setGridOn((current) => !current)}>
            Grid
          </button>
        </div>
        <div className="grid gap-3 md:grid-cols-2">
          <section className="card p-4">
            <h3 className="font-serif text-xl">On this view</h3>
            {analysis.length === 0 ? (
              <p className="mt-2 text-sm text-navy/70">Intercepts and crossings appear here when a curve is in view.</p>
            ) : (
              <ul className="mt-2 space-y-2 text-sm text-navy">
                {analysis.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            )}
          </section>
          <ValueTable rows={compiled} scope={scope} />
        </div>
      </div>
    </div>
  );
}

function sliderList(compiled, params) {
  const values = { ...params };
  const names = [];
  for (const row of compiled) {
    if (row.model.kind === "slider") {
      values[row.model.name] = row.model.value;
      if (!names.includes(row.model.name)) names.push(row.model.name);
    }
    for (const name of row.model.params || []) {
      if (!names.includes(name)) names.push(name);
    }
  }
  return names.map((name) => ({ name, value: values[name] ?? 1 }));
}

function zoomAbout(view, factor) {
  const xMid = (view.xMin + view.xMax) / 2;
  const yMid = (view.yMin + view.yMax) / 2;
  const xSpan = ((view.xMax - view.xMin) * factor) / 2;
  const ySpan = ((view.yMax - view.yMin) * factor) / 2;
  return { xMin: xMid - xSpan, xMax: xMid + xSpan, yMin: yMid - ySpan, yMax: yMid + ySpan };
}

function describe(compiled, view, scope) {
  const lines = [];
  const explicits = compiled.filter((row) => row.model.kind === "explicit" && row.model.yAt);
  for (const row of explicits) {
    const y0 = row.model.yAt(0, scope);
    if (Number.isFinite(y0) && y0 >= view.yMin && y0 <= view.yMax) {
      lines.push(`${row.text}: crosses the y-axis at ${formatNumber(y0)}`);
    }
    const roots = rootsOf(row.model.yAt, view, scope).filter((root) => root >= view.xMin && root <= view.xMax);
    if (roots.length) lines.push(`${row.text}: x-intercepts ${roots.map(formatNumber).join(", ")}`);
  }
  if (explicits.length >= 2) {
    const hits = intersections(explicits[0].model.yAt, explicits[1].model.yAt, view, scope).filter(
      (hit) => Number.isFinite(hit.y) && hit.y >= view.yMin && hit.y <= view.yMax,
    );
    if (hits.length) {
      lines.push(
        `Crossing of the first two curves: ${hits.map((hit) => `(${formatNumber(hit.x)}, ${formatNumber(hit.y)})`).join("  ")}`,
      );
    }
  }
  return lines.slice(0, 6);
}

function ValueTable({ rows, scope }) {
  const curve = rows.find((row) => row.model.kind === "explicit" && row.model.yAt);
  const values = [];
  if (curve) {
    for (let x = -3; x <= 3; x += 1) values.push({ x, y: curve.model.yAt(x, scope) });
  }
  return (
    <section className="card p-4">
      <h3 className="font-serif text-xl">Value table</h3>
      {!curve ? (
        <p className="mt-2 text-sm text-navy/70">Add a curve in x to fill the table.</p>
      ) : (
        <table className="mt-2 w-full text-left text-sm">
          <thead>
            <tr className="text-navy/60">
              <th className="py-1 font-semibold">x</th>
              <th className="py-1 font-semibold">{curve.text}</th>
            </tr>
          </thead>
          <tbody>
            {values.map((row) => (
              <tr key={row.x} className="border-t border-line font-mono">
                <td className="py-1">{row.x}</td>
                <td className="py-1">{formatNumber(row.y)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}

function drawGrid(ctx, width, height, view, gridOn) {
  const xStep = niceStep(view.xMax - view.xMin);
  const yStep = niceStep(view.yMax - view.yMin);
  ctx.lineWidth = 1;
  ctx.font = "11px sans-serif";
  ctx.fillStyle = "#24344d";
  if (gridOn) {
    ctx.strokeStyle = "#e3d9c6";
    ctx.beginPath();
    for (let x = Math.ceil(view.xMin / xStep) * xStep; x <= view.xMax; x += xStep) {
      const px = toPixel(x, 0, view, width, height).x;
      ctx.moveTo(px, 0);
      ctx.lineTo(px, height);
    }
    for (let y = Math.ceil(view.yMin / yStep) * yStep; y <= view.yMax; y += yStep) {
      const py = toPixel(0, y, view, width, height).y;
      ctx.moveTo(0, py);
      ctx.lineTo(width, py);
    }
    ctx.stroke();
  }
  ctx.strokeStyle = "#24344d";
  ctx.lineWidth = 1.4;
  ctx.beginPath();
  const origin = toPixel(0, 0, view, width, height);
  ctx.moveTo(0, origin.y);
  ctx.lineTo(width, origin.y);
  ctx.moveTo(origin.x, 0);
  ctx.lineTo(origin.x, height);
  ctx.stroke();
  ctx.fillStyle = "#24344d";
  for (let x = Math.ceil(view.xMin / xStep) * xStep; x <= view.xMax; x += xStep) {
    if (Math.abs(x) < xStep / 5) continue;
    const px = toPixel(x, 0, view, width, height);
    ctx.fillText(formatNumber(x), px.x + 2, Math.min(height - 4, Math.max(12, px.y - 4)));
  }
}

function drawModel(ctx, row, view, scope, width, height, derivative) {
  const { model, color } = row;
  ctx.save();
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = 2.4;
  ctx.lineJoin = "round";
  if (model.kind === "explicit" || model.kind === "inequality") {
    const segments = sampleExplicit(model.yAt, view, scope);
    if (model.kind === "inequality") shadeExplicit(ctx, segments, model.op, view, width, height, color);
    strokeSegments(ctx, segments, view, width, height);
    if (derivative && model.kind === "explicit") {
      ctx.save();
      ctx.setLineDash([5, 4]);
      ctx.globalAlpha = 0.75;
      strokeSegments(ctx, sampleDerivative(model.yAt, view, scope), view, width, height);
      ctx.restore();
    }
  } else if (model.kind === "vertical" && model.op === "=") {
    const x = model.xAt(scope);
    if (Number.isFinite(x)) {
      const px = toPixel(x, 0, view, width, height).x;
      ctx.beginPath();
      ctx.moveTo(px, 0);
      ctx.lineTo(px, height);
      ctx.stroke();
    }
  } else if (model.kind === "xOfY") {
    const segments = sampleExplicit((y, inner) => model.xAtY(y, inner), { ...view, xMin: view.yMin, xMax: view.yMax, yMin: view.xMin, yMax: view.xMax }, scope).map(
      (segment) => segment.map((point) => ({ x: point.y, y: point.x })),
    );
    strokeSegments(ctx, segments, view, width, height);
  } else if (model.kind === "polar") {
    strokeSegments(ctx, samplePolar(model.rAt, scope), view, width, height);
  } else if (model.kind === "implicit" || model.kind === "region") {
    if (model.kind === "region") shadeRegion(ctx, model, view, scope, width, height, color);
    const segments = sampleImplicit(model.field, view, scope);
    ctx.beginPath();
    for (const [start, end] of segments) {
      const a = toPixel(start.x, start.y, view, width, height);
      const b = toPixel(end.x, end.y, view, width, height);
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
    }
    ctx.stroke();
  } else if (model.kind === "point") {
    const pixel = toPixel(model.x, model.y, view, width, height);
    ctx.beginPath();
    ctx.arc(pixel.x, pixel.y, 5, 0, Math.PI * 2);
    ctx.fill();
    if (model.label) ctx.fillText(model.label, pixel.x + 7, pixel.y - 7);
  }
  ctx.restore();
}

function strokeSegments(ctx, segments, view, width, height) {
  for (const segment of segments) {
    ctx.beginPath();
    segment.forEach((point, index) => {
      const pixel = toPixel(point.x, point.y, view, width, height);
      if (index === 0) ctx.moveTo(pixel.x, pixel.y);
      else ctx.lineTo(pixel.x, pixel.y);
    });
    ctx.stroke();
  }
}

function shadeExplicit(ctx, segments, op, view, width, height, color) {
  ctx.save();
  ctx.globalAlpha = 0.16;
  ctx.fillStyle = color;
  const bottom = op.includes("<");
  for (const segment of segments) {
    if (segment.length < 2) continue;
    ctx.beginPath();
    segment.forEach((point, index) => {
      const pixel = toPixel(point.x, point.y, view, width, height);
      if (index === 0) ctx.moveTo(pixel.x, pixel.y);
      else ctx.lineTo(pixel.x, pixel.y);
    });
    const last = toPixel(segment[segment.length - 1].x, segment[segment.length - 1].y, view, width, height);
    const first = toPixel(segment[0].x, segment[0].y, view, width, height);
    ctx.lineTo(last.x, bottom ? height : 0);
    ctx.lineTo(first.x, bottom ? height : 0);
    ctx.closePath();
    ctx.fill();
  }
  ctx.restore();
}

function shadeRegion(ctx, model, view, scope, width, height, color) {
  const step = 6;
  ctx.save();
  ctx.globalAlpha = 0.18;
  ctx.fillStyle = color;
  for (let py = 0; py < height; py += step) {
    for (let px = 0; px < width; px += step) {
      const math = toMath(px, py, view, width, height);
      const value = model.field(math.x, math.y, scope);
      if (!Number.isFinite(value)) continue;
      const inside =
        (model.op === "<" && value < 0) ||
        (model.op === ">" && value > 0) ||
        (model.op === "<=" && value <= 0) ||
        (model.op === ">=" && value >= 0);
      if (inside) ctx.fillRect(px, py, step, step);
    }
  }
  ctx.restore();
}

function nearestPoint(compiled, pointer, view) {
  let best = null;
  for (const row of compiled) {
    if (row.model.kind !== "point") continue;
    const pixel = toPixel(row.model.x, row.model.y, view, pointer.width, pointer.height);
    const distance = Math.hypot(pixel.x - pointer.px, pixel.y - pointer.py);
    if (distance < 12 && (!best || distance < best.distance)) best = { id: row.id, distance };
  }
  return best;
}

function traceCurve(compiled, pointer, view, scope) {
  let best = null;
  for (const row of compiled) {
    if (!row.model.yAt) continue;
    const y = row.model.yAt(pointer.x, scope);
    if (!Number.isFinite(y)) continue;
    const pixel = toPixel(pointer.x, y, view, pointer.width, pointer.height);
    const distance = Math.abs(pixel.y - pointer.py);
    if (distance < 14 && (!best || distance < best.distance)) {
      best = { x: pointer.x, y, color: row.color, distance };
    }
  }
  return best;
}
