import { apiClient } from './api'

export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  username: string
  email: string
  password: string
}

export interface RefreshTokenRequest {
  refresh_token: string
}

export interface AuthResponse {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}

export interface User {
  id: number
  username: string
  email: string
  is_active: boolean
}

export const authAPI = {
  async login(credentials: LoginRequest): Promise<AuthResponse> {
    const response = await apiClient.post('/auth/login', credentials)
    return response.data
  },

  async register(userData: RegisterRequest): Promise<{ message: string; user_id: number }> {
    const response = await apiClient.post('/auth/register', userData)
    return response.data
  },

  async refreshToken(refreshData: RefreshTokenRequest): Promise<AuthResponse> {
    const response = await apiClient.post('/auth/refresh', refreshData)
    return response.data
  },

  async logout(refreshData: RefreshTokenRequest): Promise<{ message: string }> {
    const response = await apiClient.post('/auth/logout', refreshData)
    return response.data
  },

  async getCurrentUser(): Promise<User> {
    const response = await apiClient.get('/auth/me')
    return response.data
  }
}
