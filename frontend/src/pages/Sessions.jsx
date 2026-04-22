import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { eegApi } from '../services/api'
import Layout from '../components/Layout'

const TYPE_LABELS = {
  motor_imagery_left:  'MI — Lewa ręka',
  motor_imagery_right: 'MI — Prawa ręka',
  free: 'Swobodne',
}

const RESULT_COLORS = {
  Left:  'text-blue-400 bg-blue-400/10 border-blue-400/20',
  Right: 'text-green-400 bg-green-400/10 border-green-400/20',
}

export default function Sessions() {
  const [sessions, setSessions] = useState([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({ analysis_type: '', classification_result: '', date_from: '', date_to: '' })

  const fetchSessions = async () => {
    setLoading(true)
    try {
      const params = Object.fromEntries(Object.entries(filters).filter(([, v]) => v))
      const { data } = await eegApi.getSessions(params)
      setSessions(data.sessions)
      setTotal(data.total)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchSessions() }, [])

  const handleDelete = async (id) => {
    if (!confirm('Usunąć sesję?')) return
    await eegApi.deleteSession(id)
    fetchSessions()
  }

  const downloadBlob = (blob, filename) => {
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url; a.download = filename; a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <Layout>
      <div className="p-8">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-2xl font-bold text-white">Sesje EEG</h2>
            <p className="text-gray-400 mt-1">Motor Imagery · {total} wyników</p>
          </div>
          <div className="flex gap-2">
            <button onClick={() => eegApi.exportCsv().then(r => downloadBlob(r.data, 'eeg_sessions.csv'))}
              className="px-3 py-2 bg-gray-800 hover:bg-gray-700 text-gray-300 text-sm rounded-lg border border-gray-700 transition">
              Eksport CSV
            </button>
            <button onClick={() => eegApi.exportJson().then(r => downloadBlob(r.data, 'eeg_sessions.json'))}
              className="px-3 py-2 bg-gray-800 hover:bg-gray-700 text-gray-300 text-sm rounded-lg border border-gray-700 transition">
              Eksport JSON
            </button>
            <Link to="/new-session"
              className="px-4 py-2 bg-violet-600 hover:bg-violet-500 text-white text-sm rounded-lg transition">
              + Nowe badanie
            </Link>
          </div>
        </div>

        {/* Filters */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-4 mb-6 flex flex-wrap gap-3">
          <select
            className="bg-gray-800 border border-gray-700 text-gray-300 text-sm rounded-lg px-3 py-2 focus:outline-none focus:border-violet-500"
            value={filters.analysis_type}
            onChange={e => setFilters({ ...filters, analysis_type: e.target.value })}
          >
            <option value="">Wszystkie typy</option>
            <option value="motor_imagery_left">MI — Lewa ręka</option>
            <option value="motor_imagery_right">MI — Prawa ręka</option>
            <option value="free">Swobodne</option>
          </select>
          <select
            className="bg-gray-800 border border-gray-700 text-gray-300 text-sm rounded-lg px-3 py-2 focus:outline-none focus:border-violet-500"
            value={filters.classification_result}
            onChange={e => setFilters({ ...filters, classification_result: e.target.value })}
          >
            <option value="">Wszystkie wyniki</option>
            <option value="Left">Left (lewa ręka)</option>
            <option value="Right">Right (prawa ręka)</option>
          </select>
          <input type="date"
            className="bg-gray-800 border border-gray-700 text-gray-300 text-sm rounded-lg px-3 py-2 focus:outline-none focus:border-violet-500"
            value={filters.date_from}
            onChange={e => setFilters({ ...filters, date_from: e.target.value })}
          />
          <input type="date"
            className="bg-gray-800 border border-gray-700 text-gray-300 text-sm rounded-lg px-3 py-2 focus:outline-none focus:border-violet-500"
            value={filters.date_to}
            onChange={e => setFilters({ ...filters, date_to: e.target.value })}
          />
          <button onClick={fetchSessions}
            className="px-4 py-2 bg-violet-600 hover:bg-violet-500 text-white text-sm rounded-lg transition">
            Filtruj
          </button>
        </div>

        {/* Table */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl overflow-hidden">
          {loading ? (
            <div className="p-8 text-center text-gray-500">Ładowanie...</div>
          ) : sessions.length === 0 ? (
            <div className="p-8 text-center text-gray-500">Brak sesji spełniających kryteria</div>
          ) : (
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-800 text-gray-400 text-left">
                  <th className="px-4 py-3 font-medium">Tytuł</th>
                  <th className="px-4 py-3 font-medium">Typ badania</th>
                  <th className="px-4 py-3 font-medium">Wynik modelu</th>
                  <th className="px-4 py-3 font-medium">Pewność</th>
                  <th className="px-4 py-3 font-medium">Czas</th>
                  <th className="px-4 py-3 font-medium">Data</th>
                  <th className="px-4 py-3 font-medium"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-800">
                {sessions.map(s => (
                  <tr key={s.id} className="hover:bg-gray-800/50 transition">
                    <td className="px-4 py-3 text-white font-medium">{s.title}</td>
                    <td className="px-4 py-3 text-gray-400">{TYPE_LABELS[s.analysis_type] || s.analysis_type}</td>
                    <td className="px-4 py-3">
                      {s.classification_result ? (
                        <span className={`text-xs px-2 py-1 rounded-full border font-medium ${RESULT_COLORS[s.classification_result] || 'text-gray-400 bg-gray-800 border-gray-700'}`}>
                          {s.classification_result}
                        </span>
                      ) : '—'}
                    </td>
                    <td className="px-4 py-3 text-gray-400">
                      {s.confidence_score ? `${Math.round(s.confidence_score * 100)}%` : '—'}
                    </td>
                    <td className="px-4 py-3 text-gray-400">{s.duration_seconds}s</td>
                    <td className="px-4 py-3 text-gray-400">{new Date(s.created_at).toLocaleDateString('pl-PL')}</td>
                    <td className="px-4 py-3">
                      <button onClick={() => handleDelete(s.id)}
                        className="text-gray-600 hover:text-red-400 transition text-xs">
                        Usuń
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </Layout>
  )
}
