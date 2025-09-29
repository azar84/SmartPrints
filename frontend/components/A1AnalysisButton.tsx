import React, { useState, useEffect } from 'react'
import { 
  PlayIcon, 
  StopIcon, 
  ClockIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface A1AnalysisButtonProps {
  projectId: string
  projectZoning?: string
  onAnalysisComplete?: (results: any) => void
  onAnalysisStart?: () => void
  className?: string
  refreshTrigger?: number // Add this to trigger document refresh
}

const A1AnalysisButton: React.FC<A1AnalysisButtonProps> = ({
  projectId,
  projectZoning,
  onAnalysisComplete,
  onAnalysisStart,
  className = '',
  refreshTrigger
}) => {
  const [isRunning, setIsRunning] = useState(false)
  const [analysisStatus, setAnalysisStatus] = useState<'idle' | 'running' | 'completed' | 'failed'>('idle')
  const [progress, setProgress] = useState(0)
  const [projectDocuments, setProjectDocuments] = useState<any[]>([])

  // Load project documents on component mount and when refreshTrigger changes
  useEffect(() => {
    const loadProjectDocuments = async () => {
      try {
        const response = await api.documents.list(projectId)
        setProjectDocuments(response.documents || [])
      } catch (error) {
        console.error('Failed to load project documents:', error)
        setProjectDocuments([])
      }
    }
    
    loadProjectDocuments()
  }, [projectId, refreshTrigger])

  const startAnalysis = async () => {
    // Check if project has required documents
    const requiredTypes = ['survey_pdf', 'zoning_document']
    const hasRequiredDocs = requiredTypes.every(type => 
      projectDocuments.some(doc => doc.document_type === type)
    )
    
    if (projectDocuments.length === 0) {
      toast.error('Please upload project documents before running analysis')
      return
    }
    
    if (!hasRequiredDocs) {
      toast.error('Please upload both Survey PDF and Zoning Document for A1 analysis')
      return
    }
    
    if (!projectZoning) {
      toast.error('Project zoning classification is required for A1 analysis')
      return
    }

    try {
      setIsRunning(true)
      setAnalysisStatus('running')
      setProgress(0)
      
      if (onAnalysisStart) {
        onAnalysisStart()
      }

      toast.success(`Starting A1-Zoning analysis for ${projectZoning} zone with ${projectDocuments.length} documents...`)

      // Simulate progress updates
      const progressInterval = setInterval(() => {
        setProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval)
            return prev
          }
          return prev + Math.random() * 10
        })
      }, 1000)

      // Call A1 analysis API with enhanced context
      const results = await api.projects.analyzeA1Zoning(projectId)

      clearInterval(progressInterval)
      setProgress(100)
      setAnalysisStatus('completed')
      
      toast.success('A1-Zoning analysis completed successfully!')
      
      if (onAnalysisComplete) {
        onAnalysisComplete(results)
      }

    } catch (error: any) {
      console.error('Analysis error:', error)
      setAnalysisStatus('failed')
      toast.error(`Analysis failed: ${error.message || 'Unknown error'}`)
    } finally {
      setIsRunning(false)
    }
  }

  const stopAnalysis = () => {
    setIsRunning(false)
    setAnalysisStatus('idle')
    setProgress(0)
    toast('Analysis stopped')
  }

  const getButtonContent = () => {
    switch (analysisStatus) {
      case 'running':
        return (
          <>
            <ClockIcon className="h-4 w-4 mr-2 animate-spin" />
            Analyzing... {Math.round(progress)}%
          </>
        )
      case 'completed':
        return (
          <>
            <CheckCircleIcon className="h-4 w-4 mr-2" />
            Analysis Complete
          </>
        )
      case 'failed':
        return (
          <>
            <ExclamationTriangleIcon className="h-4 w-4 mr-2" />
            Analysis Failed
          </>
        )
      default:
        return (
          <>
            <PlayIcon className="h-4 w-4 mr-2" />
            Run A1 Analysis
          </>
        )
    }
  }

  const getButtonClass = () => {
    const baseClass = "btn flex items-center justify-center transition-all duration-200"
    
    switch (analysisStatus) {
      case 'running':
        return `${baseClass} bg-primary-500 text-white hover:bg-primary-600`
      case 'completed':
        return `${baseClass} bg-green-500 text-white hover:bg-green-600`
      case 'failed':
        return `${baseClass} bg-red-500 text-white hover:bg-red-600`
      default:
        return `${baseClass} btn-primary`
    }
  }

  const hasRequiredDocuments = () => {
    const requiredTypes = ['survey_pdf', 'zoning_document']
    return requiredTypes.every(type => 
      projectDocuments.some(doc => doc.document_type === type)
    )
  }

  const isDisabled = !hasRequiredDocuments() || !projectZoning || (isRunning && analysisStatus !== 'running')

  return (
    <div className={`space-y-3 ${className}`}>
      {/* Main Analysis Button */}
      <div className="flex items-center space-x-3">
        <button
          onClick={isRunning ? stopAnalysis : startAnalysis}
          disabled={isDisabled}
          className={`
            ${getButtonClass()}
            ${isDisabled ? 'opacity-50 cursor-not-allowed' : ''}
            ${analysisStatus === 'running' ? 'animate-pulse' : ''}
          `}
        >
          {getButtonContent()}
        </button>

        {analysisStatus === 'running' && (
          <button
            onClick={stopAnalysis}
            className="btn-outline flex items-center"
          >
            <StopIcon className="h-4 w-4 mr-2" />
            Stop
          </button>
        )}
      </div>

      {/* Progress Bar */}
      {analysisStatus === 'running' && (
        <div className="space-y-2">
          <div className="flex justify-between text-xs text-gray-500">
            <span>A1-Zoning Analysis Progress</span>
            <span>{Math.round(progress)}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div 
              className="bg-primary-500 h-2 rounded-full transition-all duration-300 ease-out"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      )}

      {/* Status Messages */}
      {projectDocuments.length === 0 && (
        <div className="flex items-center text-sm text-amber-600 bg-amber-50 border border-amber-200 rounded-lg p-3">
          <ExclamationTriangleIcon className="h-5 w-5 mr-2" />
          Upload project documents to enable A1-Zoning analysis
        </div>
      )}

      {projectDocuments.length > 0 && !hasRequiredDocuments() && (
        <div className="flex items-center text-sm text-amber-600 bg-amber-50 border border-amber-200 rounded-lg p-3">
          <ExclamationTriangleIcon className="h-5 w-5 mr-2" />
          Survey PDF and Zoning Document are required for A1 analysis
        </div>
      )}

      {!projectZoning && (
        <div className="flex items-center text-sm text-amber-600 bg-amber-50 border border-amber-200 rounded-lg p-3">
          <ExclamationTriangleIcon className="h-5 w-5 mr-2" />
          Project zoning classification is required for A1 analysis
        </div>
      )}

      {hasRequiredDocuments() && projectZoning && (
        <div className="flex items-center text-sm text-green-600 bg-green-50 border border-green-200 rounded-lg p-3">
          <CheckCircleIcon className="h-5 w-5 mr-2" />
          Ready for A1 analysis: {projectDocuments.length} documents, {projectZoning} zoning
        </div>
      )}

      {analysisStatus === 'completed' && (
        <div className="flex items-center text-sm text-green-600 bg-green-50 border border-green-200 rounded-lg p-3">
          <CheckCircleIcon className="h-5 w-5 mr-2" />
          A1-Zoning analysis completed successfully. Results are available below.
        </div>
      )}

      {analysisStatus === 'failed' && (
        <div className="flex items-center text-sm text-red-600 bg-red-50 border border-red-200 rounded-lg p-3">
          <ExclamationTriangleIcon className="h-5 w-5 mr-2" />
          Analysis failed. Please check your documents and try again.
        </div>
      )}

      {/* Analysis Info */}
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
        <h5 className="text-sm font-medium text-gray-900 mb-2">Enhanced A1-Zoning Analysis</h5>
        <div className="space-y-2">
          <div className="text-xs text-gray-600">
            <strong>Using stored project context:</strong>
          </div>
          <ul className="text-xs text-gray-600 space-y-1 ml-2">
            <li>• Zoning: {projectZoning || 'Not specified'}</li>
            <li>• Documents: {projectDocuments.length} stored files</li>
            <li>• Survey PDF: {projectDocuments.some(d => d.document_type === 'survey_pdf') ? '✓' : '✗'}</li>
            <li>• Zoning Document: {projectDocuments.some(d => d.document_type === 'zoning_document') ? '✓' : '✗'}</li>
          </ul>
          <div className="text-xs text-gray-600 pt-2">
            Analysis includes: Site constraints, buildable envelope, setback calculations, compliance warnings, and zoning-specific recommendations.
          </div>
        </div>
      </div>
    </div>
  )
}

export default A1AnalysisButton
