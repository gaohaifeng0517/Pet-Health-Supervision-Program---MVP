import { get, post, del } from '@/utils/request.js'

export function getPlans(petId, status) {
  let url = `/pets/${petId}/plans`
  if (status) url += `?status=${status}`
  return get(url)
}

export function generatePlan(petId, data) {
  return post(`/pets/${petId}/plans/generate`, data)
}

export function togglePlanTask(petId, planId, taskId) {
  return post(`/pets/${petId}/plans/${planId}/tasks/${taskId}/toggle`)
}

export function cancelPlan(petId, planId) {
  return del(`/pets/${petId}/plans/${planId}`)
}
