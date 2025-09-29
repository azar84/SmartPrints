import React from 'react'
import Link from 'next/link'
import { Project } from '@/lib/api'
import { ClockIcon, CheckCircleIcon, ExclamationTriangleIcon, DocumentTextIcon } from '@heroicons/react/24/outline'

interface ProjectCardProps {
  project: Project
}

const ProjectCard: React.FC<ProjectCardProps> = ({ project }) => {
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircleIcon className="h-5 w-5 text-green-500" />
      case 'processing':
        return <ClockIcon className="h-5 w-5 text-primary-500" />
      case 'failed':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-500" />
      default:
        return <DocumentTextIcon className="h-5 w-5 text-gray-500" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'badge-success'
      case 'processing':
        return 'badge-info'
      case 'failed':
        return 'badge-danger'
      default:
        return 'badge-gray'
    }
  }

  const getStatusText = (status: string) => {
    switch (status) {
      case 'completed':
        return 'Completed'
      case 'processing':
        return 'Processing'
      case 'failed':
        return 'Failed'
      default:
        return 'Draft'
    }
  }

  return (
    <Link href={`/projects/${project.id}`}>
      <div className="card hover:shadow-lg transition-shadow duration-200 cursor-pointer">
        <div className="card-body">
          <div className="flex items-center justify-between">
            <div className="flex items-center">
              {getStatusIcon(project.status)}
              <div className="ml-3">
                <h4 className="text-sm font-medium text-gray-900 truncate">
                  {project.name}
                </h4>
                <p className="text-xs text-gray-500 truncate">
                  {project.address}
                </p>
              </div>
            </div>
            <span className={getStatusColor(project.status)}>
              {getStatusText(project.status)}
            </span>
          </div>
          
          <div className="mt-4">
            <div className="flex items-center justify-between text-xs text-gray-500 mb-1">
              <span>Progress</span>
              <span>{project.progress}%</span>
            </div>
            <div className="progress-bar">
              <div 
                className="progress-fill" 
                style={{ width: `${project.progress}%` }}
              />
            </div>
          </div>
          
          <div className="mt-3 flex items-center justify-between text-xs text-gray-500">
            <span>{project.agents_completed}/{project.total_agents} agents</span>
            <span>{new Date(project.created_at).toLocaleDateString()}</span>
          </div>
        </div>
      </div>
    </Link>
  )
}

export default ProjectCard
