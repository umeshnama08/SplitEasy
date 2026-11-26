import { useState } from 'react'
import { Link } from 'react-router-dom'
import { parseApiError } from '../api/errors'
import FormField from '../components/FormField'
import { useAuth } from '../context/useAuth'

export default function Login() {
  const { login } = useAuth()
  const [form, setForm] = useState({ email: '', password: '' })
  const [error, setError] = useState(null)
  const [submitting, setSubmitting] = useState(false)

  function handleChange(event) {
    // Copy the old values and replace only the field that changed.
    setForm({ ...form, [event.target.name]: event.target.value })
  }

  async function handleSubmit(event) {
    event.preventDefault() // stop the browser's own page reload
    setError(null)
    setSubmitting(true)
    try {
      await login(form.email, form.password) // GuestRoute then redirects to /groups
    } catch (err) {
      setError(parseApiError(err))
      setSubmitting(false)
    }
  }

  return (
    <main className="card">
      <h1>Log in to SplitEasy</h1>

      {error && (
        <p className="alert" role="alert">
          {error.message}
        </p>
      )}

      {/* noValidate turns off browser checks, so the API's error messages are shown. */}
      <form onSubmit={handleSubmit} noValidate>
        <FormField
          label="Email"
          name="email"
          type="email"
          autoComplete="email"
          value={form.email}
          onChange={handleChange}
          error={error?.fields.email}
        />
        <FormField
          label="Password"
          name="password"
          type="password"
          autoComplete="current-password"
          value={form.password}
          onChange={handleChange}
          error={error?.fields.password}
        />
        <button type="submit" disabled={submitting}>
          {submitting ? 'Logging in…' : 'Log in'}
        </button>
      </form>

      <p className="switch">
        New here? <Link to="/register">Create an account</Link>
      </p>
    </main>
  )
}
