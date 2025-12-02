import { get, post, put, del } from '@/utils/request.js'

export function getHealthRecords(petId, page = 1, limit = 20) {
  return get(`/pets/${petId}/health-records?page=${page}&limit=${limit}`)
}

export function createHealthRecord(petId, data) {
  return post(`/pets/${petId}/health-records`, data)
}

export function updateHealthRecord(petId, recordId, data) {
  return put(`/pets/${petId}/health-records/${recordId}`, data)
}

export function deleteHealthRecord(petId, recordId) {
  return del(`/pets/${petId}/health-records/${recordId}`)
}
