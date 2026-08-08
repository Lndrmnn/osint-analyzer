import React, { useState } from 'react'
import { analyzeDomain } from './api'
import { Search, ShieldAlert, Globe, Server, Cpu, FileText } from 'lucide-react'

export default function App() {
  const [domain, setDomain] = useState('')
  const [loading, setLoading] = useState(false)
  const [results, setResults] = useState(null)
  const [error, setError] = useState('')

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!domain.trim()) return

    setLoading(true)
    setError('')
    setResults(null)

    try {
      const data = await analyzeDomain(domain.trim())
      setResults(data)
    } catch (err) {
      setError(err.message || 'An error occurred during analysis')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      {/* Header */}
      <header className="text-center mb-10">
        <h1 className="text-4xl font-extrabold text-blue-400 mb-2 flex items-center justify-center gap-3">
          <ShieldAlert className="w-10 h-10 text-blue-500" />
          OSINT Domain Analyzer v2
        </h1>
        <p className="text-slate-400">Public Domain Security Reconnaissance & Risk Scoring Tool</p>
      </header>

      {/* Search Input */}
      <form onSubmit={handleSearch} className="max-w-2xl mx-auto mb-10 flex gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-4 top-3.5 text-slate-400 w-5 h-5" />
          <input
            type="text"
            value={domain}
            onChange={(e) => setDomain(e.target.value)}
            placeholder="Enter target domain (e.g. domain-example.com)..."
            className="w-full pl-12 pr-4 py-3 bg-slate-800 border border-slate-700 rounded-lg focus:outline-none focus:border-blue-500 text-white placeholder-slate-500"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="px-6 py-3 bg-blue-600 hover:bg-blue-500 text-white font-semibold rounded-lg transition-colors disabled:opacity-50"
        >
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>
      </form>

      {/* Error Message */}
      {error && (
        <div className="max-w-2xl mx-auto mb-8 p-4 bg-red-900/50 border border-red-700 text-red-200 rounded-lg">
          {error}
        </div>
      )}

      {/* Results Dashboard */}
      {results && (
        <div className="space-y-6">
          {/* Overview Banner */}
          <div className="p-6 bg-slate-800 border border-slate-700 rounded-xl flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                <Globe className="text-blue-400" />
                {results.domain}
              </h2>
              <p className="text-sm text-slate-400 mt-1">
                Risk Score Evaluation
              </p>
            </div>
            <div className="text-right">
              <span className="text-3xl font-black text-amber-400">{results.risk_score} / 100</span>
              <p className="text-xs text-slate-400">Risk Score</p>
            </div>
          </div>

          {/* Grid Panels */}
          <div className="grid md:grid-cols-2 gap-6">
            {/* DNS Records */}
            <div className="p-6 bg-slate-800 border border-slate-700 rounded-xl">
              <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                <Server className="text-emerald-400" /> DNS Records
              </h3>
              <pre className="text-xs bg-slate-900 p-4 rounded text-slate-300 overflow-x-auto">
                {JSON.stringify(results.dns, null, 2)}
              </pre>
            </div>

            {/* Subdomains & Open Ports */}
            <div className="p-6 bg-slate-800 border border-slate-700 rounded-xl">
              <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
                <Cpu className="text-purple-400" /> Discovered Subdomains
              </h3>
              <ul className="space-y-1 text-sm text-slate-300 max-h-48 overflow-y-auto">
                {results.subdomains?.map((sub, i) => (
                  <li key={i} className="font-mono bg-slate-900/60 px-3 py-1.5 rounded">{sub}</li>
                )) || <li className="text-slate-500">No subdomains found</li>}
              </ul>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
