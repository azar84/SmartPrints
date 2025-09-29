import React, { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { 
  DocumentArrowUpIcon, 
  DocumentIcon, 
  XMarkIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface DocumentUploadProps {
  projectId: string
  onUploadComplete?: (documents: UploadedDocument[]) => void
  className?: string
}

interface UploadedDocument {
  id: string
  name: string
  type: string
  size: number
  url: string
  uploadedAt: string
}

interface FileWithPreview extends File {
  preview?: string
  id: string
}

const DocumentUpload: React.FC<DocumentUploadProps> = ({ 
  projectId, 
  onUploadComplete,
  className = '' 
}) => {
  const [uploadedFiles, setUploadedFiles] = useState<UploadedDocument[]>([])
  const [uploadingFiles, setUploadingFiles] = useState<Set<string>>(new Set())
  const [uploadProgress, setUploadProgress] = useState<Record<string, number>>({})

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const validFiles = acceptedFiles.filter(file => {
      // Only allow PDF files for now
      if (file.type !== 'application/pdf') {
        toast.error(`${file.name} is not a PDF file. Only PDF files are supported.`)
        return false
      }
      
      // Check file size (max 10MB)
      if (file.size > 10 * 1024 * 1024) {
        toast.error(`${file.name} is too large. Maximum file size is 10MB.`)
        return false
      }
      
      return true
    })

    if (validFiles.length === 0) return

    // Upload files one by one
    for (const file of validFiles) {
      await uploadFile(file)
    }
  }, [projectId])

  const uploadFile = async (file: File) => {
    const fileId = `${file.name}-${Date.now()}`
    setUploadingFiles(prev => new Set(prev).add(fileId))
    setUploadProgress(prev => ({ ...prev, [fileId]: 0 }))

    try {
      // Simulate progress for better UX
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => ({
          ...prev,
          [fileId]: Math.min(prev[fileId] + 10, 90)
        }))
      }, 200)

      // Upload file to backend
      const uploadedDoc = await api.files.upload(file, projectId, 'survey')
      
      clearInterval(progressInterval)
      setUploadProgress(prev => ({ ...prev, [fileId]: 100 }))

      // Add to uploaded files
      const newDocument: UploadedDocument = {
        id: uploadedDoc.id,
        name: file.name,
        type: file.type,
        size: file.size,
        url: uploadedDoc.url,
        uploadedAt: new Date().toISOString()
      }

      setUploadedFiles(prev => [...prev, newDocument])
      toast.success(`${file.name} uploaded successfully!`)

      // Notify parent component
      if (onUploadComplete) {
        onUploadComplete([...uploadedFiles, newDocument])
      }

    } catch (error: any) {
      console.error('Upload error:', error)
      toast.error(`Failed to upload ${file.name}: ${error.message || 'Unknown error'}`)
    } finally {
      setUploadingFiles(prev => {
        const newSet = new Set(prev)
        newSet.delete(fileId)
        return newSet
      })
      setUploadProgress(prev => {
        const newProgress = { ...prev }
        delete newProgress[fileId]
        return newProgress
      })
    }
  }

  const removeFile = async (documentId: string) => {
    try {
      // TODO: Implement file deletion API call
      // await api.files.delete(documentId)
      
      setUploadedFiles(prev => prev.filter(doc => doc.id !== documentId))
      toast.success('Document removed successfully!')
      
      if (onUploadComplete) {
        onUploadComplete(uploadedFiles.filter(doc => doc.id !== documentId))
      }
    } catch (error) {
      console.error('Delete error:', error)
      toast.error('Failed to remove document')
    }
  }

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf']
    },
    multiple: true,
    disabled: uploadingFiles.size > 0
  })

  return (
    <div className={`space-y-4 ${className}`}>
      {/* Upload Area */}
      <div
        {...getRootProps()}
        className={`
          border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors
          ${isDragActive 
            ? 'border-primary-400 bg-primary-50' 
            : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
          }
          ${uploadingFiles.size > 0 ? 'opacity-50 cursor-not-allowed' : ''}
        `}
      >
        <input {...getInputProps()} />
        <DocumentArrowUpIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
        <div className="text-lg font-medium text-gray-900 mb-2">
          {isDragActive ? 'Drop files here' : 'Upload Survey Documents'}
        </div>
        <p className="text-sm text-gray-500 mb-4">
          Drag and drop PDF files here, or click to select files
        </p>
        <div className="text-xs text-gray-400">
          Supported formats: PDF • Max file size: 10MB
        </div>
      </div>

      {/* Upload Progress */}
      {uploadingFiles.size > 0 && (
        <div className="space-y-2">
          <h4 className="text-sm font-medium text-gray-900">Uploading...</h4>
          {Array.from(uploadingFiles).map(fileId => (
            <div key={fileId} className="bg-gray-50 rounded-lg p-3">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-gray-700">{fileId.split('-')[0]}</span>
                <span className="text-xs text-gray-500">{uploadProgress[fileId]}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-primary-500 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${uploadProgress[fileId]}%` }}
                />
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Uploaded Files */}
      {uploadedFiles.length > 0 && (
        <div className="space-y-2">
          <h4 className="text-sm font-medium text-gray-900">Uploaded Documents</h4>
          <div className="space-y-2">
            {uploadedFiles.map((doc) => (
              <div key={doc.id} className="flex items-center justify-between bg-white border rounded-lg p-3">
                <div className="flex items-center space-x-3">
                  <DocumentIcon className="h-8 w-8 text-red-500" />
                  <div>
                    <div className="text-sm font-medium text-gray-900">{doc.name}</div>
                    <div className="text-xs text-gray-500">
                      {formatFileSize(doc.size)} • {new Date(doc.uploadedAt).toLocaleDateString()}
                    </div>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <CheckCircleIcon className="h-5 w-5 text-green-500" />
                  <button
                    onClick={() => removeFile(doc.id)}
                    className="p-1 text-gray-400 hover:text-red-500 transition-colors"
                    title="Remove document"
                  >
                    <XMarkIcon className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Instructions */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <h5 className="text-sm font-medium text-blue-900 mb-2">Document Requirements</h5>
        <ul className="text-xs text-blue-800 space-y-1">
          <li>• Survey PDFs should contain property boundaries and measurements</li>
          <li>• Zoning documents should include setback requirements and restrictions</li>
          <li>• All documents must be in PDF format</li>
          <li>• Maximum file size: 10MB per document</li>
        </ul>
      </div>
    </div>
  )
}

export default DocumentUpload
