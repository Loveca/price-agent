import axios from 'axios'

const http = axios.create({ baseURL: '/api' })

export const fetchNews = (params) => http.get('/news', { params })
export const fetchNewsDetail = (id) => http.get(`/news/${id}`)
export const triggerAgent = () => http.post('/trigger')
export const getSchedule = () => http.get('/schedule')
export const updateSchedule = (data) => http.put('/schedule', data)
export const getStats = () => http.get('/stats')
