import { apiRequest } from './client'

/** Auth endpoints (Module 1). */
export const authApi = {
  register: ({ fullName, email, password }) =>
    apiRequest('/auth/register', {
      method: 'POST',
      body: { full_name: fullName, email, password },
    }),

  login: (email, password) =>
    apiRequest('/auth/login', {
      method: 'POST',
      body: { email, password },
    }),

  logout: (token) => apiRequest('/auth/logout', { method: 'POST', token }),

  me: (token, signal) => apiRequest('/auth/me', { token, signal }),
}
