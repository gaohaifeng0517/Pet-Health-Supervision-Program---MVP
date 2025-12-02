import { post } from '@/utils/request.js'

export function sendChatMessage(petId, message) {
  return post('/ai/chat', { pet_id: petId, message })
}
