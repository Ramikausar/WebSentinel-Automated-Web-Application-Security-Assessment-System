import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'

import { ApiError } from '../api/client'
import AuthLayout from '../components/layout/AuthLayout'
import Alert from '../components/ui/Alert'
import Button from '../components/ui/Button'
import Input from '../components/ui/Input'
import PasswordInput from '../components/ui/PasswordInput'
import { useAuth } from '../context/AuthContext'
import { validateLoginForm } from '../utils/validation'

export default function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()

  const [values, setValues] = useState({ email: '', password: '' })
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const redirectTo = location.state?.from
    ? `${location.state.from.pathname}${location.state.from.search || ''}`
    : '/'

  const handleChange = (field) => (event) => {
    const { value } = event.target
    setValues((previous) => ({ ...previous, [field]: value }))
    setErrors((previous) => (previous[field] ? { ...previous, [field]: undefined } : previous))
    setFormError('')
  }

  const focusFirstInvalid = (validationErrors) => {
    const firstField = ['email', 'password'].find((field) => validationErrors[field])
    if (firstField) document.getElementById(firstField)?.focus()
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (submitting) return

    const validationErrors = validateLoginForm(values)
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
      await login(values.email.trim(), values.password)
      navigate(redirectTo, { replace: true })
    } catch (error) {
      if (error instanceof ApiError) {
        if (error.fieldErrors) {
          setErrors(error.fieldErrors)
          focusFirstInvalid(error.fieldErrors)
        } else {
          setFormError(error.message)
        }
      } else {
        setFormError('Unable to sign in. Please try again.')
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AuthLayout
      title="Sign in to WebSentinel"
      subtitle="Access the assessment workspace with your account."
      footer={
        <>
          Don&apos;t have an account?{' '}
          <Link
            to="/register"
            className="font-medium text-blue-700 hover:text-blue-800 hover:underline"
          >
            Create an account
          </Link>
        </>
      }
    >
      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {formError && <Alert variant="error">{formError}</Alert>}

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
          autoComplete="current-password"
          value={values.password}
          onChange={handleChange('password')}
          error={errors.password}
          disabled={submitting}
        />

        <Button type="submit" fullWidth loading={submitting} loadingText="Signing in...">
          Sign in
        </Button>
      </form>
    </AuthLayout>
  )
}
