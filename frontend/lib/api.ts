import axios, { AxiosInstance, AxiosResponse } from 'axios'
import toast from 'react-hot-toast'

// API Configuration
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'

// Create axios instance
export const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    return response
  },
  (error) => {
    if (error.response?.status === 401) {
      // Unauthorized - clear token and redirect to login
      localStorage.removeItem('access_token')
      window.location.href = '/login'
    } else if (error.response?.status === 429) {
      // Rate limited
      toast.error('Rate limit exceeded. Please try again later.')
    } else if (error.response?.status >= 500) {
      // Server error
      toast.error('Server error. Please try again later.')
    } else if (error.code === 'NETWORK_ERROR') {
      // Network error
      toast.error('Network error. Please check your connection.')
    }
    
    return Promise.reject(error)
  }
)

// API Types
export interface Project {
  id: string
  name: string
  address: string
  municipality: string
  zoning?: string
  building_type?: string
  description?: string
  status: 'draft' | 'processing' | 'completed' | 'failed'
  progress: number
  created_at: string
  updated_at: string
  workflow_id?: string
  agents_completed: number
  total_agents: number
}

export interface ProjectDetail extends Project {
  workflow_state?: {
    current_step?: string
    status: string
    progress: number
    completed_agents: string[]
    failed_agents: string[]
    hitl_checkpoints: any[]
  }
  artifacts: Record<string, string>
  hitl_checkpoints: any[]
}

export interface WorkflowStatus {
  workflow_id: string
  status: string
  current_agent?: string
  progress: number
  estimated_completion?: string
  steps: Array<{
    agent: string
    status: string
    completed_at?: string
    started_at?: string
    duration?: number
    estimated_completion?: string
    error?: string
  }>
}

export interface Agent {
  id: string
  name: string
  status: string
  version: string
  capabilities: string[]
  avg_processing_time: number
  success_rate: number
}

export interface User {
  id: string
  email: string
  name: string
  role: string
  created_at: string
  last_login?: string
}

// API Methods
export const api = {
  // Authentication
  auth: {
    login: async (email: string, password: string) => {
      const response = await apiClient.post('/auth/login', { email, password })
      return response.data
    },
    
    logout: async () => {
      const response = await apiClient.post('/auth/logout')
      return response.data
    },
    
    getCurrentUser: async (): Promise<User> => {
      const response = await apiClient.get('/auth/me')
      return response.data
    },
    
    refreshToken: async (refreshToken: string) => {
      const response = await apiClient.post('/auth/refresh', { refresh_token: refreshToken })
      return response.data
    },
  },
  
  // Projects
  projects: {
    list: async (params?: {
      page?: number
      limit?: number
      status?: string
      search?: string
    }): Promise<Project[]> => {
      const response = await apiClient.get('/projects/', { params })
      return response.data
    },
    
    get: async (projectId: string): Promise<ProjectDetail> => {
      const response = await apiClient.get(`/projects/${projectId}/`)
      return response.data
    },
    
    create: async (data: {
      name: string
      address: string
      municipality: string
      zoning: string
      building_type?: string
      description?: string
    }): Promise<Project> => {
      console.log('API: Creating project with data:', data)
      try {
        const response = await apiClient.post('/projects/', data)
        console.log('API: Project created successfully:', response.data)
        return response.data
      } catch (error: any) {
        console.error('API: Project creation failed:', error.response?.data || error.message)
        
        // Check if it's a validation error for custom zoning
        if (error.response?.status === 422 && error.response?.data?.detail) {
          const details = error.response.data.detail
          if (Array.isArray(details) && details.some(d => d.loc?.includes('zoning'))) {
            throw new Error('Custom zoning classifications are not yet supported by the backend. Please select from the predefined options or contact support.')
          }
        }
        
        throw error
      }
    },

    update: async (projectId: string, data: {
      name?: string
      address?: string
      municipality?: string
      zoning?: string
      building_type?: string
      description?: string
    }): Promise<Project> => {
      console.log('API: Updating project with data:', data)
      try {
        const response = await apiClient.put(`/projects/${projectId}`, data)
        console.log('API: Project updated successfully:', response.data)
        return response.data
      } catch (error: any) {
        console.error('API: Project update failed:', error.response?.data || error.message)
        
        // Check if it's a validation error for custom zoning
        if (error.response?.status === 422 && error.response?.data?.detail) {
          const details = error.response.data.detail
          if (Array.isArray(details) && details.some(d => d.loc?.includes('zoning'))) {
            throw new Error('Custom zoning classifications are not yet supported by the backend. Please select from the predefined options or contact support.')
          }
        }
        
        throw error
      }
    },

    delete: async (projectId: string): Promise<void> => {
      console.log('API: Deleting project:', projectId)
      try {
        await apiClient.delete(`/projects/${projectId}`)
        console.log('API: Project deleted successfully')
      } catch (error: any) {
        console.error('API: Project deletion failed:', error.response?.data || error.message)
        throw error
      }
    },
    
    startWorkflow: async (projectId: string, data: {
      input_documents: Record<string, string>
      program_requirements: any
      preferences: any
    }) => {
      const response = await apiClient.post(`/projects/${projectId}/start`, data)
      return response.data
    },
    
    // A1-Zoning Analysis
    analyzeA1Zoning: async (projectId: string) => {
      const response = await apiClient.post(`/projects/${projectId}/analyze-a1`)
      return response.data
    },
    
    getWorkflowStatus: async (projectId: string): Promise<WorkflowStatus> => {
      const response = await apiClient.get(`/projects/${projectId}/status/`)
      return response.data
    },
    
    approveCheckpoint: async (projectId: string, data: {
      checkpoint: string
      action: string
      feedback?: string
      changes_requested?: any
    }) => {
      const response = await apiClient.post(`/projects/${projectId}/approve/`, data)
      return response.data
    },
    
    rejectCheckpoint: async (projectId: string, data: {
      checkpoint: string
      action: string
      feedback?: string
      changes_requested?: any
    }) => {
      const response = await apiClient.post(`/projects/${projectId}/reject/`, data)
      return response.data
    },
  },
  
  // Agents
  agents: {
    list: async (statusFilter?: string): Promise<Agent[]> => {
      const response = await apiClient.get('/agents/', {
        params: statusFilter ? { status: statusFilter } : {}
      })
      return response.data
    },
    
    get: async (agentId: string) => {
      const response = await apiClient.get(`/agents/${agentId}/`)
      return response.data
    },
    
    execute: async (agentId: string, data: {
      project_id: string
      input_data: any
      options?: any
    }) => {
      const response = await apiClient.post(`/agents/${agentId}/execute`, data)
      return response.data
    },
    
    getHealth: async (agentId: string) => {
      const response = await apiClient.get(`/agents/${agentId}/health`)
      return response.data
    },
    
    getMetrics: async (agentId: string) => {
      const response = await apiClient.get(`/agents/${agentId}/metrics`)
      return response.data
    },
  },
  
  // Health
  health: {
    check: async () => {
      const response = await apiClient.get('/health/')
      return response.data
    },
    
    getMetrics: async () => {
      const response = await apiClient.get('/health/metrics/')
      return response.data
    },
  },
  
  // File upload
  files: {
    upload: async (file: File, projectId: string, type: string) => {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('document_type', type)
      
      const response = await apiClient.post(`/projects/${projectId}/documents`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      return response.data
    },
    
    download: async (fileId: string) => {
      const response = await apiClient.get(`/files/${fileId}/download`, {
        responseType: 'blob',
      })
      return response.data
    },
  },

  documents: {
    list: async (projectId: string) => {
      const response = await apiClient.get(`/projects/${projectId}/documents`)
      return response.data
    },
    
    delete: async (projectId: string, documentId: string) => {
      const response = await apiClient.delete(`/projects/${projectId}/documents/${documentId}`)
      return response.data
    },
    
    download: async (projectId: string, documentId: string) => {
      const response = await apiClient.get(`/projects/${projectId}/documents/${documentId}/download`, {
        responseType: 'blob',
      })
      return response.data
    },
  },
}

export default api
