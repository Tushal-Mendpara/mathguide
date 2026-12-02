import { create, all } from "mathjs";

const math = create(all, { number: "number" });

const FUNCTIONS = [
  "arcsin", "arccos", "arctan", "asin", "acos", "atan",
  "sqrt", "log10", "sinh", "cosh", "tanh",
  "log", "ln", "exp", "abs",
  "sin", "cos", "tan", "sec", "csc", "cot",
];
const BUILTINS = new Set(FUNCTIONS);

const RESERVED = new Set([
  "x", "y", "t", "theta", "r", "pi", "e", "i", "tau", "phi", "true", "false",
  ...FUNCTIONS,
]);

export function normalize(source) {
  let text = source
    .trim()
    .replace(/[−–]/g, "-")
    .replace(/[×·]/g, "*")
    .replace(/÷/g, "/")
    .replace(/π/g, "pi")
    .replace(/θ/g, "theta")
    .replace(/²/g, "^2")
    .replace(/³/g, "^3")
    .replace(/√/g, "sqrt")
    .toLowerCase();
  text = text.replace(/\|([^|]+)\|/g, "abs($1)");
  text = rewriteCalls(text).replace(/\bln\b/g, "log");
  return text;
}

function rewriteCalls(text) {
  const names = [...FUNCTIONS].sort((a, b) => b.length - a.length);
  let out = "";
  let index = 0;
  while (index < text.length) {
    const name = names.find((item) => text.startsWith(item, index));
    if (!name) {
      out += text[index];
      index += 1;
      continue;
    }
    const prev = out.slice(-1);
    if (/[0-9a-z)]/.test(prev)) out += "*";
    index += name.length;
    if (text[index] === "(") {
      out += name;
      continue;
    }
    const power = text.slice(index).match(/^\s*\^\s*(\d+)\s*/);
    if (power) {
      index += power[0].length;
      const arg = readArgument(text, index);
      if (arg) {
        out += `(${name}(${arg.inner}))^${power[1]}`;
        index += arg.size;
        continue;
      }
      out += name + power[0];
      continue;
    }
    const gap = text.slice(index).match(/^\s*/)[0];
    const arg = readArgument(text, index + gap.length);
    if (arg && !names.some((item) => text.startsWith(item, index + gap.length))) {
      out += `${name}(${arg.raw})`;
      index += gap.length + arg.size;
      continue;
    }
    out += name;
  }
  return out;
}

function readArgument(text, index) {
  const grouped = text.slice(index).match(/^\(([^()]*)\)/);
  if (grouped) return { raw: grouped[1], inner: grouped[1], size: grouped[0].length };
  const token = text.slice(index).match(/^(?:\d*\.?\d+)?[a-z]?/);
  if (!token || !token[0]) return null;
  return { raw: token[0], inner: token[0], size: token[0].length };
}

function splitComparison(text) {
  let depth = 0;
  for (let index = 0; index < text.length; index += 1) {
    const char = text[index];
    if (char === "(") depth += 1;
    else if (char === ")") depth -= 1;
    else if (depth === 0) {
      const pair = text.slice(index, index + 2);
      if (pair === "<=" || pair === ">=") {
        return { op: pair, left: text.slice(0, index).trim(), right: text.slice(index + 2).trim() };
      }
      if (char === "=" || char === "<" || char === ">") {
        return { op: char, left: text.slice(0, index).trim(), right: text.slice(index + 1).trim() };
      }
    }
  }
  return null;
}

function freeSymbols(expr) {
  const node = math.parse(expr);
  const symbols = new Set();
  const functions = new Set();
  node.traverse((item) => {
    if (item.type === "FunctionNode") functions.add(item.fn?.name || item.name);
    if (item.type === "SymbolNode") symbols.add(item.name);
  });
  functions.forEach((name) => symbols.delete(name));
  return [...symbols].filter((name) => !RESERVED.has(name));
}

function compileSide(expr) {
  const compiled = math.compile(expr);
  const params = freeSymbols(expr);
  return { compiled, params };
}

function valueOf(compiled, scope) {
  const safe = {};
  for (const [key, entry] of Object.entries(scope || {})) {
    if (!BUILTINS.has(key)) safe[key] = entry;
  }
  try {
    const value = compiled.evaluate(safe);
    if (typeof value === "number") return Number.isFinite(value) ? value : NaN;
    if (value && typeof value.re === "number" && Math.abs(value.im || 0) < 1e-8) return value.re;
    return NaN;
  } catch {
    return NaN;
  }
}

export function parseLine(source) {
  const raw = normalize(source);
  if (!raw) return { kind: "empty", params: [], label: "" };
  const point = raw.match(/^(?:([A-Za-z])\s*=\s*)?\(\s*([-+]?\d*\.?\d+)\s*,\s*([-+]?\d*\.?\d+)\s*\)$/);
  if (point) {
    return {
      kind: "point",
      params: [],
      label: point[1] || "",
      x: Number(point[2]),
      y: Number(point[3]),
    };
  }
  const slider = raw.match(/^([A-Za-z])\s*=\s*([-+]?\d*\.?\d+)$/);
  if (slider && !RESERVED.has(slider[1].toLowerCase())) {
    return { kind: "slider", params: [], name: slider[1], value: Number(slider[2]) };
  }
  try {
    const comparison = splitComparison(raw);
    if (!comparison) {
      const side = compileSide(raw);
      return {
        kind: "explicit",
        op: "=",
        params: side.params,
        yAt: (x, scope) => valueOf(side.compiled, { ...scope, x }),
      };
    }
    const leftName = comparison.left.match(/^[A-Za-z]$/)?.[0] || "";
    const right = compileSide(comparison.right);
    const left = leftName ? null : compileSide(comparison.left);
    const params = [...new Set([...(left?.params || []), ...right.params])];
    const inequality = comparison.op !== "=";
    if (leftName === "y") {
      return {
        kind: inequality ? "inequality" : "explicit",
        op: comparison.op,
        params,
        yAt: (x, scope) => valueOf(right.compiled, { ...scope, x }),
      };
    }
    if (leftName === "x" && !right.params.includes("y") && !/y/.test(comparison.right)) {
      return {
        kind: "vertical",
        op: comparison.op,
        params,
        xAt: (scope) => valueOf(right.compiled, scope),
      };
    }
    if (leftName === "x") {
      return {
        kind: "xOfY",
        op: comparison.op,
        params,
        xAtY: (y, scope) => valueOf(right.compiled, { ...scope, y }),
      };
    }
    if (leftName === "r") {
      return {
        kind: "polar",
        op: comparison.op,
        params,
        rAt: (theta, scope) => valueOf(right.compiled, { ...scope, theta }),
      };
    }
    const field = (x, y, scope) => {
      const scopeFull = { ...scope, x, y };
      return valueOf(left.compiled, scopeFull) - valueOf(right.compiled, scopeFull);
    };
    return {
      kind: inequality ? "region" : "implicit",
      op: comparison.op,
      params,
      field,
    };
  } catch (error) {
    return { kind: "error", params: [], message: error.message?.replace(/^.*Error:\s*/, "") || "Could not read that expression." };
  }
}

export function sampleExplicit(yAt, view, scope, steps = 520) {
  const segments = [];
  let current = [];
  let previous = null;
  const limit = (view.yMax - view.yMin) * 1.35;
  for (let index = 0; index <= steps; index += 1) {
    const x = view.xMin + ((view.xMax - view.xMin) * index) / steps;
    const y = yAt(x, scope);
    const jump = previous && Number.isFinite(y) && Math.abs(y - previous.y) > limit;
    if (!Number.isFinite(y) || jump) {
      if (current.length > 1) segments.push(current);
      current = [];
      previous = null;
      continue;
    }
    current.push({ x, y });
    previous = { x, y };
  }
  if (current.length > 1) segments.push(current);
  return segments;
}

export function samplePolar(rAt, scope, steps = 720) {
  const points = [];
  for (let index = 0; index <= steps; index += 1) {
    const theta = (Math.PI * 2 * index) / steps;
    const radius = rAt(theta, scope);
    if (!Number.isFinite(radius)) continue;
    points.push({ x: radius * Math.cos(theta), y: radius * Math.sin(theta) });
  }
  return points.length > 1 ? [points] : [];
}

function lerp(a, b, va, vb) {
  if (!Number.isFinite(va) || !Number.isFinite(vb) || va === vb) return (a + b) / 2;
  const t = va / (va - vb);
  return a + (b - a) * Math.min(1, Math.max(0, t));
}

export function sampleImplicit(field, view, scope, cols = 72, rows = 48) {
  const values = [];
  for (let row = 0; row <= rows; row += 1) {
    const y = view.yMax - ((view.yMax - view.yMin) * row) / rows;
    const line = [];
    for (let col = 0; col <= cols; col += 1) {
      const x = view.xMin + ((view.xMax - view.xMin) * col) / cols;
      line.push(field(x, y, scope));
    }
    values.push(line);
  }
  const segments = [];
  for (let row = 0; row < rows; row += 1) {
    for (let col = 0; col < cols; col += 1) {
      const tl = values[row][col];
      const tr = values[row][col + 1];
      const br = values[row + 1][col + 1];
      const bl = values[row + 1][col];
      if (![tl, tr, br, bl].every(Number.isFinite)) continue;
      const x0 = view.xMin + ((view.xMax - view.xMin) * col) / cols;
      const x1 = view.xMin + ((view.xMax - view.xMin) * (col + 1)) / cols;
      const y0 = view.yMax - ((view.yMax - view.yMin) * row) / rows;
      const y1 = view.yMax - ((view.yMax - view.yMin) * (row + 1)) / rows;
      const crossed = [];
      if ((tl > 0) !== (tr > 0)) crossed.push({ x: lerp(x0, x1, tl, tr), y: y0 });
      if ((tr > 0) !== (br > 0)) crossed.push({ x: x1, y: lerp(y0, y1, tr, br) });
      if ((bl > 0) !== (br > 0)) crossed.push({ x: lerp(x0, x1, bl, br), y: y1 });
      if ((tl > 0) !== (bl > 0)) crossed.push({ x: x0, y: lerp(y0, y1, tl, bl) });
      if (crossed.length === 2) segments.push(crossed);
      else if (crossed.length === 4) {
        const diagonal = (tl > 0) === (br > 0);
        segments.push(diagonal ? [crossed[0], crossed[3]] : [crossed[0], crossed[1]]);
        segments.push(diagonal ? [crossed[1], crossed[2]] : [crossed[2], crossed[3]]);
      }
    }
  }
  return segments;
}

export function sampleDerivative(yAt, view, scope) {
  const h = (view.xMax - view.xMin) / 400;
  return sampleExplicit((x, inner) => {
    const ahead = yAt(x + h, inner);
    const behind = yAt(x - h, inner);
    if (!Number.isFinite(ahead) || !Number.isFinite(behind)) return NaN;
    return (ahead - behind) / (2 * h);
  }, view, scope, 360);
}

export function rootsOf(yAt, view, scope) {
  const steps = 240;
  const found = [];
  let previousX = view.xMin;
  let previousY = yAt(previousX, scope);
  for (let index = 1; index <= steps; index += 1) {
    const x = view.xMin + ((view.xMax - view.xMin) * index) / steps;
    const y = yAt(x, scope);
    if (Number.isFinite(previousY) && Number.isFinite(y) && previousY === 0) {
      found.push(previousX);
    } else if (Number.isFinite(previousY) && Number.isFinite(y) && previousY * y < 0) {
      let left = previousX;
      let right = x;
      let yLeft = previousY;
      for (let step = 0; step < 24; step += 1) {
        const mid = (left + right) / 2;
        const yMid = yAt(mid, scope);
        if (!Number.isFinite(yMid)) break;
        if (yLeft * yMid <= 0) right = mid;
        else {
          left = mid;
          yLeft = yMid;
        }
      }
      found.push((left + right) / 2);
    }
    previousX = x;
    previousY = y;
  }
  return found.slice(0, 6);
}

export function intersections(first, second, view, scope) {
  return rootsOf((x, inner) => first(x, inner) - second(x, inner), view, scope).map((x) => ({
    x,
    y: first(x, scope),
  }));
}

export function niceStep(span) {
  const raw = Math.abs(span) / 10 || 1;
  const power = 10 ** Math.floor(Math.log10(raw));
  const scaled = raw / power;
  const nice = scaled < 1.5 ? 1 : scaled < 3.5 ? 2 : scaled < 7.5 ? 5 : 10;
  return nice * power;
}

export function zoomAt(view, px, py, width, height, factor) {
  const x = view.xMin + (px / width) * (view.xMax - view.xMin);
  const y = view.yMax - (py / height) * (view.yMax - view.yMin);
  let xSpan = (view.xMax - view.xMin) * factor;
  let ySpan = (view.yMax - view.yMin) * factor;
  xSpan = Math.min(400, Math.max(0.05, xSpan));
  ySpan = Math.min(400, Math.max(0.05, ySpan));
  return {
    xMin: x - xSpan * (px / width),
    xMax: x + xSpan * (1 - px / width),
    yMin: y - ySpan * (1 - py / height),
    yMax: y + ySpan * (py / height),
  };
}

export function panBy(view, dx, dy, width, height) {
  const xSpan = view.xMax - view.xMin;
  const ySpan = view.yMax - view.yMin;
  const shiftX = (-dx / width) * xSpan;
  const shiftY = (dy / height) * ySpan;
  return {
    xMin: view.xMin + shiftX,
    xMax: view.xMax + shiftX,
    yMin: view.yMin + shiftY,
    yMax: view.yMax + shiftY,
  };
}

export function formatNumber(value) {
  if (!Number.isFinite(value)) return "—";
  const rounded = Math.round(value * 1000) / 1000;
  return String(rounded);
}
