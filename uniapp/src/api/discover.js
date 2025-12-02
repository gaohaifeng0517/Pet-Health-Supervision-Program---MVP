import { get } from '@/utils/request.js'

export function getArticles(category, page = 1) {
  let url = `/discover/articles?page=${page}`
  if (category) url += `&category=${category}`
  return get(url)
}

export function getArticle(id) {
  return get(`/discover/articles/${id}`)
}
