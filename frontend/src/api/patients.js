import api from './index'
export const patientAPI = {
  register:   data          => api.post('/patients/register', data),
  me:         ()            => api.get('/patients/me'),
  update:     data          => api.patch('/patients/me', data),
  list:       params        => api.get('/patients', { params }),
  get:        id            => api.get(`/patients/${id}`),
  updateById: (id, data)    => api.patch(`/patients/${id}`, data),
}