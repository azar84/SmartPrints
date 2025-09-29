import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react'
import { api, Project, ProjectDetail, WorkflowStatus } from '@/lib/api'
import toast from 'react-hot-toast'

interface ProjectContextType {
  projects: Project[]
  currentProject: ProjectDetail | null
  workflowStatus: WorkflowStatus | null
  isLoading: boolean
  error: string | null
  
  // Actions
  loadProjects: () => Promise<void>
  loadProject: (projectId: string) => Promise<void>
  createProject: (data: any) => Promise<Project | null>
  startWorkflow: (projectId: string, data: any) => Promise<boolean>
  approveCheckpoint: (projectId: string, data: any) => Promise<boolean>
  rejectCheckpoint: (projectId: string, data: any) => Promise<boolean>
  refreshWorkflowStatus: (projectId: string) => Promise<void>
}

const ProjectContext = createContext<ProjectContextType | undefined>(undefined)

export const useProject = () => {
  const context = useContext(ProjectContext)
  if (context === undefined) {
    throw new Error('useProject must be used within a ProjectProvider')
  }
  return context
}

interface ProjectProviderProps {
  children: ReactNode
}

export const ProjectProvider: React.FC<ProjectProviderProps> = ({ children }) => {
  const [projects, setProjects] = useState<Project[]>([])
  const [currentProject, setCurrentProject] = useState<ProjectDetail | null>(null)
  const [workflowStatus, setWorkflowStatus] = useState<WorkflowStatus | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const loadProjects = async () => {
    try {
      setIsLoading(true)
      setError(null)
      const projectsData = await api.projects.list()
      setProjects(projectsData)
    } catch (error: any) {
      console.error('Failed to load projects:', error)
      setError(error.response?.data?.error?.message || 'Failed to load projects')
      toast.error('Failed to load projects')
    } finally {
      setIsLoading(false)
    }
  }

  const loadProject = async (projectId: string) => {
    try {
      setIsLoading(true)
      setError(null)
      const projectData = await api.projects.get(projectId)
      setCurrentProject(projectData)
      
      // Load workflow status if project is processing
      if (projectData.status === 'processing') {
        await refreshWorkflowStatus(projectId)
      }
    } catch (error: any) {
      console.error('Failed to load project:', error)
      setError(error.response?.data?.error?.message || 'Failed to load project')
      toast.error('Failed to load project')
    } finally {
      setIsLoading(false)
    }
  }

  const createProject = async (data: any): Promise<Project | null> => {
    try {
      setIsLoading(true)
      setError(null)
      const newProject = await api.projects.create(data)
      setProjects(prev => [newProject, ...prev])
      toast.success('Project created successfully!')
      return newProject
    } catch (error: any) {
      console.error('Failed to create project:', error)
      setError(error.response?.data?.error?.message || 'Failed to create project')
      toast.error('Failed to create project')
      return null
    } finally {
      setIsLoading(false)
    }
  }

  const startWorkflow = async (projectId: string, data: any): Promise<boolean> => {
    try {
      setIsLoading(true)
      setError(null)
      await api.projects.startWorkflow(projectId, data)
      
      // Update project status
      setProjects(prev => prev.map(p => 
        p.id === projectId ? { ...p, status: 'processing' as const } : p
      ))
      
      if (currentProject?.id === projectId) {
        setCurrentProject(prev => prev ? { ...prev, status: 'processing' as const } : null)
      }
      
      toast.success('Workflow started successfully!')
      return true
    } catch (error: any) {
      console.error('Failed to start workflow:', error)
      setError(error.response?.data?.error?.message || 'Failed to start workflow')
      toast.error('Failed to start workflow')
      return false
    } finally {
      setIsLoading(false)
    }
  }

  const approveCheckpoint = async (projectId: string, data: any): Promise<boolean> => {
    try {
      setIsLoading(true)
      setError(null)
      await api.projects.approveCheckpoint(projectId, data)
      
      toast.success('Checkpoint approved successfully!')
      
      // Refresh workflow status
      await refreshWorkflowStatus(projectId)
      
      return true
    } catch (error: any) {
      console.error('Failed to approve checkpoint:', error)
      setError(error.response?.data?.error?.message || 'Failed to approve checkpoint')
      toast.error('Failed to approve checkpoint')
      return false
    } finally {
      setIsLoading(false)
    }
  }

  const rejectCheckpoint = async (projectId: string, data: any): Promise<boolean> => {
    try {
      setIsLoading(true)
      setError(null)
      await api.projects.rejectCheckpoint(projectId, data)
      
      toast.success('Checkpoint rejected. Workflow will restart.')
      
      // Refresh workflow status
      await refreshWorkflowStatus(projectId)
      
      return true
    } catch (error: any) {
      console.error('Failed to reject checkpoint:', error)
      setError(error.response?.data?.error?.message || 'Failed to reject checkpoint')
      toast.error('Failed to reject checkpoint')
      return false
    } finally {
      setIsLoading(false)
    }
  }

  const refreshWorkflowStatus = async (projectId: string) => {
    try {
      const status = await api.projects.getWorkflowStatus(projectId)
      setWorkflowStatus(status)
      
      // Update project progress
      setProjects(prev => prev.map(p => 
        p.id === projectId ? { ...p, progress: status.progress } : p
      ))
      
      if (currentProject?.id === projectId) {
        setCurrentProject(prev => prev ? { ...prev, progress: status.progress } : null)
      }
    } catch (error: any) {
      console.error('Failed to refresh workflow status:', error)
    }
  }

  // Auto-refresh workflow status for active projects
  useEffect(() => {
    const interval = setInterval(() => {
      if (currentProject?.status === 'processing') {
        refreshWorkflowStatus(currentProject.id)
      }
    }, 5000) // Refresh every 5 seconds

    return () => clearInterval(interval)
  }, [currentProject])

  const value: ProjectContextType = {
    projects,
    currentProject,
    workflowStatus,
    isLoading,
    error,
    loadProjects,
    loadProject,
    createProject,
    startWorkflow,
    approveCheckpoint,
    rejectCheckpoint,
    refreshWorkflowStatus,
  }

  return (
    <ProjectContext.Provider value={value}>
      {children}
    </ProjectContext.Provider>
  )
}
