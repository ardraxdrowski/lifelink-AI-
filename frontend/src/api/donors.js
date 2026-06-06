import api from './index'
export const donorAPI = {
  register:        data          => api.post('/donors/register', data),
  questionnaire:   data          => api.post('/donors/questionnaire', data),
  me:              ()            => api.get('/donors/me'),
  update:          data          => api.patch('/donors/me', data),
  eligibility:     ()            => api.get('/donors/me/eligibility'),
  setAvailability: available     => api.patch(`/donors/me/availability?is_available=${available}`),
  list:            params        => api.get('/donors', { params }),
  get:             id            => api.get(`/donors/${id}`),
}