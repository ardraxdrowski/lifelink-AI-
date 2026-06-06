import api from './index'
export const botAPI = {
  chat: (message, phone = '') => api.post('/bot/chat', { message, phone }),
}