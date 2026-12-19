export const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
export const FULL_NAME_MIN_LENGTH = 2
export const FULL_NAME_MAX_LENGTH = 120
export const PASSWORD_MIN_LENGTH = 8
export const PASSWORD_MAX_LENGTH = 128

/** Client-side mirror of the backend login rules. Returns a { field: message } map. */
export function validateLoginForm({ email, password }) {
  const errors = {}
  const trimmedEmail = (email || '').trim()

  if (!trimmedEmail) {
    errors.email = 'Email address is required.'
  } else if (!EMAIL_PATTERN.test(trimmedEmail)) {
    errors.email = 'Enter a valid email address.'
  }

  if (!password) {
    errors.password = 'Password is required.'
  } else if (password.length > PASSWORD_MAX_LENGTH) {
    errors.password = `Password must be at most ${PASSWORD_MAX_LENGTH} characters.`
  }

  return errors
}

/** Client-side mirror of the backend registration rules. Returns a { field: message } map. */
export function validateRegisterForm({ fullName, email, password, confirmPassword }) {
  const errors = {}
  const cleanName = (fullName || '').trim().replace(/\s+/g, ' ')
  const trimmedEmail = (email || '').trim()

  if (!cleanName) {
    errors.fullName = 'Full name is required.'
  } else if (cleanName.length < FULL_NAME_MIN_LENGTH) {
    errors.fullName = `Full name must be at least ${FULL_NAME_MIN_LENGTH} characters.`
  } else if (cleanName.length > FULL_NAME_MAX_LENGTH) {
    errors.fullName = `Full name must be at most ${FULL_NAME_MAX_LENGTH} characters.`
  }

  if (!trimmedEmail) {
    errors.email = 'Email address is required.'
  } else if (!EMAIL_PATTERN.test(trimmedEmail)) {
    errors.email = 'Enter a valid email address.'
  }

  if (!password) {
    errors.password = 'Password is required.'
  } else if (!password.trim()) {
    errors.password = 'Password cannot be blank or only whitespace.'
  } else if (password.length < PASSWORD_MIN_LENGTH) {
    errors.password = `Password must be at least ${PASSWORD_MIN_LENGTH} characters.`
  } else if (password.length > PASSWORD_MAX_LENGTH) {
    errors.password = `Password must be at most ${PASSWORD_MAX_LENGTH} characters.`
  }

  if (!confirmPassword) {
    errors.confirmPassword = 'Confirm your password.'
  } else if (confirmPassword !== password) {
    errors.confirmPassword = 'Passwords do not match.'
  }

  return errors
}
