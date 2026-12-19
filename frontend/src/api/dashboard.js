import { apiRequest } from './client'

/** Dashboard endpoints (Module 11 foundation). */
export const dashboardApi = {
  summary: (token, signal) => apiRequest('/dashboard/summary', { token, signal }),
}
