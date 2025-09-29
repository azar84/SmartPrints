import React, { useState } from 'react'
import { 
  DocumentArrowDownIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  InformationCircleIcon,
  MapIcon,
  ScaleIcon,
  HomeIcon
} from '@heroicons/react/24/outline'
import CADViewer from './CADViewer'

interface A1ResultsProps {
  results: A1ZoningResults
  className?: string
}

interface A1ZoningResults {
  site_constraints: {
    setbacks: {
      front: number
      rear: number
      side: number
      corner: number
    }
    height_restrictions: {
      max_height: number
      stories: number
    }
    coverage_limits: {
      max_coverage: number
      current_coverage: number
    }
    parking_requirements: {
      required_spaces: number
      provided_spaces: number
    }
  }
  buildable_envelope: {
    area: number
    perimeter: number
    coordinates: Array<[number, number]>
  }
  compliance_warnings: Array<{
    type: 'warning' | 'error' | 'info'
    message: string
    severity: 'low' | 'medium' | 'high'
  }>
  recommendations: Array<{
    category: string
    suggestion: string
    impact: 'low' | 'medium' | 'high'
  }>
  metadata: {
    analysis_date: string
    zoning_district: string
    property_address: string
    lot_size: number
  }
}

const A1ResultsDisplay: React.FC<A1ResultsProps> = ({ results, className = '' }) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'constraints' | 'envelope' | 'warnings'>('overview')
  const [showCAD, setShowCAD] = useState(false)

  // Early return if results are not properly formatted
  if (!results) {
    return (
      <div className={`bg-white rounded-lg border shadow-sm p-6 ${className}`}>
        <div className="text-center">
          <h2 className="text-lg font-semibold text-gray-900 mb-2">A1-Zoning Analysis Results</h2>
          <p className="text-gray-500">No results available</p>
        </div>
      </div>
    )
  }

  const getWarningIcon = (type: string) => {
    switch (type) {
      case 'warning':
        return <ExclamationTriangleIcon className="h-5 w-5 text-amber-500" />
      case 'error':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-500" />
      case 'info':
        return <InformationCircleIcon className="h-5 w-5 text-blue-500" />
      default:
        return <InformationCircleIcon className="h-5 w-5 text-gray-500" />
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'high':
        return 'bg-red-100 text-red-800 border-red-200'
      case 'medium':
        return 'bg-amber-100 text-amber-800 border-amber-200'
      case 'low':
        return 'bg-blue-100 text-blue-800 border-blue-200'
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200'
    }
  }

  const downloadResults = () => {
    const dataStr = JSON.stringify(results, null, 2)
    const dataBlob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    const propertyAddress = results.metadata?.property_address || 'property'
    link.download = `a1-zoning-results-${propertyAddress.replace(/\s+/g, '-')}.json`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  }

  const tabs = [
    { id: 'overview', label: 'Overview', icon: HomeIcon },
    { id: 'constraints', label: 'Constraints', icon: ScaleIcon },
    { id: 'envelope', label: 'Buildable Envelope', icon: MapIcon },
    { id: 'warnings', label: 'Warnings', icon: ExclamationTriangleIcon }
  ]

  return (
    <div className={`bg-white rounded-lg border shadow-sm ${className}`}>
      {/* Header */}
      <div className="px-6 py-4 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-900">A1-Zoning Analysis Results</h2>
            <p className="text-sm text-gray-500 mt-1">
              {results.metadata?.property_address || 'Property Address'} • {results.metadata?.zoning_district || 'Zoning District'}
            </p>
          </div>
          <div className="flex items-center space-x-3">
            <button
              onClick={() => setShowCAD(!showCAD)}
              className="btn-outline flex items-center"
            >
              <MapIcon className="h-4 w-4 mr-2" />
              {showCAD ? 'Hide' : 'Show'} Visualization
            </button>
            <button
              onClick={downloadResults}
              className="btn-outline flex items-center"
            >
              <DocumentArrowDownIcon className="h-4 w-4 mr-2" />
              Download Results
            </button>
          </div>
        </div>
      </div>

      {/* CAD Visualization */}
      {showCAD && (
        <div className="px-6 py-4 border-b border-gray-200">
          <div className="h-96">
            <CADViewer 
              modelData={{
                elements: [{
                  id: 'buildable-envelope',
                  type: 'building' as const,
                  geometry: {
                    points: results.buildable_envelope?.coordinates || [[0, 0], [100, 0], [100, 100], [0, 100]],
                    height: 1
                  },
                  properties: {
                    name: 'Buildable Envelope',
                    area: results.buildable_envelope?.area || 0
                  }
                }],
                layers: [
                  {
                    id: 'envelope',
                    name: 'Buildable Envelope',
                    visible: true,
                    locked: false,
                    color: '#5243E9',
                    elements: ['buildable-envelope']
                  }
                ],
                annotations: [],
                metadata: {
                  name: 'A1-Zoning Buildable Envelope',
                  scale: 100,
                  units: 'feet' as const,
                  bounds: {
                    min: [0, 0, 0] as [number, number, number],
                    max: [100, 100, 20] as [number, number, number]
                  }
                }
              }}
              onSelectionChange={() => {}}
            />
          </div>
        </div>
      )}

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="flex space-x-8 px-6">
          {tabs.map((tab) => {
            const Icon = tab.icon
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`
                  flex items-center py-4 px-1 border-b-2 font-medium text-sm transition-colors
                  ${activeTab === tab.id
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }
                `}
              >
                <Icon className="h-4 w-4 mr-2" />
                {tab.label}
              </button>
            )
          })}
        </nav>
      </div>

      {/* Tab Content */}
      <div className="p-6">
        {activeTab === 'overview' && (
          <div className="space-y-6">
            {/* Key Metrics */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="text-sm font-medium text-gray-500">Buildable Area</div>
                <div className="text-2xl font-bold text-gray-900">
                  {results.buildable_envelope?.area?.toLocaleString() || 'N/A'} sq ft
                </div>
              </div>
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="text-sm font-medium text-gray-500">Lot Coverage</div>
                <div className="text-2xl font-bold text-gray-900">
                  {results.site_constraints?.coverage_limits?.current_coverage || 'N/A'}%
                </div>
              </div>
              <div className="bg-gray-50 rounded-lg p-4">
                <div className="text-sm font-medium text-gray-500">Max Height</div>
                <div className="text-2xl font-bold text-gray-900">
                  {results.site_constraints?.height_restrictions?.max_height || 'N/A'} ft
                </div>
              </div>
            </div>

            {/* Quick Summary */}
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <h4 className="text-sm font-medium text-blue-900 mb-2">Analysis Summary</h4>
              <p className="text-sm text-blue-800">
                Property analyzed for {results.metadata?.zoning_district || 'zoning'} compliance. 
                Buildable envelope calculated based on setback requirements and height restrictions.
                {results.compliance_warnings && results.compliance_warnings.length > 0 && (
                  <span className="font-medium"> {results.compliance_warnings.length} compliance issues identified.</span>
                )}
              </p>
            </div>
          </div>
        )}

        {activeTab === 'constraints' && (
          <div className="space-y-6">
            {/* Setbacks */}
            <div>
              <h4 className="text-lg font-medium text-gray-900 mb-4">Setback Requirements</h4>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="bg-gray-50 rounded-lg p-4 text-center">
                  <div className="text-sm text-gray-500">Front</div>
                  <div className="text-xl font-bold text-gray-900">{results.site_constraints?.setbacks?.front || 'N/A'} ft</div>
                </div>
                <div className="bg-gray-50 rounded-lg p-4 text-center">
                  <div className="text-sm text-gray-500">Rear</div>
                  <div className="text-xl font-bold text-gray-900">{results.site_constraints?.setbacks?.rear || 'N/A'} ft</div>
                </div>
                <div className="bg-gray-50 rounded-lg p-4 text-center">
                  <div className="text-sm text-gray-500">Side</div>
                  <div className="text-xl font-bold text-gray-900">{results.site_constraints?.setbacks?.side || 'N/A'} ft</div>
                </div>
                <div className="bg-gray-50 rounded-lg p-4 text-center">
                  <div className="text-sm text-gray-500">Corner</div>
                  <div className="text-xl font-bold text-gray-900">{results.site_constraints?.setbacks?.corner || 'N/A'} ft</div>
                </div>
              </div>
            </div>

            {/* Height & Coverage */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h4 className="text-lg font-medium text-gray-900 mb-4">Height Restrictions</h4>
                <div className="space-y-3">
                  <div className="flex justify-between items-center py-2 border-b border-gray-200">
                    <span className="text-sm text-gray-600">Maximum Height</span>
                    <span className="font-medium">{results.site_constraints?.height_restrictions?.max_height || 'N/A'} ft</span>
                  </div>
                  <div className="flex justify-between items-center py-2 border-b border-gray-200">
                    <span className="text-sm text-gray-600">Maximum Stories</span>
                    <span className="font-medium">{results.site_constraints?.height_restrictions?.stories || 'N/A'}</span>
                  </div>
                </div>
              </div>
              <div>
                <h4 className="text-lg font-medium text-gray-900 mb-4">Coverage Limits</h4>
                <div className="space-y-3">
                  <div className="flex justify-between items-center py-2 border-b border-gray-200">
                    <span className="text-sm text-gray-600">Maximum Coverage</span>
                    <span className="font-medium">{results.site_constraints?.coverage_limits?.max_coverage || 'N/A'}%</span>
                  </div>
                  <div className="flex justify-between items-center py-2 border-b border-gray-200">
                    <span className="text-sm text-gray-600">Current Coverage</span>
                    <span className="font-medium">{results.site_constraints?.coverage_limits?.current_coverage || 'N/A'}%</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'envelope' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <h4 className="text-lg font-medium text-gray-900 mb-4">Buildable Envelope Details</h4>
                <div className="space-y-3">
                  <div className="flex justify-between items-center py-2 border-b border-gray-200">
                    <span className="text-sm text-gray-600">Total Area</span>
                    <span className="font-medium">{results.buildable_envelope?.area?.toLocaleString() || 'N/A'} sq ft</span>
                  </div>
                  <div className="flex justify-between items-center py-2 border-b border-gray-200">
                    <span className="text-sm text-gray-600">Perimeter</span>
                    <span className="font-medium">{results.buildable_envelope?.perimeter?.toFixed(1) || 'N/A'} ft</span>
                  </div>
                  <div className="flex justify-between items-center py-2 border-b border-gray-200">
                    <span className="text-sm text-gray-600">Coordinate Points</span>
                    <span className="font-medium">{results.buildable_envelope?.coordinates?.length || 'N/A'}</span>
                  </div>
                </div>
              </div>
              <div>
                <h4 className="text-lg font-medium text-gray-900 mb-4">Envelope Coordinates</h4>
                <div className="bg-gray-50 rounded-lg p-4 max-h-48 overflow-y-auto">
                  <pre className="text-xs text-gray-700">
                    {JSON.stringify(results.buildable_envelope?.coordinates || [], null, 2)}
                  </pre>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'warnings' && (
          <div className="space-y-6">
            {/* Compliance Warnings */}
            <div>
              <h4 className="text-lg font-medium text-gray-900 mb-4">Compliance Warnings</h4>
              {results.compliance_warnings && results.compliance_warnings.length > 0 ? (
                <div className="space-y-3">
                  {(results.compliance_warnings || []).map((warning, index) => (
                    <div key={index} className={`border rounded-lg p-4 ${getSeverityColor(warning.severity)}`}>
                      <div className="flex items-start">
                        {getWarningIcon(warning.type)}
                        <div className="ml-3">
                          <p className="text-sm font-medium">{warning.message}</p>
                          <p className="text-xs mt-1 opacity-75">
                            Severity: {warning.severity} • Type: {warning.type}
                          </p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="flex items-center text-green-600 bg-green-50 border border-green-200 rounded-lg p-4">
                  <CheckCircleIcon className="h-5 w-5 mr-2" />
                  No compliance issues found. Property meets all zoning requirements.
                </div>
              )}
            </div>

            {/* Recommendations */}
            {results.recommendations && results.recommendations.length > 0 && (
              <div>
                <h4 className="text-lg font-medium text-gray-900 mb-4">Recommendations</h4>
                <div className="space-y-3">
                  {(results.recommendations || []).map((rec, index) => (
                    <div key={index} className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                      <div className="flex items-start">
                        <InformationCircleIcon className="h-5 w-5 text-blue-500 mt-0.5" />
                        <div className="ml-3">
                          <p className="text-sm font-medium text-blue-900">{rec.category}</p>
                          <p className="text-sm text-blue-800 mt-1">{rec.suggestion}</p>
                          <p className="text-xs text-blue-600 mt-1">
                            Impact: {rec.impact}
                          </p>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default A1ResultsDisplay
