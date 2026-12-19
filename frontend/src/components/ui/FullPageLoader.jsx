import Spinner from './Spinner'

export default function FullPageLoader({ label = 'Loading...' }) {
  return (
    <div className="flex min-h-screen items-center justify-center bg-canvas">
      <div className="flex items-center gap-2.5 text-sm text-slate-600">
        <Spinner className="h-5 w-5 text-blue-700" />
        <span>{label}</span>
      </div>
    </div>
  )
}
