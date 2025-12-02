import { post, get } from '@/utils/request.js'

export function login(phone, password) {
  return post('/auth/login', { phone, password })
}

export function register(phone, password, nickname) {
  return post('/auth/register', { phone, password, nickname })
}

export function getCurrentUser() {
  return get('/auth/me')
}
