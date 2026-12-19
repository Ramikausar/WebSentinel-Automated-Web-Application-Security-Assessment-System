import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { ApiError } from '../api/client'
import AuthLayout from '../components/layout/AuthLayout'
import Alert from '../components/ui/Alert'
import Button from '../components/ui/Button'
import Input from '../components/ui/Input'
import PasswordInput from '../components/ui/PasswordInput'
import { useAuth } from '../context/AuthContext'
import { PASSWORD_MAX_LENGTH, PASSWORD_MIN_LENGTH, validateRegisterForm } from '../utils/validation'

const FIELD_ORDER = ['fullName', 'email', 'password', 'confirmPassword']

// Backend validation errors use snake_case field names.
const SERVER_FIELD_MAP = { full_name: 'fullName', email: 'email', password: 'password' }

export default function RegisterPage() {
  const { register } = useAuth()
  const navigate = useNavigate()

  const [values, setValues] = useState({
    fullName: '',
    email: '',
    password: '',
    confirmPassword: '',
  })
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleChange = (field) => (event) => {
    const { value } = event.target
    setValues((previous) => ({ ...previous, [field]: value }))
    setErrors((previous) => (previous[field] ? { ...previous, [field]: undefined } : previous))
    setFormError('')
  }

  const focusFirstInvalid = (fieldErrors) => {
    const firstField = FIELD_ORDER.find((field) => fieldErrors[field])
    if (firstField) document.getElementById(firstField)?.focus()
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (submitting) return

    const validationErrors = validateRegisterForm(values)
    if (Object.keys(validationErrors).length > 0) {
      setErrors(validationErrors)
      setFormError('')
      focusFirstInvalid(validationErrors)
      return
    }

    setSubmitting(true)
    setErrors({})
    setFormError('')

    try {
      await register({
        fullName: values.fullName.trim().replace(/\s+/g, ' '),
        email: values.email.trim(),
        password: values.password,
      })
      navigate('/', { replace: true })
    } catch (error) {
      if (error instanceof ApiError) {
        if (error.fieldErrors) {
          const mapped = {}
          for (const [serverField, message] of Object.entries(error.fieldErrors)) {
            mapped[SERVER_FIELD_MAP[serverField] || serverField] = message
          }
          setErrors(mapped)
          focusFirstInvalid(mapped)
        } else if (error.code === 'EMAIL_TAKEN') {
          setErrors({ email: 'An account with this email already exists.' })
          document.getElementById('email')?.focus()
        } else {
          setFormError(error.message)
        }
      } else {
        setFormError('Unable to create the account. Please try again.')
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AuthLayout
      title="Create your WebSentinel account"
      subtitle="Registration takes less than a minute."
      footer={
        <>
          Already have an account?{' '}
          <Link
            to="/login"
            className="font-medium text-blue-700 hover:text-blue-800 hover:underline"
          >
            Sign in
          </Link>
        </>
      }
    >
      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {formError && <Alert variant="error">{formError}</Alert>}

        <Input
          label="Full name"
          id="fullName"
          name="fullName"
          type="text"
          autoComplete="name"
          placeholder="e.g. Kausar Rami"
          value={values.fullName}
          onChange={handleChange('fullName')}
          error={errors.fullName}
          disabled={submitting}
        />

        <Input
          label="Email address"
          id="email"
          name="email"
          type="email"
          autoComplete="email"
          placeholder="you@example.com"
          value={values.email}
          onChange={handleChange('email')}
          error={errors.email}
          disabled={submitting}
        />

        <PasswordInput
          label="Password"
          id="password"
          name="password"
          autoComplete="new-password"
          value={values.password}
          onChange={handleChange('password')}
          error={errors.password}
          hint={`Use ${PASSWORD_MIN_LENGTH}–${PASSWORD_MAX_LENGTH} characters. Avoid passwords you use on other sites.`}
          disabled={submitting}
        />

        <PasswordInput
          label="Confirm password"
          id="confirmPassword"
          name="confirmPassword"
          autoComplete="new-password"
          value={values.confirmPassword}
          onChange={handleChange('confirmPassword')}
          error={errors.confirmPassword}
          disabled={submitting}
        />

        <Button type="submit" fullWidth loading={submitting} loadingText="Creating account...">
          Create account
        </Button>
      </form>
    </AuthLayout>
  )
}
