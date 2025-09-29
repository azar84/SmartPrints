import React, { useState, useEffect } from 'react'
import { useRouter } from 'next/router'
import Layout from '@/components/Layout'
import { api, ProjectDetail } from '@/lib/api'
import { 
  ArrowLeftIcon, 
  ClockIcon, 
  CheckCircleIcon, 
  ExclamationTriangleIcon,
  DocumentTextIcon,
  PlayIcon,
  PauseIcon,
  StopIcon,
  PencilIcon,
  TrashIcon
} from '@heroicons/react/24/outline'
import WorkflowProgress from '@/components/WorkflowProgress'
import HITLCheckpoint from '@/components/HITLCheckpoint'
import DocumentUpload from '@/components/DocumentUpload'
import DocumentManager from '@/components/DocumentManager'
import A1AnalysisButton from '@/components/A1AnalysisButton'
import A1ResultsDisplay from '@/components/A1ResultsDisplay'
import EditProjectModal from '@/components/EditProjectModal'
import toast from 'react-hot-toast'

const ProjectDetailPage: React.FC = () => {
  const router = useRouter()
  const { id } = router.query
  const [project, setProject] = useState<ProjectDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [uploadedDocuments, setUploadedDocuments] = useState<any[]>([])
  const [a1Results, setA1Results] = useState<any>(null)
  const [isAnalysisRunning, setIsAnalysisRunning] = useState(false)
  const [isEditModalOpen, setIsEditModalOpen] = useState(false)
  const [isDeleteModalOpen, setIsDeleteModalOpen] = useState(false)
  const [isDeleting, setIsDeleting] = useState(false)
  const [documentRefreshTrigger, setDocumentRefreshTrigger] = useState(0)

  useEffect(() => {
    if (id && typeof id === 'string') {
      fetchProject(id)
    }
  }, [id])

  const fetchProject = async (projectId: string) => {
    try {
      setLoading(true)
      const projectData = await api.projects.get(projectId)
      setProject(projectData)
    } catch (err) {
      setError('Failed to load project details')
      console.error('Error fetching project:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleDocumentUpload = (documents: any[]) => {
    setUploadedDocuments(documents)
  }

  const handleAnalysisStart = () => {
    setIsAnalysisRunning(true)
  }

  const handleAnalysisComplete = (results: any) => {
    setA1Results(results)
    setIsAnalysisRunning(false)
  }

  const handleProjectUpdate = (updatedProject: ProjectDetail) => {
    setProject(updatedProject)
  }

  const handleDeleteProject = async () => {
    if (!project) return
    
    setIsDeleting(true)
    try {
      await api.projects.delete(project.id)
      toast.success('Project deleted successfully!')
      router.push('/')
    } catch (error: any) {
      console.error('Error deleting project:', error)
      toast.error(error.message || 'Failed to delete project')
    } finally {
      setIsDeleting(false)
      setIsDeleteModalOpen(false)
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircleIcon className="h-6 w-6 text-green-500" />
      case 'processing':
        return <ClockIcon className="h-6 w-6 text-primary-500" />
      case 'failed':
        return <ExclamationTriangleIcon className="h-6 w-6 text-red-500" />
      default:
        return <DocumentTextIcon className="h-6 w-6 text-gray-500" />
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

  if (loading) {
    return (
      <Layout>
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="h-64 bg-gray-200 rounded"></div>
        </div>
      </Layout>
    )
  }

  if (error || !project) {
    return (
      <Layout>
        <div className="text-center py-12">
          <ExclamationTriangleIcon className="h-12 w-12 text-red-500 mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-gray-900 mb-2">Project Not Found</h2>
          <p className="text-gray-500 mb-6">{error || 'The requested project could not be found.'}</p>
          <button
            onClick={() => router.push('/')}
            className="btn-primary"
          >
            <ArrowLeftIcon className="h-4 w-4 mr-2" />
            Back to Dashboard
          </button>
        </div>
      </Layout>
    )
  }

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="flex items-center">
            <button
              onClick={() => router.push('/')}
              className="mr-4 p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
            >
              <ArrowLeftIcon className="h-5 w-5" />
            </button>
            <div>
              <h1 className="text-2xl font-bold text-gray-900">{project.name}</h1>
              <p className="text-gray-600">{project.address}</p>
            </div>
          </div>
          <div className="flex items-center space-x-3">
            <span className={`px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(project.status)}`}>
              {getStatusIcon(project.status)}
              <span className="ml-2">{getStatusText(project.status)}</span>
            </span>
            <button 
              onClick={() => setIsEditModalOpen(true)}
              className="btn-outline"
            >
              <PencilIcon className="h-4 w-4 mr-2" />
              Edit
            </button>
            <button 
              onClick={() => setIsDeleteModalOpen(true)}
              className="btn-outline text-red-600 border-red-300 hover:bg-red-50"
            >
              <TrashIcon className="h-4 w-4 mr-2" />
              Delete
            </button>
            {project.status === 'processing' && (
              <button className="btn-outline">
                <PauseIcon className="h-4 w-4 mr-2" />
                Pause
              </button>
            )}
          </div>
        </div>

        {/* Project Info */}
        <div className="bg-white rounded-lg border shadow-sm">
          <div className="px-6 py-4 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900">Project Information</h2>
          </div>
          <div className="p-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-2">Description</h3>
                <p className="text-gray-900">{'No description provided'}</p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-2">Municipality</h3>
                <p className="text-gray-900">{project.municipality || 'Not specified'}</p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-2">Zoning Classification</h3>
                <p className="text-gray-900">
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-primary-100 text-primary-800">
                    {project.zoning || 'Not specified'}
                  </span>
                </p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-2">Created</h3>
                <p className="text-gray-900">{new Date(project.created_at).toLocaleDateString()}</p>
              </div>
              <div>
                <h3 className="text-sm font-medium text-gray-500 mb-2">Last Updated</h3>
                <p className="text-gray-900">{new Date(project.updated_at).toLocaleDateString()}</p>
              </div>
            </div>
          </div>
        </div>

        {/* Workflow Progress - Temporarily disabled due to type mismatch */}
        {/* {project.workflow_state && (
          <div className="bg-white rounded-lg border shadow-sm">
            <div className="px-6 py-4 border-b border-gray-200">
              <h2 className="text-lg font-semibold text-gray-900">Workflow Progress</h2>
            </div>
            <div className="p-6">
              <WorkflowProgress workflow={{
                workflow_id: project.workflow_id || 'unknown',
                status: project.workflow_state.status,
                current_agent: project.workflow_state.current_step,
                progress: project.workflow_state.progress,
                steps: project.workflow_state.completed_agents.map(agent => ({
                  agent,
                  status: 'completed',
                  completed_at: new Date().toISOString()
                })).concat(
                  project.workflow_state.failed_agents.map(agent => ({
                    agent,
                    status: 'failed'
                  }))
                )
              }} />
            </div>
          </div>
        )}

        {/* HITL Checkpoints */}
        {project.hitl_checkpoints && project.hitl_checkpoints.length > 0 && (
          <div className="bg-white rounded-lg border shadow-sm">
            <div className="px-6 py-4 border-b border-gray-200">
              <h2 className="text-lg font-semibold text-gray-900">Human-in-the-Loop Checkpoints</h2>
              <p className="mt-1 text-sm text-gray-500">Review and approve agent decisions</p>
            </div>
            <div className="p-6">
              <div className="space-y-4">
                {project.hitl_checkpoints.map((checkpoint, index) => (
                  <HITLCheckpoint
                    key={index}
                    checkpoint={checkpoint}
                    projectId={project.id}
                  />
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Document Management */}
        <div className="bg-white rounded-lg border shadow-sm">
          <div className="px-6 py-4 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900">Document Management</h2>
            <p className="mt-1 text-sm text-gray-500">Manage project documents for analysis and compliance review</p>
          </div>
          <div className="p-6">
            <DocumentManager
              projectId={project.id}
              onDocumentChange={() => setDocumentRefreshTrigger(prev => prev + 1)}
            />
          </div>
        </div>

        {/* A1 Analysis */}
        <div className="bg-white rounded-lg border shadow-sm">
          <div className="px-6 py-4 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900">A1-Zoning Analysis</h2>
            <p className="mt-1 text-sm text-gray-500">Run comprehensive zoning analysis on uploaded documents</p>
          </div>
          <div className="p-6">
            <A1AnalysisButton
              projectId={project.id}
              projectZoning={project.zoning}
              onAnalysisStart={handleAnalysisStart}
              onAnalysisComplete={handleAnalysisComplete}
              refreshTrigger={documentRefreshTrigger}
            />
          </div>
        </div>

        {/* A1 Results */}
        {a1Results && (
          <A1ResultsDisplay
            results={a1Results}
          />
        )}

        {/* Project Results - Temporarily disabled due to type mismatch
        {project.artifacts && Object.keys(project.artifacts).length > 0 && (
          <div className="bg-white rounded-lg border shadow-sm">
            <div className="px-6 py-4 border-b border-gray-200">
              <h2 className="text-lg font-semibold text-gray-900">Project Results</h2>
            </div>
            <div className="p-6">
              <div className="bg-gray-50 rounded-lg p-4">
                <pre className="text-sm text-gray-700 whitespace-pre-wrap">
                  {JSON.stringify(project.artifacts, null, 2)}
                </pre>
              </div>
            </div>
          </div>
        )}
        */}
      </div>

      {/* Edit Project Modal */}
      <EditProjectModal
        isOpen={isEditModalOpen}
        onClose={() => setIsEditModalOpen(false)}
        project={project}
        onUpdate={handleProjectUpdate}
      />

      {/* Delete Confirmation Modal */}
      {isDeleteModalOpen && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="flex items-end justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0">
            <div className="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity" onClick={() => setIsDeleteModalOpen(false)} />
            
            <span className="hidden sm:inline-block sm:align-middle sm:h-screen">&#8203;</span>
            
            <div className="inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-lg sm:w-full">
              <div className="bg-white px-4 pt-5 pb-4 sm:p-6 sm:pb-4">
                <div className="sm:flex sm:items-start">
                  <div className="mx-auto flex-shrink-0 flex items-center justify-center h-12 w-12 rounded-full bg-red-100 sm:mx-0 sm:h-10 sm:w-10">
                    <ExclamationTriangleIcon className="h-6 w-6 text-red-600" />
                  </div>
                  <div className="mt-3 text-center sm:mt-0 sm:ml-4 sm:text-left">
                    <h3 className="text-lg leading-6 font-medium text-gray-900">
                      Delete Project
                    </h3>
                    <div className="mt-2">
                      <p className="text-sm text-gray-500">
                        Are you sure you want to delete <strong>{project?.name}</strong>? This action cannot be undone and will permanently remove the project and all associated data.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
              <div className="bg-gray-50 px-4 py-3 sm:px-6 sm:flex sm:flex-row-reverse">
                <button
                  type="button"
                  onClick={handleDeleteProject}
                  disabled={isDeleting}
                  className="w-full inline-flex justify-center rounded-md border border-transparent shadow-sm px-4 py-2 bg-red-600 text-base font-medium text-white hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 sm:ml-3 sm:w-auto sm:text-sm disabled:opacity-50"
                >
                  {isDeleting ? 'Deleting...' : 'Delete Project'}
                </button>
                <button
                  type="button"
                  onClick={() => setIsDeleteModalOpen(false)}
                  className="mt-3 w-full inline-flex justify-center rounded-md border border-gray-300 shadow-sm px-4 py-2 bg-white text-base font-medium text-gray-700 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 sm:mt-0 sm:ml-3 sm:w-auto sm:text-sm"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </Layout>
  )
}

export default ProjectDetailPage