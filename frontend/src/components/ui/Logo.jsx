/** WebSentinel brand lockup (shield mark + wordmark). */
export default function Logo({ compact = false }) {
  return (
    <div className="flex items-center gap-2.5">
      <svg viewBox="0 0 32 32" className="h-8 w-8 shrink-0" aria-hidden="true">
        <path d="M16 2 4 6.5v8.2c0 7.3 5 12.7 12 15.3 7-2.6 12-8 12-15.3V6.5L16 2Z" fill="#1d4ed8" />
        <path
          d="m10.5 15.8 3.8 3.8 7.2-7.4"
          fill="none"
          stroke="#ffffff"
          strokeWidth="2.6"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
      {!compact && (
        <span className="leading-tight">
          <span className="block text-base font-semibold tracking-tight text-slate-900">
            WebSentinel
          </span>
          <span className="block text-[11px] font-medium uppercase tracking-wider text-slate-500">
            Security Assessment
          </span>
        </span>
      )}
    </div>
  )
}
