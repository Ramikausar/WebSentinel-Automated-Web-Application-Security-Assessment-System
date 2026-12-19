/**
 * Thin fetch wrapper around the WebSentinel REST API.
 *
 * - Adds the JSON content type and Bearer token when required.
 * - Normalizes backend error shapes into a single ApiError class with
 *   status, domain code, and optional field-level validation errors.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1'

export class ApiError extends Error {
  constructor(message, { status = 0, code = null, fieldErrors = null } = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.fieldErrors = fieldErrors
  }
}

function parseErrorPayload(status, payload) {
  const detail = payload && typeof payload === 'object' ? payload.detail : undefined

  if (typeof detail === 'string') {
    return new ApiError(detail, { status })
  }

  if (Array.isArray(detail)) {
    // FastAPI / Pydantic validation errors: [{ loc: ['body', 'email'], msg: '...', type: '...' }]
    const fieldErrors = {}
    for (const item of detail) {
      const location = Array.isArray(item?.loc) ? item.loc : []
      const field = location[location.length - 1]
      if (typeof field === 'string' && field !== 'body' && !(field in fieldErrors)) {
        fieldErrors[field] = item.msg || 'Invalid value.'
      }
    }
    return new ApiError('Please correct the highlighted fields.', {
      status,
      code: 'VALIDATION_ERROR',
      fieldErrors,
    })
  }

  if (detail && typeof detail === 'object') {
    return new ApiError(detail.message || 'Request failed.', {
      status,
      code: detail.code || null,
    })
  }

  return new ApiError(
    status >= 500
      ? 'The server encountered an error. Please try again.'
      : 'Request failed. Please try again.',
    { status },
  )
}

export async function apiRequest(path, { method = 'GET', body, token, signal } = {}) {
  const headers = { Accept: 'application/json' }
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`

  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
      signal,
    })
  } catch (error) {
    if (error?.name === 'AbortError') throw error
    throw new ApiError(
      'Unable to reach the WebSentinel server. Check that the backend is running and try again.',
      { status: 0, code: 'NETWORK_ERROR' },
    )
  }

  let payload = null
  if (response.status !== 204) {
    const text = await response.text()
    if (text) {
      try {
        payload = JSON.parse(text)
      } catch {
        payload = null
      }
    }
  }

  if (!response.ok) {
    throw parseErrorPayload(response.status, payload)
  }

  return payload
}
