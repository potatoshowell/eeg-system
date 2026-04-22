import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { eegApi } from '../services/api'
import { useAuth } from '../hooks/useAuth'
import Layout from '../components/Layout'

const TYPE_LABELS = {
  motor_imagery_left:  'MI — Lewa',
  motor_imagery_right: 'MI — Prawa',
  free: 'Swobodne',
}

const RESULT_COLORS = {
  Left:  'text-blue-400 bg-blue-400/10',
  Right: 'text-green-400 bg-green-400/10',
}

export default function Dashboard() {
  const { user } = useAuth()
  const [sessions, setSessions] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    eegApi.getSessions({ limit: 5 })
      .then(r => setSessions(r.data.sessions))
      .finally(() => setLoading(false))
  }, [])

  const total = sessions.length
  const leftCount  = sessions.filter(s => s.classification_result === 'Left').length
  const rightCount = sessions.filter(s => s.classification_result === 'Right').length
  const avgConf = sessions.length
    ? Math.round(sessions.reduce((a, s) => a + (s.confidence_score || 0), 0) / sessions.length * 100)
    : 0

  return (
    <Layout>
      <div className="p-8">
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-white">Witaj, {user?.username} ! </h2>
          <p className="text-gray-400 mt-1">System analizy EEG — Motor Imagery</p>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-4 gap-4 mb-8">
          {[
            { label: 'Łączne sesje', value: total, color: 'violet' },
            { label: 'Wynik: Left', value: leftCount, color: 'blue' },
            { label: 'Wynik: Right', value: rightCount, color: 'green' },
            { label: 'Śr. pewność', value: `${avgConf}%`, color: 'amber' },
          ].map(s => (
            <div key={s.label} className="bg-gray-900 border border-gray-800 rounded-xl p-5">
              <p className="text-gray-400 text-sm">{s.label}</p>
              <p className={`text-3xl font-bold mt-1 text-${s.color}-400`}>{s.value}</p>
            </div>
          ))}
        </div>

        {/* Info card */}
        <div className="bg-violet-600/10 border border-violet-600/20 rounded-xl p-4 mb-6">
          <p className="text-violet-300 text-sm font-medium">Model: EA + CSP + CNN · Accuracy 78.13%</p>
          <p className="text-gray-400 text-xs mt-1">Dataset: PhysioNet EEG Motor Movement/Imagery · 109 subjects · klasyfikacja lewa/prawa ręka</p>
        </div>

        {/* Recent sessions */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl">
          <div className="flex items-center justify-between p-5 border-b border-gray-800">
            <h3 className="text-white font-semibold">Ostatnie sesje</h3>
            <Link to="/sessions" className="text-violet-400 text-sm hover:text-violet-300">Zobacz wszystkie →</Link>
          </div>
          {loading ? (
            <div className="p-8 text-center text-gray-500">Ładowanie...</div>
          ) : sessions.length === 0 ? (
            <div className="p-8 text-center">
              <p className="text-gray-500 mb-4">Brak sesji EEG</p>
              <Link to="/new-session" className="bg-violet-600 hover:bg-violet-500 text-white px-4 py-2 rounded-lg text-sm transition">
                Rozpocznij pierwsze badanie
              </Link>
            </div>
          ) : (
            <div className="divide-y divide-gray-800">
              {sessions.map(s => (
                <div key={s.id} className="flex items-center justify-between p-4 hover:bg-gray-800/50 transition">
                  <div>
                    <p className="text-white text-sm font-medium">{s.title}</p>
                    <p className="text-gray-500 text-xs mt-0.5">
                      {TYPE_LABELS[s.analysis_type]} · {s.duration_seconds}s · {new Date(s.created_at).toLocaleDateString('pl-PL')}
                    </p>
                  </div>
                  {s.classification_result && (
                    <span className={`text-xs px-2 py-1 rounded-full font-medium ${RESULT_COLORS[s.classification_result] || 'text-gray-400 bg-gray-800'}`}>
                      {s.classification_result}
                    </span>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </Layout>
  )
}
