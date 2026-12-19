import { AlertCircle, CheckCircle2, Info, TriangleAlert } from 'lucide-react'

const STYLES = {
  error: { wrapper: 'border-red-200 bg-red-50 text-red-800', Icon: AlertCircle },
  success: { wrapper: 'border-emerald-200 bg-emerald-50 text-emerald-800', Icon: CheckCircle2 },
  warning: { wrapper: 'border-amber-200 bg-amber-50 text-amber-900', Icon: TriangleAlert },
  info: { wrapper: 'border-blue-200 bg-blue-50 text-blue-900', Icon: Info },
}

export default function Alert({ variant = 'info', title, children, className = '' }) {
  const { wrapper, Icon } = STYLES[variant] || STYLES.info

  return (
    <div
      role={variant === 'error' ? 'alert' : 'status'}
      className={`flex gap-2.5 rounded-md border px-3.5 py-3 text-sm ${wrapper} ${className}`}
    >
      <Icon className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
      <div className="min-w-0">
        {title && <p className="font-semibold">{title}</p>}
        {children && <div className={title ? 'mt-0.5' : ''}>{children}</div>}
      </div>
    </div>
  )
}
