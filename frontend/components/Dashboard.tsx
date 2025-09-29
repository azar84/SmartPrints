import React, { useEffect, useState } from 'react'
import { useProject } from '@/contexts/ProjectContext'
import { useWebSocket } from '@/contexts/WebSocketContext'
import { api, Agent } from '@/lib/api'
import ProjectCard from './ProjectCard'
import WorkflowProgress from './WorkflowProgress'
import AgentStatus from './AgentStatus'
import CreateProjectModal from './CreateProjectModal'
import HITLCheckpoint from './HITLCheckpoint'
import {
  PlusIcon,
  FolderIcon,
  CubeIcon,
  ChartBarIcon,
  ClockIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
} from '@heroicons/react/24/outline'

const Dashboard: React.FC = () => {
  const { projects, currentProject, workflowStatus, loadProjects, isLoading } = useProject()
  const { isConnected } = useWebSocket()
  const [agents, setAgents] = useState<Agent[]>([])
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [stats, setStats] = useState({
    totalProjects: 0,
    activeProjects: 0,
    completedProjects: 0,
    healthyAgents: 0,
  })

  useEffect(() => {
    loadProjects()
    loadAgents()
  }, [])

  useEffect(() => {
    // Update stats when projects change
    setStats({
      totalProjects: projects.length,
      activeProjects: projects.filter(p => p.status === 'processing').length,
      completedProjects: projects.filter(p => p.status === 'completed').length,
      healthyAgents: agents.filter(a => a.status === 'healthy').length,
    })
  }, [projects, agents])

  const loadAgents = async () => {
    try {
      const agentsData = await api.agents.list()
      setAgents(agentsData)
    } catch (error) {
      console.error('Failed to load agents:', error)
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircleIcon className="h-5 w-5 text-green-500" />
      case 'processing':
        return <ClockIcon className="h-5 w-5 text-primary-500" />
      case 'failed':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-500" />
      default:
        return <FolderIcon className="h-5 w-5 text-gray-500" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-600 bg-green-100'
      case 'processing':
        return 'text-primary-600 bg-primary-100'
      case 'failed':
        return 'text-red-600 bg-red-100'
      default:
        return 'text-gray-600 bg-gray-100'
    }
  }

  return (
    <div className="space-y-8 md:ml-64">
      {/* Header Section */}
      <div className="bg-white rounded-lg border p-6 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div className="flex-1">
            <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
            <p className="mt-2 text-lg text-gray-600">
              Monitor your architectural design projects and agent workflows
            </p>
          </div>
          <div className="flex-shrink-0">
            <button
              type="button"
              className="btn-primary w-full sm:w-auto"
              onClick={() => setShowCreateModal(true)}
            >
              <PlusIcon className="h-5 w-5 mr-2" />
              New Project
            </button>
          </div>
        </div>
        
        {/* Connection Status - Integrated into header */}
        <div className={`mt-4 p-3 rounded-lg ${isConnected ? 'bg-green-50 border border-green-200' : 'bg-primary-50 border border-primary-200'}`}>
          <div className="flex items-center">
            <div className={`w-2 h-2 rounded-full mr-3 ${isConnected ? 'bg-green-500' : 'bg-primary-500'}`} />
            <span className={`text-sm font-medium ${isConnected ? 'text-green-800' : 'text-primary-800'}`}>
              {isConnected ? 'Real-time updates enabled' : 'Real-time updates disabled (optional)'}
            </span>
          </div>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
        <div className="bg-white rounded-lg border p-6 hover:shadow-md transition-shadow shadow-sm">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <div className="w-12 h-12 bg-gray-100 rounded-lg flex items-center justify-center">
                <FolderIcon className="h-6 w-6 text-gray-600" />
              </div>
            </div>
            <div className="ml-4 flex-1">
              <p className="text-sm font-medium text-gray-500">Total Projects</p>
              <p className="text-2xl font-bold text-gray-900">{stats.totalProjects}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg border p-6 hover:shadow-md transition-shadow shadow-sm">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center">
                <ClockIcon className="h-6 w-6 text-primary-600" />
              </div>
            </div>
            <div className="ml-4 flex-1">
              <p className="text-sm font-medium text-gray-500">Active Projects</p>
              <p className="text-2xl font-bold text-gray-900">{stats.activeProjects}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg border p-6 hover:shadow-md transition-shadow shadow-sm">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center">
                <CheckCircleIcon className="h-6 w-6 text-green-600" />
              </div>
            </div>
            <div className="ml-4 flex-1">
              <p className="text-sm font-medium text-gray-500">Completed</p>
              <p className="text-2xl font-bold text-gray-900">{stats.completedProjects}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg border p-6 hover:shadow-md transition-shadow shadow-sm">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <div className="w-12 h-12 bg-accent-100 rounded-lg flex items-center justify-center">
                <CubeIcon className="h-6 w-6 text-accent-600" />
              </div>
            </div>
            <div className="ml-4 flex-1">
              <p className="text-sm font-medium text-gray-500">Healthy Agents</p>
              <p className="text-2xl font-bold text-gray-900">{stats.healthyAgents}/12</p>
            </div>
          </div>
        </div>
      </div>

      {/* Current Project Workflow */}
      {currentProject && workflowStatus && (
        <div className="bg-white rounded-lg border shadow-sm">
          <div className="px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900">
              Current Project: {currentProject.name}
            </h3>
            <p className="mt-1 text-sm text-gray-500">
              {currentProject.address}
            </p>
          </div>
          <div className="p-6">
            <WorkflowProgress workflow={workflowStatus} />
          </div>
        </div>
      )}

      {/* HITL Checkpoints */}
      {currentProject?.hitl_checkpoints && currentProject.hitl_checkpoints.length > 0 && (
        <div className="bg-white rounded-lg border shadow-sm">
          <div className="px-6 py-4 border-b border-gray-200">
            <h3 className="text-lg font-semibold text-gray-900">
              Human-in-the-Loop Checkpoints
            </h3>
            <p className="mt-1 text-sm text-gray-500">Review and approve agent decisions</p>
          </div>
          <div className="p-6">
            <div className="space-y-4">
              {currentProject.hitl_checkpoints.map((checkpoint, index) => (
                <HITLCheckpoint
                  key={index}
                  checkpoint={checkpoint}
                  projectId={currentProject.id}
                />
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Recent Projects */}
      <div className="bg-white rounded-lg border shadow-sm">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">Recent Projects</h3>
          <p className="mt-1 text-sm text-gray-500">Your latest architectural design projects</p>
        </div>
        <div className="p-6">
          {isLoading ? (
            <div className="space-y-4">
              {[...Array(3)].map((_, i) => (
                <div key={i} className="animate-pulse">
                  <div className="h-20 bg-gray-200 rounded-lg"></div>
                </div>
              ))}
            </div>
          ) : projects.length === 0 ? (
            <div className="text-center py-12">
              <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <FolderIcon className="h-8 w-8 text-gray-400" />
              </div>
              <h3 className="text-lg font-medium text-gray-900 mb-2">No projects yet</h3>
              <p className="text-gray-500 mb-6">
                Get started by creating your first architectural design project.
              </p>
              <button
                type="button"
                className="btn-primary"
                onClick={() => setShowCreateModal(true)}
              >
                <PlusIcon className="h-5 w-5 mr-2" />
                Create Your First Project
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {projects.slice(0, 6).map((project) => (
                <ProjectCard key={project.id} project={project} />
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Agent Status */}
      <div className="bg-white rounded-lg border shadow-sm">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">Agent Status</h3>
          <p className="mt-1 text-sm text-gray-500">Monitor the health and performance of AI agents</p>
        </div>
        <div className="p-6">
          <AgentStatus agents={agents} />
        </div>
      </div>

      {/* Create Project Modal */}
      <CreateProjectModal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
      />
    </div>
  )
}

export default Dashboard
