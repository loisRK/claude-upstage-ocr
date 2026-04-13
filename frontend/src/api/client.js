import axios from 'axios'

const client = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

// 공통 에러 핸들러 — TODO (3주차): Toast 알림 연동
client.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API 오류:', error.response?.data ?? error.message)
    return Promise.reject(error)
  },
)

export default client
