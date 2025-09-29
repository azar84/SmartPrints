import React, { useState, useEffect } from 'react'
import { 
  DocumentArrowUpIcon,
  DocumentIcon, 
  XMarkIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon,
  PlusIcon,
  TrashIcon,
  ArrowUpTrayIcon,
  EyeIcon
} from '@heroicons/react/24/outline'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface DocumentManagerProps {
  projectId: string
  className?: string
  onDocumentChange?: () => void
}

interface ProjectDocument {
  document_id: string
  project_id?: string
  document_type: DocumentType
  filename: string
  file_size: number
  uploaded_at: string
  file_type?: string
  file_path?: string
}

type DocumentType = 'survey_pdf' | 'zoning_document' | 'site_plan' | 'elevation' | 'other'

const DOCUMENT_TYPE_LABELS: Record<DocumentType, string> = {
  survey_pdf: 'Survey PDF',
  zoning_document: 'Zoning Document', 
  site_plan: 'Site Plan',
  elevation: 'Elevation Drawing',
  other: 'Other Document'
}

const DOCUMENT_TYPE_DESCRIPTIONS: Record<DocumentType, string> = {
  survey_pdf: 'Property survey with boundaries and measurements',
  zoning_document: 'Zoning bylaws and restrictions for the area',
  site_plan: 'Site layout and building placement plan',
  elevation: 'Building elevation drawings and specifications',
  other: 'Additional project-related documents'
}

const DocumentManager: React.FC<DocumentManagerProps> = ({ projectId, className = '', onDocumentChange }) => {
  const [documents, setDocuments] = useState<ProjectDocument[]>([])
  const [loading, setLoading] = useState(true)
  const [showUploadForm, setShowUploadForm] = useState(false)
  const [uploadFile, setUploadFile] = useState<File | null>(null)
  const [selectedType, setSelectedType] = useState<DocumentType>('survey_pdf')
  const [uploading, setUploading] = useState(false)
  const [viewingDocument, setViewingDocument] = useState<ProjectDocument | null>(null)

  useEffect(() => {
    loadDocuments()
  }, [projectId])

  const loadDocuments = async () => {
    try {
      setLoading(true)
      const response = await api.documents.list(projectId)
      setDocuments(response.documents || [])
    } catch (error) {
      console.error('Failed to load documents:', error)
      toast.error('Failed to load documents')
    } finally {
      setLoading(false)
    }
  }

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    // Validate file
    if (file.type !== 'application/pdf') {
      toast.error('Only PDF files are supported')
      return
    }

    if (file.size > 10 * 1024 * 1024) {
      toast.error('File size must be less than 10MB')
      return
    }

    setUploadFile(file)
  }

  const uploadDocument = async () => {
    if (!uploadFile) return

    setUploading(true)
    try {
      const uploadedDoc = await api.files.upload(uploadFile, projectId, selectedType)
      
      // Reload documents to get the updated list from backend
      await loadDocuments()
      
      setShowUploadForm(false)
      setUploadFile(null)
      
      // Notify parent component about document change
      if (onDocumentChange) {
        onDocumentChange()
      }
      
      toast.success(`${uploadFile.name} uploaded successfully!`)
      
    } catch (error: any) {
      console.error('Upload error:', error)
      toast.error(`Failed to upload document: ${error.message || 'Unknown error'}`)
    } finally {
      setUploading(false)
    }
  }

  const deleteDocument = async (docId: string) => {
    try {
      await api.documents.delete(projectId, docId)
      
      // Reload documents to get the updated list from backend
      await loadDocuments()
      
      // Notify parent component about document change
      if (onDocumentChange) {
        onDocumentChange()
      }
      
      toast.success('Document deleted successfully!')
      
    } catch (error) {
      console.error('Delete error:', error)
      toast.error('Failed to delete document')
    }
  }

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const getTypeColor = (type: DocumentType) => {
    const colors = {
      survey_pdf: 'bg-blue-100 text-blue-800',
      zoning_document: 'bg-purple-100 text-purple-800',
      site_plan: 'bg-green-100 text-green-800',
      elevation: 'bg-yellow-100 text-yellow-800',
      other: 'bg-gray-100 text-gray-800'
    }
    return colors[type]
  }

  if (loading) {
    return (
      <div className={`animate-pulse ${className}`}>
        <div className="space-y-3">
          <div className="h-4 bg-gray-200 rounded w-1/4"></div>
          <div className="h-20 bg-gray-200 rounded"></div>
        </div>
      </div>
    )
  }

  return (
    <div className={`space-y-4 ${className}`}>
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h4 className="text-lg font-medium text-gray-900">Project Documents</h4>
          <p className="text-sm text-gray-500">
            {documents.length} document{documents.length !== 1 ? 's' : ''} stored
          </p>
        </div>
        <button
          onClick={() => setShowUploadForm(true)}
          className="btn-primary flex items-center"
        >
          <PlusIcon className="h-4 w-4 mr-2" />
          Add Document
        </button>
      </div>

      {/* Upload Form */}
      {showUploadForm && (
        <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
          <div className="flex items-center justify-between mb-4">
            <h5 className="text-sm font-medium text-gray-900">Upload New Document</h5>
            <button
              onClick={() => {
                setShowUploadForm(false)
                setUploadFile(null)
              }}
              className="text-gray-400 hover:text-gray-600"
            >
              <XMarkIcon className="h-4 w-4" />
            </button>
          </div>

          <div className="space-y-4">
            {/* Document Type Selection */}
            <div>
              <label htmlFor="documentType" className="block text-sm font-medium text-gray-700 mb-2">
                Document Type
              </label>
              <select
                id="documentType"
                value={selectedType}
                onChange={(e) => setSelectedType(e.target.value as DocumentType)}
                className="input w-full"
              >
                {Object.entries(DOCUMENT_TYPE_LABELS).map(([value, label]) => (
                  <option key={value} value={value}>
                    {label}
                  </option>
                ))}
              </select>
              <p className="mt-1 text-xs text-gray-500">
                {DOCUMENT_TYPE_DESCRIPTIONS[selectedType]}
              </p>
            </div>

            {/* File Selection */}
            <div>
              <label htmlFor="documentFile" className="block text-sm font-medium text-gray-700 mb-2">
                Select PDF File
              </label>
              <input
                type="file"
                id="documentFile"
                accept=".pdf,application/pdf"
                onChange={handleFileSelect}
                className="input w-full"
              />
              {uploadFile && (
                <div className="mt-2 text-sm text-gray-600">
                  Selected: {uploadFile.name} ({formatFileSize(uploadFile.size)})
                </div>
              )}
            </div>

            {/* Upload Button */}
            <div className="flex justify-end space-x-3">
              <button
                onClick={() => {
                  setShowUploadForm(false)
                  setUploadFile(null)
                }}
                className="btn-outline"
              >
                Cancel
              </button>
              <button
                onClick={uploadDocument}
                disabled={!uploadFile || uploading}
                className="btn-primary flex items-center"
              >
                {uploading ? (
                  <>
                    <ArrowUpTrayIcon className="h-4 w-4 mr-2 animate-spin" />
                    Uploading...
                  </>
                ) : (
                  <>
                    <ArrowUpTrayIcon className="h-4 w-4 mr-2" />
                    Upload Document
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Document List */}
      {documents.length > 0 ? (
        <div className="space-y-3">
          {documents.map((doc) => (
            <div key={doc.document_id} className="bg-white border border-gray-200 rounded-lg p-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <DocumentIcon className="h-8 w-8 text-red-500" />
                  <div>
                    <div className="flex items-center space-x-2">
                      <h6 className="text-sm font-medium text-gray-900">{doc.filename}</h6>
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getTypeColor(doc.document_type)}`}>
                        {DOCUMENT_TYPE_LABELS[doc.document_type]}
                      </span>
                    </div>
                    <div className="text-xs text-gray-500 mt-1">
                      {formatFileSize(doc.file_size)} • Uploaded {new Date(doc.uploaded_at).toLocaleDateString()}
                    </div>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <CheckCircleIcon className="h-5 w-5 text-green-500" />
                  <button
                    onClick={() => setViewingDocument(doc)}
                    className="p-1 text-gray-400 hover:text-blue-500 transition-colors"
                    title="View document"
                  >
                    <EyeIcon className="h-4 w-4" />
                  </button>
                  <button
                    onClick={() => deleteDocument(doc.document_id)}
                    className="p-1 text-gray-400 hover:text-red-500 transition-colors"
                    title="Delete document"
                  >
                    <TrashIcon className="h-4 w-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-8">
          <DocumentArrowUpIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h5 className="text-sm font-medium text-gray-900 mb-1">No documents uploaded</h5>
          <p className="text-sm text-gray-500 mb-4">
            Upload survey PDFs, zoning documents, and other project files
          </p>
          <button
            onClick={() => setShowUploadForm(true)}
            className="btn-primary"
          >
            Upload First Document
          </button>
        </div>
      )}

      {/* Requirements Info */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h6 className="text-sm font-medium text-blue-900 mb-2">Document Requirements for A1 Analysis</h6>
        <ul className="text-xs text-blue-800 space-y-1">
          <li>• <strong>Survey PDF:</strong> Property boundaries with accurate measurements</li>
          <li>• <strong>Zoning Document:</strong> Current zoning bylaws and restrictions</li>
          <li>• <strong>Site Plan:</strong> Proposed building placement (if available)</li>
          <li>• All documents must be in PDF format (max 10MB each)</li>
        </ul>
      </div>

      {/* Document Viewer Modal */}
      {viewingDocument && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full mx-4 max-h-[90vh] overflow-hidden">
            {/* Modal Header */}
            <div className="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold text-gray-900">Document Viewer</h3>
                <p className="text-sm text-gray-500">{viewingDocument.filename}</p>
              </div>
              <button
                onClick={() => setViewingDocument(null)}
                className="text-gray-400 hover:text-gray-600"
              >
                <XMarkIcon className="h-6 w-6" />
              </button>
            </div>

            {/* Modal Content */}
            <div className="p-6">
              {/* Document Info */}
              <div className="mb-4 p-4 bg-gray-50 rounded-lg">
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="font-medium text-gray-700">Document Type:</span>
                    <span className={`ml-2 px-2 py-1 rounded-full text-xs font-medium ${getTypeColor(viewingDocument.document_type)}`}>
                      {DOCUMENT_TYPE_LABELS[viewingDocument.document_type]}
                    </span>
                  </div>
                  <div>
                    <span className="font-medium text-gray-700">File Size:</span>
                    <span className="ml-2 text-gray-600">{formatFileSize(viewingDocument.file_size)}</span>
                  </div>
                  <div>
                    <span className="font-medium text-gray-700">Upload Date:</span>
                    <span className="ml-2 text-gray-600">{new Date(viewingDocument.uploaded_at).toLocaleDateString()}</span>
                  </div>
                  <div>
                    <span className="font-medium text-gray-700">File Type:</span>
                    <span className="ml-2 text-gray-600">
                      {viewingDocument.filename && viewingDocument.filename.includes('.') 
                        ? viewingDocument.filename.split('.').pop()?.toUpperCase()
                        : 'Unknown'
                      }
                    </span>
                  </div>
                </div>
              </div>

              {/* PDF Viewer */}
              <div className="border border-gray-200 rounded-lg overflow-hidden">
                <div className="bg-gray-100 px-4 py-2 border-b border-gray-200">
                  <h4 className="text-sm font-medium text-gray-700">PDF Preview</h4>
                </div>
                <div className="h-96 bg-gray-50 flex items-center justify-center">
                  {viewingDocument.filename && viewingDocument.filename.toLowerCase().endsWith('.pdf') ? (
                    <div className="text-center">
                      <DocumentIcon className="h-16 w-16 text-gray-400 mx-auto mb-2" />
                      <h4 className="text-lg font-medium text-gray-900 mb-2">Document Available</h4>
                      <p className="text-gray-600 mb-2">PDF is stored securely on the server</p>
                      <p className="text-sm text-gray-500 mb-4">
                        File: {viewingDocument.filename}<br/>
                        Size: {formatFileSize(viewingDocument.file_size)}<br/>
                        Type: {viewingDocument.filename && viewingDocument.filename.toLowerCase().includes('.pdf') ? 'PDF Document' : 'Unknown'}
                      </p>
                      <button
                        onClick={async () => {
                          try {
                            const blob = await api.documents.download(projectId, viewingDocument.document_id)
                            
                            if (blob.size === 0) {
                              toast.error('Downloaded file is empty')
                              return
                            }
                            
                            const url = window.URL.createObjectURL(blob)
                            const link = document.createElement('a')
                            link.href = url
                            link.download = viewingDocument.filename
                            link.style.display = 'none'
                            document.body.appendChild(link)
                            link.click()
                            document.body.removeChild(link)
                            window.URL.revokeObjectURL(url)
                            toast.success('Document downloaded successfully')
                          } catch (error: any) {
                            console.error('Download error:', error)
                            toast.error(`Failed to download document: ${error.response?.status || error.message}`)
                          }
                        }}
                        className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors"
                      >
                        Download PDF
                      </button>
                    </div>
                  ) : (
                    <div className="text-center">
                      <ExclamationTriangleIcon className="h-16 w-16 text-yellow-400 mx-auto mb-2" />
                      <p className="text-gray-600">Preview not available for this file type</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Actions */}
              <div className="mt-4 flex justify-end space-x-3">
                <button
                  onClick={async () => {
                    try {
                      const blob = await api.documents.download(projectId, viewingDocument.document_id)
                      
                      if (blob.size === 0) {
                        toast.error('Downloaded file is empty')
                        return
                      }
                      
                      const url = window.URL.createObjectURL(blob)
                      const link = document.createElement('a')
                      link.href = url
                      link.download = viewingDocument.filename
                      link.style.display = 'none'
                      document.body.appendChild(link)
                      link.click()
                      document.body.removeChild(link)
                      window.URL.revokeObjectURL(url)
                      toast.success('Document downloaded successfully')
                    } catch (error: any) {
                      console.error('Download error:', error)
                      toast.error(`Failed to download document: ${error.response?.status || error.message}`)
                    }
                  }}
                  className="px-4 py-2 border border-gray-300 rounded-md text-gray-700 hover:bg-gray-50 transition-colors"
                >
                  Download
                </button>
                <button
                  onClick={() => setViewingDocument(null)}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default DocumentManager
