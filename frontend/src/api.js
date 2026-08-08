const API_URL = import.meta.env.VITE_API_URL || ''

export async function analyzeDomain(domain) {
  const res = await fetch(`${API_URL}/api/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ domain }),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || `Analysis request failed with status ${res.status}`)
  }
  return res.json()
}

export function getExportUrl(type, domain) {
  return `${API_URL}/api/export/${type}/${encodeURIComponent(domain)}`
}

export const API_BASE = API_URL
