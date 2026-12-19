/** Compact status/severity label. Pass Tailwind classes via `className` to choose the semantic tone. */
export default function Badge({ children, className = '' }) {
  return (
    <span
      className={`inline-flex items-center whitespace-nowrap rounded border px-2 py-0.5 text-xs font-medium ${
        className || 'border-slate-200 bg-slate-100 text-slate-700'
      }`}
    >
      {children}
    </span>
  )
}
