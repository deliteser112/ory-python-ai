import axios from 'axios'
import { Document, DocumentList, QueryRequest, QueryResponse, DashboardResponse, ChartData } from '../types'

const API_BASE_URL = '/api'

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Document API endpoints
export const documentAPI = {
  // Upload documents
  uploadDocuments: async (files: File[]): Promise<Document[]> => {
    const formData = new FormData()
    files.forEach(file => formData.append('files', file))
    
    const response = await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  // Get all documents
  getDocuments: async (skip = 0, limit = 100): Promise<DocumentList> => {
    const response = await api.get(`/documents?skip=${skip}&limit=${limit}`)
    return response.data
  },

  // Get document by ID
  getDocument: async (id: number): Promise<Document> => {
    const response = await api.get(`/documents/${id}`)
    return response.data
  },

  // Delete document
  deleteDocument: async (id: number): Promise<void> => {
    await api.delete(`/documents/${id}`)
  },

  // Get document statistics
  getDocumentStats: async () => {
    const response = await api.get('/documents/stats/summary')
    return response.data
  },
}

// Query API endpoints
export const queryAPI = {
  // Process natural language query
  processQuery: async (request: QueryRequest): Promise<QueryResponse> => {
    const response = await api.post('/query/query', request)
    return response.data
  },

  // Get query suggestions
  getQuerySuggestions: async () => {
    const response = await api.get('/query/suggestions')
    return response.data
  },

  // Get query patterns
  getQueryPatterns: async () => {
    const response = await api.get('/query/patterns')
    return response.data
  },

  // Get query statistics
  getQueryStats: async () => {
    const response = await api.get('/query/stats')
    return response.data
  },
}

// Dashboard API endpoints
export const dashboardAPI = {
  // Get main dashboard data
  getDashboardData: async (): Promise<DashboardResponse> => {
    const response = await api.get('/dashboard')
    return response.data
  },

  // Get metadata summary
  getMetadataSummary: async () => {
    const response = await api.get('/dashboard/metadata-summary')
    return response.data
  },

  // Get trend data
  getTrendData: async (days = 30) => {
    const response = await api.get(`/dashboard/trends?days=${days}`)
    return response.data
  },

  // Get chart data for agreement types
  getAgreementTypeChartData: async (): Promise<ChartData> => {
    const response = await api.get('/dashboard/charts/agreement-types')
    return response.data
  },

  // Get chart data for jurisdictions
  getJurisdictionChartData: async (): Promise<ChartData> => {
    const response = await api.get('/dashboard/charts/jurisdictions')
    return response.data
  },

  // Get chart data for industries
  getIndustryChartData: async (): Promise<ChartData> => {
    const response = await api.get('/dashboard/charts/industries')
    return response.data
  },

  // Get chart data for confidence distribution
  getConfidenceDistributionChartData: async (): Promise<ChartData> => {
    const response = await api.get('/dashboard/charts/confidence-distribution')
    return response.data
  },

  // Get recent activity
  getRecentActivity: async (limit = 10) => {
    const response = await api.get(`/dashboard/recent-activity?limit=${limit}`)
    return response.data
  },

  // Get processing statistics
  getProcessingStats: async () => {
    const response = await api.get('/dashboard/processing-stats')
    return response.data
  },
}

// Error handling utility
export const handleAPIError = (error: any): string => {
  if (axios.isAxiosError(error)) {
    if (error.response?.data?.detail) {
      return error.response.data.detail
    }
    if (error.response?.status === 404) {
      return 'Resource not found'
    }
    if (error.response?.status === 500) {
      return 'Internal server error'
    }
    return error.message || 'An error occurred'
  }
  return 'An unexpected error occurred'
}

export default api
