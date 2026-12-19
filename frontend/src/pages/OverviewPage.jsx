import { CircleDashed, KeyRound, ShieldCheck, UserRound } from 'lucide-react'

import Card from '../components/ui/Card'
import { useAuth } from '../context/AuthContext'

function formatDateTime(value) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '—'
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(date)
}

const DETAIL_ROW = 'flex items-start justify-between gap-6 py-2.5 text-sm first:pt-0 last:pb-0'

/**
 * Landing page shown after sign-in. It displays only real account data from the
 * backend; dashboard statistics are added in the Phase 1 dashboard-foundation step.
 */
export default function OverviewPage() {
  const { user } = useAuth()
  const firstName = user.full_name.split(/\s+/)[0]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold tracking-tight text-slate-900">Overview</h1>
        <p className="mt-1 text-sm text-slate-600">
          Welcome back, {firstName}. This is your WebSentinel assessment workspace.
        </p>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card
          title="Account"
          description="Details for the signed-in WebSentinel user."
          bodyClassName="py-3"
        >
          <dl className="divide-y divide-slate-100">
            <div className={DETAIL_ROW}>
              <dt className="flex items-center gap-2 text-slate-500">
                <UserRound className="h-4 w-4 shrink-0" aria-hidden="true" />
                Full name
              </dt>
              <dd className="text-right font-medium text-slate-900">{user.full_name}</dd>
            </div>
            <div className={DETAIL_ROW}>
              <dt className="text-slate-500">Email address</dt>
              <dd className="break-all text-right font-medium text-slate-900">{user.email}</dd>
            </div>
            <div className={DETAIL_ROW}>
              <dt className="text-slate-500">Member since</dt>
              <dd className="text-right font-medium text-slate-900">
                {formatDateTime(user.created_at)}
              </dd>
            </div>
          </dl>
        </Card>

        <Card
          title="Session security"
          description="How your WebSentinel account is protected."
          bodyClassName="py-3"
        >
          <dl className="divide-y divide-slate-100">
            <div className={DETAIL_ROW}>
              <dt className="flex items-center gap-2 text-slate-500">
                <KeyRound className="h-4 w-4 shrink-0" aria-hidden="true" />
                Password storage
              </dt>
              <dd className="text-right font-medium text-slate-900">Argon2id hash</dd>
            </div>
            <div className={DETAIL_ROW}>
              <dt className="text-slate-500">Session</dt>
              <dd className="text-right font-medium text-slate-900">
                JWT access token in this browser
              </dd>
            </div>
            <div className={DETAIL_ROW}>
              <dt className="flex items-center gap-2 text-slate-500">
                <ShieldCheck className="h-4 w-4 shrink-0" aria-hidden="true" />
                Route protection
              </dt>
              <dd className="text-right font-medium text-slate-900">Signed-in users only</dd>
            </div>
          </dl>
        </Card>
      </div>

      <Card
        title="Assessment workspace"
        description="Scanning and reporting capabilities will appear here as they are implemented."
      >
        <div className="flex flex-col items-center justify-center px-4 py-8 text-center">
          <span className="flex h-10 w-10 items-center justify-center rounded-full bg-slate-100 text-slate-500">
            <CircleDashed className="h-5 w-5" aria-hidden="true" />
          </span>
          <h2 className="mt-3 text-sm font-semibold text-slate-900">
            No assessment modules available yet
          </h2>
          <p className="mt-1 max-w-lg text-sm leading-relaxed text-slate-500">
            Account authentication is in place. The website crawler, login page discovery, security
            analyzers, vulnerability checks, dashboard statistics, and reports will be added in the
            upcoming phases.
          </p>
        </div>
      </Card>
    </div>
  )
}
