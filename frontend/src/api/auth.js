import api from './index'
export const authAPI = {
  login:    (email, password)       => api.post('/auth/login',   { email, password }),
  register: (email, password, role) => api.post('/auth/register', { email, password, role }),
  refresh:  (token)                 => api.post('/auth/refresh',  { refresh_token: token }),
  me:       ()                      => api.get('/auth/me'),
}