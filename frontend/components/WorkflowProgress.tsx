import React from 'react'
import { WorkflowStatus } from '@/lib/api'
import { CheckCircleIcon, ClockIcon, ExclamationTriangleIcon, PlayIcon } from '@heroicons/react/24/outline'

interface WorkflowProgressProps {
  workflow: WorkflowStatus
}

const WorkflowProgress: React.FC<WorkflowProgressProps> = ({ workflow }) => {
  const getStepIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircleIcon className="h-5 w-5 text-green-500" />
      case 'running':
        return <PlayIcon className="h-5 w-5 text-primary-500" />
      case 'failed':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-500" />
      default:
        return <ClockIcon className="h-5 w-5 text-gray-400" />
    }
  }

  const getStepClass = (status: string) => {
    switch (status) {
      case 'completed':
        return 'workflow-step-completed'
      case 'running':
        return 'workflow-step-current'
      case 'failed':
        return 'workflow-step-failed'
      default:
        return 'workflow-step-pending'
    }
  }

  const getAgentName = (agentId: string) => {
    const agentNames: Record<string, string> = {
      'A1-Zoning': 'Zoning Analysis',
      'A2-SiteLayout': 'Site Layout',
      'A3-FloorPlans': 'Floor Plans',
      'A4-Openings': 'Doors & Windows',
      'A5-Kitchen': 'Kitchen Design',
      'A6-Baths': 'Bathroom Design',
      'A7-Stairs': 'Stair Design',
      'A8-MEP': 'MEP Systems',
      'A9-Structure': 'Structural Design',
      'A10-Elevations': 'Elevations',
      'A11-QA': 'Quality Assurance',
      'A12-Sheets': 'Sheet Generation',
    }
    return agentNames[agentId] || agentId
  }

  return (
    <div className="space-y-4">
      {/* Overall Progress */}
      <div className="flex items-center justify-between">
        <div className="flex items-center">
          <h4 className="text-sm font-medium text-gray-900">Workflow Progress</h4>
          <span className="ml-2 text-sm text-gray-500">
            {workflow.current_agent ? `Currently: ${getAgentName(workflow.current_agent)}` : 'Completed'}
          </span>
        </div>
        <div className="text-sm font-medium text-gray-900">
          {workflow.progress}%
        </div>
      </div>
      
      <div className="progress-bar">
        <div 
          className="progress-fill" 
          style={{ width: `${workflow.progress}%` }}
        />
      </div>

      {/* Workflow Steps */}
      <div className="space-y-2">
        {workflow.steps.map((step, index) => (
          <div key={step.agent} className={getStepClass(step.status)}>
            <div className="flex items-center">
              {getStepIcon(step.status)}
              <div className="ml-3 flex-1">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-900">
                    {getAgentName(step.agent)}
                  </span>
                  <span className="text-xs text-gray-500">
                    {step.status === 'completed' && step.duration && (
                      `${step.duration.toFixed(1)}s`
                    )}
                    {step.status === 'running' && step.estimated_completion && (
                      `ETA: ${new Date(step.estimated_completion).toLocaleTimeString()}`
                    )}
                  </span>
                </div>
                
                {step.status === 'failed' && step.error && (
                  <p className="text-xs text-red-600 mt-1">
                    Error: {step.error}
                  </p>
                )}
                
                {step.status === 'completed' && step.completed_at && (
                  <p className="text-xs text-gray-500">
                    Completed at {new Date(step.completed_at).toLocaleTimeString()}
                  </p>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Workflow Status */}
      <div className="flex items-center justify-between text-sm">
        <span className="text-gray-500">Status:</span>
        <span className={`font-medium ${
          workflow.status === 'completed' ? 'text-green-600' :
          workflow.status === 'running' ? 'text-primary-600' :
          workflow.status === 'failed' ? 'text-red-600' :
          'text-gray-600'
        }`}>
          {workflow.status.charAt(0).toUpperCase() + workflow.status.slice(1)}
        </span>
      </div>

      {workflow.estimated_completion && workflow.status === 'running' && (
        <div className="flex items-center justify-between text-sm">
          <span className="text-gray-500">Estimated completion:</span>
          <span className="font-medium text-gray-900">
            {new Date(workflow.estimated_completion).toLocaleString()}
          </span>
        </div>
      )}
    </div>
  )
}

export default WorkflowProgress
