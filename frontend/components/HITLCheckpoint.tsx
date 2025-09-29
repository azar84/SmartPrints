import React, { useState } from 'react'
import { useProject } from '@/contexts/ProjectContext'
import { CheckCircleIcon, XMarkIcon, ExclamationTriangleIcon } from '@heroicons/react/24/outline'

interface HITLCheckpointProps {
  checkpoint: any
  projectId: string
}

const HITLCheckpoint: React.FC<HITLCheckpointProps> = ({ checkpoint, projectId }) => {
  const { approveCheckpoint, rejectCheckpoint } = useProject()
  const [isProcessing, setIsProcessing] = useState(false)
  const [feedback, setFeedback] = useState('')
  const [showFeedback, setShowFeedback] = useState(false)

  const handleApprove = async () => {
    setIsProcessing(true)
    try {
      await approveCheckpoint(projectId, {
        checkpoint: checkpoint.name,
        action: 'approve',
        feedback: feedback || undefined,
      })
    } finally {
      setIsProcessing(false)
    }
  }

  const handleReject = async () => {
    setIsProcessing(true)
    try {
      await rejectCheckpoint(projectId, {
        checkpoint: checkpoint.name,
        action: 'reject',
        feedback: feedback || undefined,
      })
    } finally {
      setIsProcessing(false)
    }
  }

  const getCheckpointIcon = (status: string) => {
    switch (status) {
      case 'approved':
        return <CheckCircleIcon className="h-5 w-5 text-green-500" />
      case 'rejected':
        return <XMarkIcon className="h-5 w-5 text-red-500" />
      default:
        return <ExclamationTriangleIcon className="h-5 w-5 text-yellow-500" />
    }
  }

  const getCheckpointClass = (status: string) => {
    switch (status) {
      case 'approved':
        return 'hitl-checkpoint-approved'
      case 'rejected':
        return 'hitl-checkpoint-rejected'
      default:
        return 'hitl-checkpoint-pending'
    }
  }

  const getStatusText = (status: string) => {
    switch (status) {
      case 'approved':
        return 'Approved'
      case 'rejected':
        return 'Rejected'
      default:
        return 'Pending Review'
    }
  }

  return (
    <div className={getCheckpointClass(checkpoint.status || 'pending')}>
      <div className="flex items-start justify-between">
        <div className="flex items-start">
          {getCheckpointIcon(checkpoint.status || 'pending')}
          <div className="ml-3">
            <h4 className="text-sm font-medium text-gray-900">
              {checkpoint.name || 'Checkpoint'}
            </h4>
            <p className="text-sm text-gray-600 mt-1">
              {checkpoint.description || 'This checkpoint requires human review and approval.'}
            </p>
            
            {checkpoint.artifacts && checkpoint.artifacts.length > 0 && (
              <div className="mt-2">
                <p className="text-xs text-gray-500 mb-1">Generated artifacts:</p>
                <div className="flex flex-wrap gap-1">
                  {checkpoint.artifacts.map((artifact: string, index: number) => (
                    <span
                      key={index}
                      className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-primary-100 text-primary-800"
                    >
                      {artifact}
                    </span>
                  ))}
                </div>
              </div>
            )}
            
            {checkpoint.feedback && (
              <div className="mt-2 p-2 bg-gray-100 rounded text-xs text-gray-700">
                <strong>Feedback:</strong> {checkpoint.feedback}
              </div>
            )}
          </div>
        </div>
        
        <div className="flex items-center space-x-2">
          <span className={`text-xs font-medium ${
            checkpoint.status === 'approved' ? 'text-green-600' :
            checkpoint.status === 'rejected' ? 'text-red-600' :
            'text-yellow-600'
          }`}>
            {getStatusText(checkpoint.status || 'pending')}
          </span>
        </div>
      </div>
      
      {(!checkpoint.status || checkpoint.status === 'pending') && (
        <div className="mt-4">
          <div className="flex items-center justify-between">
            <button
              type="button"
              onClick={() => setShowFeedback(!showFeedback)}
              className="text-sm text-gray-500 hover:text-gray-700"
            >
              {showFeedback ? 'Hide feedback' : 'Add feedback'}
            </button>
            
            <div className="flex space-x-2">
              <button
                type="button"
                onClick={handleReject}
                disabled={isProcessing}
                className="btn-danger text-sm"
              >
                {isProcessing ? 'Processing...' : 'Reject'}
              </button>
              <button
                type="button"
                onClick={handleApprove}
                disabled={isProcessing}
                className="btn-success text-sm"
              >
                {isProcessing ? 'Processing...' : 'Approve'}
              </button>
            </div>
          </div>
          
          {showFeedback && (
            <div className="mt-3">
              <textarea
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
                placeholder="Add feedback or comments..."
                className="input text-sm"
                rows={2}
              />
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default HITLCheckpoint
