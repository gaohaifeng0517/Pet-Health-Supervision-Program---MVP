import { get, post, put, del } from '@/utils/request.js'

export function getTodayTasks(petId, date) {
  let url = `/pets/${petId}/tasks`
  if (date) url += `?date=${date}`
  return get(url)
}

export function createTask(petId, data) {
  return post(`/pets/${petId}/tasks`, data)
}

export function updateTask(petId, taskId, data) {
  return put(`/pets/${petId}/tasks/${taskId}`, data)
}

export function toggleTask(petId, taskId) {
  return post(`/pets/${petId}/tasks/${taskId}/toggle`)
}

export function deleteTask(petId, taskId) {
  return del(`/pets/${petId}/tasks/${taskId}`)
}
