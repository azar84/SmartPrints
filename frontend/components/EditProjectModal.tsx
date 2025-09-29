import React, { useState, useEffect } from 'react'
import { useProject } from '@/contexts/ProjectContext'
import { XMarkIcon } from '@heroicons/react/24/outline'
import toast from 'react-hot-toast'
import { api, ProjectDetail } from '@/lib/api'

interface EditProjectModalProps {
  isOpen: boolean
  onClose: () => void
  project: ProjectDetail
  onUpdate?: (updatedProject: ProjectDetail) => void
}

const EditProjectModal: React.FC<EditProjectModalProps> = ({ 
  isOpen, 
  onClose, 
  project,
  onUpdate 
}) => {
  const [formData, setFormData] = useState({
    name: '',
    address: '',
    municipality: '',
    zoning: '',
    building_type: '',
    description: '',
  })
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [customZoning, setCustomZoning] = useState('')
  const [showCustomZoning, setShowCustomZoning] = useState(false)

  // Pre-populate form when project changes or modal opens
  useEffect(() => {
    if (project && isOpen) {
      // Check if the current zoning is one of the predefined options
      const predefinedZonings = ['A1', 'A2', 'R1', 'R2', 'R3', 'C1', 'C2', 'M1', 'M2']
      const isCustomZoning = project.zoning && !predefinedZonings.includes(project.zoning)
      
      setFormData({
        name: project.name || '',
        address: project.address || '',
        municipality: project.municipality || '',
        zoning: isCustomZoning ? '' : (project.zoning || ''),
        building_type: project.building_type || '',
        description: project.description || '',
      })
      
      if (isCustomZoning) {
        setCustomZoning(project.zoning || '')
        setShowCustomZoning(true)
      } else {
        setCustomZoning('')
        setShowCustomZoning(false)
      }
    }
  }, [project, isOpen])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsSubmitting(true)

    try {
      // Use custom zoning if provided, otherwise use selected zoning
      const finalZoning = showCustomZoning && customZoning ? customZoning : formData.zoning
      
      const updateData = {
        ...formData,
        zoning: finalZoning
      }
      
      console.log('Updating project with data:', updateData) // Debug log
      
      // Validate that we have zoning
      if (!finalZoning) {
        toast.error('Please select or enter a zoning classification')
        return
      }
      
      const updatedProject = await api.projects.update(project.id, updateData)
      if (updatedProject) {
        toast.success('Project updated successfully!')
        onUpdate?.(updatedProject as ProjectDetail)
        onClose()
      }
    } catch (error: any) {
      console.error('Error updating project:', error)
      toast.error(error.message || 'Failed to update project')
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    setFormData(prev => ({
      ...prev,
      [e.target.name]: e.target.value
    }))
  }

  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto">
      <div className="flex items-end justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0">
        <div className="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity" onClick={onClose} />
        
        <span className="hidden sm:inline-block sm:align-middle sm:h-screen">&#8203;</span>
        
        <div className="inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-lg sm:w-full">
          <form onSubmit={handleSubmit}>
            <div className="bg-white px-4 pt-5 pb-4 sm:p-6 sm:pb-4">
              <div className="sm:flex sm:items-start">
                <div className="mt-3 text-center sm:mt-0 sm:text-left w-full">
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-lg leading-6 font-medium text-gray-900">
                      Edit Project
                    </h3>
                    <button
                      type="button"
                      className="text-gray-400 hover:text-gray-600"
                      onClick={onClose}
                    >
                      <XMarkIcon className="h-6 w-6" />
                    </button>
                  </div>
                  
                  <div className="space-y-4">
                    <div>
                      <label htmlFor="name" className="block text-sm font-medium text-gray-700">
                        Project Name *
                      </label>
                      <input
                        type="text"
                        name="name"
                        id="name"
                        required
                        className="input mt-1"
                        placeholder="Enter project name"
                        value={formData.name}
                        onChange={handleChange}
                      />
                    </div>
                    
                    <div>
                      <label htmlFor="address" className="block text-sm font-medium text-gray-700">
                        Site Address *
                      </label>
                      <input
                        type="text"
                        name="address"
                        id="address"
                        required
                        className="input mt-1"
                        placeholder="Enter site address"
                        value={formData.address}
                        onChange={handleChange}
                      />
                    </div>
                    
                    <div>
                      <label htmlFor="municipality" className="block text-sm font-medium text-gray-700">
                        Municipality *
                      </label>
                      <input
                        type="text"
                        name="municipality"
                        id="municipality"
                        required
                        className="input mt-1"
                        placeholder="Enter municipality/jurisdiction"
                        value={formData.municipality}
                        onChange={handleChange}
                      />
                    </div>
                    
                    <div>
                      <label htmlFor="zoning" className="block text-sm font-medium text-gray-700">
                        Zoning Classification *
                      </label>
                      {!showCustomZoning ? (
                        <div className="mt-1">
                          <select
                            name="zoning"
                            id="zoning"
                            required={!showCustomZoning}
                            className="input"
                            value={formData.zoning}
                            onChange={handleChange}
                          >
                            <option value="">Select zoning classification</option>
                            <option value="A1">A1 - Single Family Residential</option>
                            <option value="A2">A2 - Two Family Residential</option>
                            <option value="R1">R1 - Low Density Residential</option>
                            <option value="R2">R2 - Medium Density Residential</option>
                            <option value="R3">R3 - Multi Family Residential</option>
                            <option value="C1">C1 - Local Commercial</option>
                            <option value="C2">C2 - General Commercial</option>
                            <option value="M1">M1 - Light Industrial</option>
                            <option value="M2">M2 - Heavy Industrial</option>
                          </select>
                          <button
                            type="button"
                            onClick={() => setShowCustomZoning(true)}
                            className="mt-2 text-sm text-primary-600 hover:text-primary-800"
                          >
                            + Add custom zoning classification
                          </button>
                          <p className="mt-1 text-xs text-amber-600">
                            Note: Custom zoning requires backend support (coming soon)
                          </p>
                        </div>
                      ) : (
                        <div className="mt-1">
                          <input
                            type="text"
                            placeholder="Enter custom zoning (e.g., PUD, MXD, etc.)"
                            value={customZoning}
                            onChange={(e) => setCustomZoning(e.target.value)}
                            className="input"
                            required
                            maxLength={10}
                          />
                          <button
                            type="button"
                            onClick={() => {
                              setShowCustomZoning(false)
                              setCustomZoning('')
                            }}
                            className="mt-2 text-sm text-gray-600 hover:text-gray-800"
                          >
                            ← Back to predefined options
                          </button>
                        </div>
                      )}
                      <p className="mt-1 text-xs text-gray-500">
                        {showCustomZoning 
                          ? 'Enter a custom zoning code specific to your municipality'
                          : 'Select the zoning classification or create a custom one for your property'
                        }
                      </p>
                    </div>
                    
                    <div>
                      <label htmlFor="building_type" className="block text-sm font-medium text-gray-700">
                        Building Type
                      </label>
                      <select
                        name="building_type"
                        id="building_type"
                        className="input mt-1"
                        value={formData.building_type}
                        onChange={handleChange}
                      >
                        <option value="">Select building type</option>
                        <option value="single_family">Single Family</option>
                        <option value="duplex">Duplex</option>
                        <option value="townhouse">Townhouse</option>
                        <option value="apartment">Apartment</option>
                        <option value="commercial">Commercial</option>
                        <option value="mixed_use">Mixed Use</option>
                      </select>
                    </div>
                    
                    <div>
                      <label htmlFor="description" className="block text-sm font-medium text-gray-700">
                        Description
                      </label>
                      <textarea
                        name="description"
                        id="description"
                        rows={3}
                        className="input mt-1"
                        placeholder="Enter project description"
                        value={formData.description}
                        onChange={handleChange}
                      />
                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <div className="bg-gray-50 px-4 py-3 sm:px-6 sm:flex sm:flex-row-reverse">
              <button
                type="submit"
                disabled={isSubmitting}
                className="btn-primary sm:ml-3 sm:w-auto"
              >
                {isSubmitting ? 'Updating...' : 'Update Project'}
              </button>
              <button
                type="button"
                className="btn-outline mt-3 sm:mt-0 sm:w-auto"
                onClick={onClose}
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}

export default EditProjectModal
