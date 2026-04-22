import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

api.interceptors.request.use(cfg => {
  const token = localStorage.getItem('token')
  if (token) cfg.headers.Authorization = `Bearer ${token}`
  return cfg
})

api.interceptors.response.use(
  r => r,
  err => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

export const authApi = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
}

export const eegApi = {
  getSessions: (params) => api.get('/eeg/sessions', { params }),
  getSession: (id) => api.get(`/eeg/sessions/${id}`),
  createSession: (data) => api.post('/eeg/sessions', data),
  deleteSession: (id) => api.delete(`/eeg/sessions/${id}`),
  exportCsv: () => api.get('/eeg/export/csv', { responseType: 'blob' }),
  exportJson: () => api.get('/eeg/export/json', { responseType: 'blob' }),
}

export default api
