import { get, post, put, del } from '@/utils/request.js'

export function getPets() {
  return get('/pets')
}

export function getPet(id) {
  return get(`/pets/${id}`)
}

export function createPet(data) {
  return post('/pets', data)
}

export function updatePet(id, data) {
  return put(`/pets/${id}`, data)
}

export function deletePet(id) {
  return del(`/pets/${id}`)
}

export function setPrimaryPet(id) {
  return post(`/pets/${id}/primary`)
}
