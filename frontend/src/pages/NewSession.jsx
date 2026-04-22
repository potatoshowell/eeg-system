import { useState, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { eegApi } from '../services/api'
import Layout from '../components/Layout'
import api from '../services/api'

export default function NewSession() {
  const navigate = useNavigate()
  const [form, setForm] = useState({ title: '', notes: '' })
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const fileRef = useRef()

  const handleFile = (e) => {
    const f = e.target.files[0]
    if (!f) return
    setFile(f)
    setError('')
    setResult(null)
    if (!form.title) setForm(prev => ({ ...prev, title: f.name.replace('.edf', '') }))
  }

  const handleSubmit = async () => {
    if (!form.title) return setError('Wpisz tytuł sesji')
    if (!file) return setError('Wybierz plik .edf')

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      // POPRAWKA: bez /api/ prefix bo axios baseURL już ma /api
      const { data } = await api.post('/eeg/predict-edf', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })

      setResult(data)

      const summary = data.summary
      const dominant = summary.right_predicted >= summary.left_predicted ? 'Right' : 'Left'
      const confidence = data.epochs.reduce((a, e) => a + e.confidence, 0) / data.epochs.length

      await eegApi.createSession({
        title: form.title,
        analysis_type: 'motor_imagery_left',
        duration_seconds: Math.round(summary.total_epochs * 4),
        classification_result: dominant,
        confidence_score: parseFloat(confidence.toFixed(4)),
        raw_score: parseFloat((summary.right_predicted / summary.total_epochs).toFixed(4)),
        notes: form.notes || `Plik: ${file.name} · Epok: ${summary.total_epochs} · Accuracy: ${(summary.accuracy * 100).toFixed(1)}%`,
        eeg_data: null,
      })

    } catch (e) {
      setError(e.response?.data?.detail || 'Błąd analizy pliku')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Layout>
      <div className="p-8 max-w-3xl">
        <h2 className="text-2xl font-bold text-white mb-1">Nowe badanie EEG</h2>
        <p className="text-gray-400 mb-8">Wgraj plik <span className="text-violet-400 font-mono">.edf</span> z danymi pacjenta — model sklasyfikuje każdą epokę</p>

        <div
          onClick={() => fileRef.current.click()}
          className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition mb-6 ${
            file ? 'border-violet-500 bg-violet-500/5' : 'border-gray-700 hover:border-gray-500'
          }`}
        >
          <input ref={fileRef} type="file" accept=".edf" onChange={handleFile} className="hidden" />
          {file ? (
            <div>
              <div className="w-12 h-12 bg-violet-600/20 rounded-xl flex items-center justify-center mx-auto mb-3">
                <svg className="w-6 h-6 text-violet-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <p className="text-white font-medium">{file.name}</p>
              <p className="text-gray-500 text-sm mt-1">{(file.size / 1024 / 1024).toFixed(2)} MB · kliknij aby zmienić</p>
            </div>
          ) : (
            <div>
              <div className="w-12 h-12 bg-gray-800 rounded-xl flex items-center justify-center mx-auto mb-3">
                <svg className="w-6 h-6 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                </svg>
              </div>
              <p className="text-gray-400">Kliknij aby wybrać plik <span className="text-violet-400">.edf</span></p>
              <p className="text-gray-600 text-sm mt-1">Np. S001R04.edf (Motor Imagery run)</p>
            </div>
          )}
        </div>

        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 mb-6 space-y-4">
          <div>
            <label className="block text-sm text-gray-400 mb-1">Tytuł sesji</label>
            <input
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-violet-500 transition"
              placeholder="np. S001 — Run 04 Motor Imagery"
              value={form.title}
              onChange={e => setForm({ ...form, title: e.target.value })}
              disabled={loading}
            />
          </div>
          <div>
            <label className="block text-sm text-gray-400 mb-1">Notatki (opcjonalnie)</label>
            <input
              className="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2.5 text-white focus:outline-none focus:border-violet-500 transition"
              placeholder="Dodatkowe informacje o badaniu..."
              value={form.notes}
              onChange={e => setForm({ ...form, notes: e.target.value })}
              disabled={loading}
            />
          </div>
          <div className="bg-gray-800/50 rounded-lg p-3 text-xs text-gray-500">
            <p className="font-medium text-gray-400 mb-1">Jakie pliki obsługuje model?</p>
            <p>Runy z zadaniem Motor Imagery: <span className="text-violet-400 font-mono">R03, R04, R07, R08, R11, R12</span></p>
            <p className="mt-1">Model klasyfikuje: <span className="text-blue-400">lewa ręka (T1)</span> vs <span className="text-green-400">prawa ręka (T2)</span></p>
          </div>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-400 text-sm">
            {error}
          </div>
        )}

        {result && (
          <div className="bg-gray-900 border border-gray-800 rounded-xl mb-6 overflow-hidden">
            <div className="p-5 border-b border-gray-800">
              <p className="text-white font-semibold mb-4">Wyniki klasyfikacji</p>
              <div className="grid grid-cols-4 gap-3">
                {[
                  { label: 'Epoki', value: result.summary.total_epochs, color: 'violet' },
                  { label: 'Poprawne', value: result.summary.correct, color: 'green' },
                  { label: 'Accuracy', value: `${(result.summary.accuracy * 100).toFixed(1)}%`, color: 'amber' },
                  { label: 'Left / Right', value: `${result.summary.left_predicted} / ${result.summary.right_predicted}`, color: 'blue' },
                ].map(s => (
                  <div key={s.label} className="bg-gray-800 rounded-lg p-3 text-center">
                    <p className={`text-xl font-bold text-${s.color}-400`}>{s.value}</p>
                    <p className="text-gray-500 text-xs mt-1">{s.label}</p>
                  </div>
                ))}
              </div>
            </div>
            <div className="max-h-64 overflow-y-auto">
              <table className="w-full text-sm">
                <thead className="sticky top-0 bg-gray-900">
                  <tr className="border-b border-gray-800 text-gray-400 text-left">
                    <th className="px-4 py-2 font-medium">Epoka</th>
                    <th className="px-4 py-2 font-medium">Prawdziwa</th>
                    <th className="px-4 py-2 font-medium">Przewidziana</th>
                    <th className="px-4 py-2 font-medium">Pewność</th>
                    <th className="px-4 py-2 font-medium">OK?</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-800">
                  {result.epochs.map(e => (
                    <tr key={e.epoch} className={e.correct ? '' : 'bg-red-500/5'}>
                      <td className="px-4 py-2 text-gray-400">#{e.epoch}</td>
                      <td className="px-4 py-2">
                        <span className={e.true_label === 'Left' ? 'text-blue-400' : 'text-green-400'}>{e.true_label}</span>
                      </td>
                      <td className="px-4 py-2">
                        <span className={e.predicted === 'Left' ? 'text-blue-400' : 'text-green-400'}>{e.predicted}</span>
                      </td>
                      <td className="px-4 py-2 text-gray-400">{(e.confidence * 100).toFixed(1)}%</td>
                      <td className="px-4 py-2">
                        {e.correct ? <span className="text-green-400">✓</span> : <span className="text-red-400">✗</span>}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        <div className="flex gap-3 items-center">
          {!result ? (
            <button
              onClick={handleSubmit}
              disabled={loading || !file}
              className="px-6 py-2.5 bg-violet-600 hover:bg-violet-500 disabled:opacity-40 text-white rounded-lg transition font-medium flex items-center gap-2"
            >
              {loading ? (
                <><div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />Analizowanie...</>
              ) : 'Uruchom analizę'}
            </button>
          ) : (
            <>
              <button onClick={() => { setResult(null); setFile(null); setForm({ title: '', notes: '' }) }}
                className="px-6 py-2.5 bg-gray-800 hover:bg-gray-700 text-white rounded-lg transition font-medium">
                Nowe badanie
              </button>
              <button onClick={() => navigate('/sessions')}
                className="px-6 py-2.5 bg-violet-600 hover:bg-violet-500 text-white rounded-lg transition font-medium">
                Zobacz sesje →
              </button>
            </>
          )}
        </div>
      </div>
    </Layout>
  )
}
