import axios from 'axios'
import { SendMessageRequest, SendMessageResponse, TokenUsage } from '@/types/chat'

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api',
  timeout: 30000,
})

// Request interceptor for auth
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const chatAPI = {
  sendMessage: async (request: SendMessageRequest): Promise<SendMessageResponse> => {
    const response = await api.post('/chat/send', request)
    return response.data
  },

  uploadFile: async (file: File): Promise<{ fileId: string; url: string }> => {
    const formData = new FormData()
    formData.append('file', file)
    
    const response = await api.post('/files/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  getTokenUsage: async (): Promise<TokenUsage> => {
    const response = await api.get('/users/token-usage')
    return response.data
  },

  getConversations: async () => {
    const response = await api.get('/conversations')
    return response.data
  },

  getConversation: async (id: string) => {
    const response = await api.get(`/conversations/${id}`)
    return response.data
  },

  deleteConversation: async (id: string) => {
    const response = await api.delete(`/conversations/${id}`)
    return response.data
  },
}

export const authAPI = {
  login: async (email: string, password: string) => {
    const response = await api.post('/auth/login', { email, password })
    return response.data
  },

  register: async (name: string, email: string, password: string) => {
    const response = await api.post('/auth/register', { name, email, password })
    return response.data
  },

  logout: async () => {
    const response = await api.post('/auth/logout')
    localStorage.removeItem('auth_token')
    return response.data
  },

  getProfile: async () => {
    const response = await api.get('/auth/profile')
    return response.data
  },
}

export default api