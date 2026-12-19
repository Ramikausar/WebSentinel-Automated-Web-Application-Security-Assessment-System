import {
  CheckCircle2,
  CircleDashed,
  Link2,
  RefreshCw,
  Search,
  ShieldAlert,
  ShieldCheck,
  XCircle,
} from 'lucide-react'
import { useCallback, useEffect, useState } from 'react'

import { ApiError } from '../api/client'
import { dashboardApi } from '../api/dashboard'
import Alert from '../components/ui/Alert'
import Badge from '../components/ui/Badge'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import Spinner from '../components/ui/Spinner'
import { useAuth } from '../context/AuthContext'

const SEVERITY_ROWS = [
  { key: 'critical', label: 'Critical', bar: 'bg-red-700', text: 'text-red-700' },
  { key: 'high', label: 'High', bar: 'bg-orange-600', text: 'text-orange-700' },
  { key: 'medium', label: 'Medium', bar: 'bg-amber-500', text: 'text-amber-700' },
  { key: 'low', label: 'Low', bar: 'bg-blue-600', text: 'text-blue-700' },
  { key: 'informational', label: 'Informational', bar: 'bg-slate-400', text: 'text-slate-600' },
]

const SEVERITY_LABELS = {
  critical: 'Critical',
  high: 'High',
  medium: 'Medium',
  low: 'Low',
  informational: 'Informational',
}

const SEVERITY_BADGES = {
  critical: 'border-red-200 bg-red-50 text-red-800',
  high: 'border-orange-200 bg-orange-50 text-orange-800',
  medium: 'border-amber-200 bg-amber-50 text-amber-900',
  low: 'border-blue-200 bg-blue-50 text-blue-800',
  informational: 'border-slate-200 bg-slate-100 text-slate-700',
}

const STATUS_BADGES = {
  queued: { label: 'Queued', className: 'border-slate-300 bg-slate-100 text-slate-700' },
  running: { label: 'Running', className: 'border-blue-200 bg-blue-50 text-blue-800' },
  completed: { label: 'Completed', className: 'border-emerald-200 bg-emerald-50 text-emerald-800' },
  failed: { label: 'Failed', className: 'border-red-200 bg-red-50 text-red-800' },
  cancelled: { label: 'Cancelled', className: 'border-slate-300 bg-slate-100 text-slate-600' },
}

const MODE_LABELS = { passive: 'Passive', active: 'Active' }
const SOURCE_LABELS = { native: 'Native', zap: 'ZAP', combined: 'Combined' }
const CONFIDENCE_LABELS = {
  confirmed: 'Confirmed',
  suspected: 'Suspected',
  informational: 'Informational',
  false_positive: 'False positive',
}

function labelFor(labels, value) {
  return labels[value] || value || '—'
}

function formatDateTime(value) {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '—'
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(date)
}

function EmptyState({ icon: Icon, title, children }) {
  return (
    <div className="flex flex-col items-center justify-center px-5 py-10 text-center">
      <span className="flex h-10 w-10 items-center justify-center rounded-full bg-slate-100 text-slate-500">
        <Icon className="h-5 w-5" aria-hidden="true" />
      </span>
      <h3 className="mt-3 text-sm font-semibold text-slate-900">{title}</h3>
      <p className="mt-1 max-w-lg text-sm leading-relaxed text-slate-500">{children}</p>
    </div>
  )
}

function StatCard({ label, value, hint, icon: Icon }) {
  return (
    <div className="rounded-md border border-slate-200 bg-white px-5 py-4">
      <div className="flex items-center justify-between gap-3">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
        <Icon className="h-4 w-4 shrink-0 text-slate-400" aria-hidden="true" />
      </div>
      <p className="mt-2 text-2xl font-semibold tabular-nums tracking-tight text-slate-900">
        {value.toLocaleString()}
      </p>
      <p className="mt-1 text-xs text-slate-500">{hint}</p>
    </div>
  )
}

function SeverityDistribution({ distribution, totalFindings }) {
  return (
    <Card
      title="Severity distribution"
      description="Active findings by severity across your scans. False positives are excluded."
    >
      {totalFindings === 0 ? (
        <p className="mb-4 rounded-md border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm text-slate-600">
          No active findings recorded yet. Counts will appear here once scanning and analysis
          modules produce findings.
        </p>
      ) : null}

      <ul className="space-y-3.5">
        {SEVERITY_ROWS.map(({ key, label, bar, text }) => {
          const count = distribution[key] ?? 0
          const percent = totalFindings > 0 ? Math.round((count / totalFindings) * 100) : 0
          return (
            <li key={key}>
              <div className="flex items-center justify-between gap-3 text-sm">
                <span className="font-medium text-slate-700">{label}</span>
                <span className="tabular-nums">
                  <span className={`font-semibold ${count > 0 ? text : 'text-slate-400'}`}>
                    {count}
                  </span>
                  <span className="ml-2 text-xs text-slate-500">{percent}%</span>
                </span>
              </div>
              <div
                className="mt-1.5 h-2 w-full overflow-hidden rounded-full bg-slate-100"
                role="img"
                aria-label={`${label}: ${count} of ${totalFindings} active findings (${percent}%)`}
              >
                <div className={`h-full rounded-full ${bar}`} style={{ width: `${percent}%` }} />
              </div>
            </li>
          )
        })}
      </ul>
    </Card>
  )
}

function RecentScans({ scans }) {
  return (
    <Card
      title="Recent scans"
      description="The five latest scans on your account, with live counts from the database."
      bodyClassName="p-0"
    >
      {scans.length === 0 ? (
        <EmptyState icon={Search} title="No scans yet">
          Scan creation becomes available with the Website Crawler module (Phase 2). Once scans
          run, their status, URL counts, and findings appear here from real database records.
        </EmptyState>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <caption className="sr-only">Most recent scans for your account</caption>
            <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th scope="col" className="px-5 py-2.5 font-medium">
                  Target
                </th>
                <th scope="col" className="px-4 py-2.5 font-medium">
                  Mode
                </th>
                <th scope="col" className="px-4 py-2.5 font-medium">
                  Status
                </th>
                <th scope="col" className="px-4 py-2.5 text-right font-medium">
                  URLs
                </th>
                <th scope="col" className="px-4 py-2.5 text-right font-medium">
                  Findings
                </th>
                <th scope="col" className="px-5 py-2.5 font-medium">
                  Created
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {scans.map((scan) => {
                const status = STATUS_BADGES[scan.status] || {
                  label: scan.status,
                  className: 'border-slate-200 bg-slate-100 text-slate-700',
                }
                return (
                  <tr key={scan.id} className="align-top hover:bg-slate-50">
                    <td className="max-w-[320px] px-5 py-3">
                      <p className="truncate font-medium text-slate-900" title={scan.target_url}>
                        {scan.hostname}
                      </p>
                      <p className="truncate text-xs text-slate-500" title={scan.target_url}>
                        {scan.target_url}
                      </p>
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 text-slate-600">
                      {labelFor(MODE_LABELS, scan.scan_mode)}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3">
                      <Badge className={status.className}>{status.label}</Badge>
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 text-right tabular-nums text-slate-700">
                      {scan.urls_discovered}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 text-right tabular-nums text-slate-700">
                      {scan.findings_count}
                    </td>
                    <td className="whitespace-nowrap px-5 py-3 text-slate-600">
                      {formatDateTime(scan.created_at)}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </Card>
  )
}

function RecentFindings({ findings }) {
  return (
    <Card
      title="Recent findings"
      description="The five latest active findings across your scans."
      bodyClassName="p-0"
    >
      {findings.length === 0 ? (
        <EmptyState icon={ShieldCheck} title="No findings recorded yet">
          Findings will appear here after the security header, SSL/TLS, cookie, sensitive file,
          vulnerability, and optional ZAP checks are implemented in later phases.
        </EmptyState>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <caption className="sr-only">Most recent active findings across your scans</caption>
            <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th scope="col" className="px-5 py-2.5 font-medium">
                  Finding
                </th>
                <th scope="col" className="px-4 py-2.5 font-medium">
                  Severity
                </th>
                <th scope="col" className="px-4 py-2.5 font-medium">
                  Confidence
                </th>
                <th scope="col" className="px-4 py-2.5 font-medium">
                  Source
                </th>
                <th scope="col" className="px-4 py-2.5 font-medium">
                  Affected URL
                </th>
                <th scope="col" className="px-5 py-2.5 font-medium">
                  Detected
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {findings.map((finding) => (
                <tr key={finding.id} className="align-top hover:bg-slate-50">
                  <td className="max-w-[300px] px-5 py-3">
                    <p className="font-medium text-slate-900">{finding.title}</p>
                    <p className="mt-0.5 truncate text-xs text-slate-500">
                      <span className="font-mono">{finding.rule_id}</span> · {finding.category}
                    </p>
                  </td>
                  <td className="whitespace-nowrap px-4 py-3">
                    <Badge
                      className={
                        SEVERITY_BADGES[finding.severity] ||
                        'border-slate-200 bg-slate-100 text-slate-700'
                      }
                    >
                      {labelFor(SEVERITY_LABELS, finding.severity)}
                    </Badge>
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 text-slate-600">
                    {labelFor(CONFIDENCE_LABELS, finding.confidence)}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 text-slate-600">
                    {labelFor(SOURCE_LABELS, finding.detection_source)}
                  </td>
                  <td
                    className="max-w-[260px] truncate px-4 py-3 text-slate-600"
                    title={finding.affected_url}
                  >
                    {finding.affected_url}
                  </td>
                  <td className="whitespace-nowrap px-5 py-3 text-slate-600">
                    {formatDateTime(finding.created_at)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </Card>
  )
}

function DashboardContent({ summary }) {
  const { totals, severity_distribution: distribution, recent_scans: scans, recent_findings: findings } = summary
  const inProgress = totals.scans_queued + totals.scans_running

  return (
    <>
      <section
        aria-label="Summary statistics"
        className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3"
      >
        <StatCard
          label="Total scans"
          value={totals.scans_total}
          hint={`${totals.scans_cancelled} cancelled`}
          icon={Search}
        />
        <StatCard
          label="In progress"
          value={inProgress}
          hint={`${totals.scans_queued} queued · ${totals.scans_running} running`}
          icon={CircleDashed}
        />
        <StatCard
          label="Completed"
          value={totals.scans_completed}
          hint="Finished successfully"
          icon={CheckCircle2}
        />
        <StatCard
          label="Failed"
          value={totals.scans_failed}
          hint="Ended with an error"
          icon={XCircle}
        />
        <StatCard
          label="URLs discovered"
          value={totals.urls_discovered}
          hint="Recorded across all scans"
          icon={Link2}
        />
        <StatCard
          label="Active findings"
          value={totals.findings_total}
          hint="False positives excluded"
          icon={ShieldAlert}
        />
      </section>

      <SeverityDistribution distribution={distribution} totalFindings={totals.findings_total} />
      <RecentScans scans={scans} />
      <RecentFindings findings={findings} />
    </>
  )
}

/**
 * Dashboard (Module 11 foundation). Every number and row comes from
 * GET /api/v1/dashboard/summary, which aggregates the authenticated user's
 * real database rows. No placeholder statistics are shown.
 */
export default function DashboardPage() {
  const { user, token } = useAuth()
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState('')

  const fetchSummary = useCallback(
    async ({ signal, refresh = false } = {}) => {
      if (refresh) setRefreshing(true)
      else setLoading(true)
      setError('')

      try {
        const data = await dashboardApi.summary(token, signal)
        setSummary(data)
      } catch (caught) {
        if (caught?.name === 'AbortError') return
        setError(
          caught instanceof ApiError
            ? caught.message
            : 'Unable to load the dashboard. Please try again.',
        )
      } finally {
        if (!signal?.aborted) {
          setLoading(false)
          setRefreshing(false)
        }
      }
    },
    [token],
  )

  useEffect(() => {
    const controller = new AbortController()
    fetchSummary({ signal: controller.signal })
    return () => controller.abort()
  }, [fetchSummary])

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-900">Dashboard</h1>
          <p className="mt-1 text-sm text-slate-600">
            Security assessment overview for {user.full_name}.
          </p>
        </div>
        <Button
          variant="secondary"
          size="sm"
          onClick={() => fetchSummary({ refresh: true })}
          loading={refreshing}
          disabled={loading || !summary}
          loadingText="Refreshing..."
        >
          <RefreshCw className="h-4 w-4" aria-hidden="true" />
          Refresh
        </Button>
      </div>

      {loading && !summary ? (
        <div
          role="status"
          aria-live="polite"
          className="flex items-center justify-center gap-2.5 rounded-md border border-slate-200 bg-white px-5 py-12 text-sm text-slate-600"
        >
          <Spinner className="h-5 w-5 text-blue-700" />
          Loading dashboard...
        </div>
      ) : null}

      {error ? (
        <Alert variant="error" title="Could not load the dashboard">
          <p>{error}</p>
          <div className="mt-2.5">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => fetchSummary({ refresh: Boolean(summary) })}
              loading={loading || refreshing}
              loadingText="Retrying..."
            >
              Retry
            </Button>
          </div>
        </Alert>
      ) : null}

      {summary ? <DashboardContent summary={summary} /> : null}
    </div>
  )
}
