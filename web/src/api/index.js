import request from './request'

export const authAPI = {
  login: (data) => request.post('/auth/login', data),
  register: (data) => request.post('/auth/register', data)
}

export const petsAPI = {
  list: () => request.get('/pets'),
  create: (data) => request.post('/pets', data),
  update: (id, data) => request.put(`/pets/${id}`, data),
  delete: (id) => request.delete(`/pets/${id}`),
  setPrimary: (id) => request.post(`/pets/${id}/primary`)
}

export const tasksAPI = {
  list: (petId, date) => request.get(`/pets/${petId}/tasks`, { params: { date } }),
  create: (petId, data) => request.post(`/pets/${petId}/tasks`, data),
  toggle: (petId, taskId) => request.post(`/pets/${petId}/tasks/${taskId}/toggle`),
  delete: (petId, taskId) => request.delete(`/pets/${petId}/tasks/${taskId}`)
}

export const healthAPI = {
  list: (petId, page = 1) => request.get(`/pets/${petId}/health-records`, { params: { page } }),
  create: (petId, data) => request.post(`/pets/${petId}/health-records`, data),
  delete: (petId, recordId) => request.delete(`/pets/${petId}/health-records/${recordId}`)
}

export const plansAPI = {
  list: (petId) => request.get(`/pets/${petId}/plans`),
  generate: (petId, data) => request.post(`/pets/${petId}/plans/generate`, data),
  toggleTask: (petId, planId, taskId) => request.post(`/pets/${petId}/plans/${planId}/tasks/${taskId}/toggle`)
}

export const aiAPI = {
  chat: (petId, message) => request.post('/ai/chat', { pet_id: petId, message })
}

export const discoverAPI = {
  articles: (category, page = 1) => request.get('/discover/articles', { params: { category, page } }),
  article: (id) => request.get(`/discover/articles/${id}`)
}

export const foodAnalysisAPI = {
  analyze: async (petId, imageFile) => {
    const formData = new FormData()
    formData.append('pet_id', petId)
    formData.append('image', imageFile)
    
    return request.post('/food-analysis/analyze', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      },
      timeout: 60000  // 60秒超时，因为AI分析需要时间
    })
  }
}
