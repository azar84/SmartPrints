import React from 'react'
import { Agent } from '@/lib/api'
import { CheckCircleIcon, ExclamationTriangleIcon, ClockIcon } from '@heroicons/react/24/outline'

interface AgentStatusProps {
  agents: Agent[]
}

const AgentStatus: React.FC<AgentStatusProps> = ({ agents }) => {
  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'healthy':
        return <CheckCircleIcon className="h-4 w-4 text-green-500" />
      case 'unhealthy':
        return <ExclamationTriangleIcon className="h-4 w-4 text-red-500" />
      default:
        return <ClockIcon className="h-4 w-4 text-yellow-500" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'healthy':
        return 'agent-status-healthy'
      case 'unhealthy':
        return 'agent-status-unhealthy'
      default:
        return 'agent-status-pending'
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

  const getAgentDescription = (agentId: string) => {
    const descriptions: Record<string, string> = {
      'A1-Zoning': 'Analyzes zoning constraints and calculates buildable envelopes',
      'A2-SiteLayout': 'Positions building mass and designs site circulation',
      'A3-FloorPlans': 'Packs rooms into footprints and optimizes circulation',
      'A4-Openings': 'Calculates opening sizes and positions with code compliance',
      'A5-Kitchen': 'Optimizes cabinet runs and appliance placement',
      'A6-Baths': 'Optimizes bathroom layouts and fixture placement',
      'A7-Stairs': 'Designs stair geometry and ensures code compliance',
      'A8-MEP': 'Basic mechanical, electrical, and plumbing layout',
      'A9-Structure': 'Calculates bearing paths and structural elements',
      'A10-Elevations': 'Generates 2D elevations and sections from 3D mass',
      'A11-QA': 'Runs rule engine validation and compliance checking',
      'A12-Sheets': 'Generates layered CAD files and PDF deliverables',
    }
    return descriptions[agentId] || 'Agent description not available'
  }

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {agents.map((agent) => (
        <div key={agent.id} className="card">
          <div className="card-body">
            <div className="flex items-center justify-between">
              <div className="flex items-center">
                {getStatusIcon(agent.status)}
                <div className="ml-3">
                  <h4 className="text-sm font-medium text-gray-900">
                    {getAgentName(agent.id)}
                  </h4>
                  <p className="text-xs text-gray-500">
                    {agent.id}
                  </p>
                </div>
              </div>
              <span className={getStatusColor(agent.status)}>
                {agent.status}
              </span>
            </div>
            
            <p className="mt-2 text-xs text-gray-600">
              {getAgentDescription(agent.id)}
            </p>
            
            <div className="mt-3 grid grid-cols-2 gap-4 text-xs">
              <div>
                <span className="text-gray-500">Success Rate:</span>
                <span className="ml-1 font-medium text-gray-900">
                  {(agent.success_rate * 100).toFixed(1)}%
                </span>
              </div>
              <div>
                <span className="text-gray-500">Avg Time:</span>
                <span className="ml-1 font-medium text-gray-900">
                  {agent.avg_processing_time.toFixed(1)}s
                </span>
              </div>
            </div>
            
            <div className="mt-2">
              <div className="text-xs text-gray-500 mb-1">Capabilities:</div>
              <div className="flex flex-wrap gap-1">
                {agent.capabilities.slice(0, 3).map((capability) => (
                  <span
                    key={capability}
                    className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-gray-100 text-gray-800"
                  >
                    {capability.replace('_', ' ')}
                  </span>
                ))}
                {agent.capabilities.length > 3 && (
                  <span className="text-xs text-gray-500">
                    +{agent.capabilities.length - 3} more
                  </span>
                )}
              </div>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

export default AgentStatus
