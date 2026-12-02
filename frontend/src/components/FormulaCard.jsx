export function FormulaCard({ formulas }) {
  return (
    <aside className="card h-fit p-4">
      <p className="text-xs font-semibold uppercase tracking-wide text-clay">Formula card</p>
      <div className="mt-3 space-y-3">
        {(formulas || []).map((formula) => (
          <div key={formula.name} className="border-t border-line pt-3 first:border-t-0 first:pt-0">
            <p className="text-xs text-navy/70">{formula.name}</p>
            <p className="font-serif text-lg leading-snug">{formula.expr}</p>
          </div>
        ))}
      </div>
    </aside>
  );
}
