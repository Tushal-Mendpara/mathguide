import { GraphStudio } from "../components/GraphStudio";

export default function Visualize() {
  return (
    <div className="space-y-4">
      <div>
        <h1 className="font-serif text-4xl">See the maths move</h1>
        <p className="mt-1 text-navy/70">
          Type an equation to plot a line, a curve, a circle, or a trigonometric graph. Zoom, pan, and trace it.
        </p>
      </div>
      <GraphStudio />
    </div>
  );
}
