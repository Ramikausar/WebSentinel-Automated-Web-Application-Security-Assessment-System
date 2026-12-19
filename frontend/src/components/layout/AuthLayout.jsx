import Logo from '../ui/Logo'

/** Shared layout for the login and registration pages. */
export default function AuthLayout({ title, subtitle, children, footer }) {
  return (
    <div className="flex min-h-screen flex-col bg-canvas">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex h-14 w-full max-w-6xl items-center justify-between px-4 sm:px-6">
          <Logo />
          <span className="hidden text-xs font-medium uppercase tracking-wider text-slate-500 sm:block">
            Authorized security testing only
          </span>
        </div>
      </header>

      <main className="flex flex-1 items-start justify-center px-4 py-10 sm:py-14">
        <div className="w-full max-w-md">
          <div className="rounded-md border border-slate-200 bg-white">
            <div className="border-b border-slate-200 px-6 py-5">
              <h1 className="text-lg font-semibold tracking-tight text-slate-900">{title}</h1>
              <p className="mt-1 text-sm text-slate-500">{subtitle}</p>
            </div>
            <div className="px-6 py-5">{children}</div>
          </div>

          {footer && <p className="mt-4 text-center text-sm text-slate-600">{footer}</p>}

          <p className="mt-6 text-center text-xs leading-relaxed text-slate-500">
            WebSentinel performs security checks only on websites you own or have explicit
            permission to test.
          </p>
        </div>
      </main>
    </div>
  )
}
