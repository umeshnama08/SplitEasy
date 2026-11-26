// Turns an axios error from FastAPI into { message, fields } for a form.
export function parseApiError(error) {
  if (!error.response) {
    return { message: 'Cannot reach the server. Please try again.', fields: {} }
  }

  const { detail } = error.response.data ?? {}

  // HTTPException sends a string: { detail: "Email already registered" }
  if (typeof detail === 'string') {
    return { message: detail, fields: {} }
  }

  // Validation errors (422) send a list: { detail: [{ loc: ["body", "email"], msg }] }
  if (Array.isArray(detail)) {
    const fields = {}
    for (const item of detail) {
      fields[item.loc.at(-1)] = item.msg.replace(/^Value error, /, '')
    }
    return { message: 'Please fix the errors below.', fields }
  }

  return { message: 'Something went wrong. Please try again.', fields: {} }
}
