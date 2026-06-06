import api from './index'
export const requestAPI = {
  create:   data          => api.post('/requests', data),
  list:     params        => api.get('/requests', { params }),
  get:      id            => api.get(`/requests/${id}`),
  update:   (id, data)    => api.patch(`/requests/${id}`, data),
  escalate: id            => api.post(`/requests/${id}/escalate`),
  confirm:  (rid, mid)    => api.post(`/requests/${rid}/matches/${mid}/confirm`),
  decline:  (rid, mid, r) => api.post(`/requests/${rid}/matches/${mid}/decline?reason=${r}`),
}