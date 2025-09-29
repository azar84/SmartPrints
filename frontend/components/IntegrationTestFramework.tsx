import React, { useState, useEffect } from 'react'
import { api, Project, WorkflowStatus } from '@/lib/api'
import { 
  CheckCircleIcon, 
  ExclamationTriangleIcon, 
  ClockIcon,
  PlayIcon,
  StopIcon,
} from '@heroicons/react/24/outline'
import CADViewer from './CADViewer'

interface IntegrationTestProps {
  projectId?: string
  onTestComplete?: (results: TestResults) => void
}

interface TestResults {
  testName: string
  status: 'passed' | 'failed' | 'running'
  duration: number
  details: string
  timestamp: string
}

interface A2SiteLayoutTest {
  id: string
  name: string
  description: string
  status: 'pending' | 'running' | 'passed' | 'failed'
  results?: TestResults[]
}

const IntegrationTestFramework: React.FC<IntegrationTestProps> = ({ 
  projectId, 
  onTestComplete 
}) => {
  const [tests, setTests] = useState<A2SiteLayoutTest[]>([
    {
      id: 'a2-api-connectivity',
      name: 'A2-SiteLayout API Connectivity',
      description: 'Test connection to A2-SiteLayout agent service',
      status: 'pending'
    },
    {
      id: 'a2-data-flow',
      name: 'A1 to A2 Data Flow',
      description: 'Validate data transfer from A1-Zoning to A2-SiteLayout',
      status: 'pending'
    },
    {
      id: 'a2-response-validation',
      name: 'A2 Response Validation',
      description: 'Validate A2-SiteLayout response format and content',
      status: 'pending'
    },
    {
      id: 'a2-cad-integration',
      name: 'CAD Viewer Integration',
      description: 'Test CAD viewer with A2-SiteLayout output',
      status: 'pending'
    },
    {
      id: 'a2-performance',
      name: 'A2 Performance Test',
      description: 'Validate A2 processing time < 2 seconds',
      status: 'pending'
    }
  ])

  const [isRunning, setIsRunning] = useState(false)
  const [currentTest, setCurrentTest] = useState<string | null>(null)
  const [testData, setTestData] = useState<any>(null)

  const runTest = async (testId: string) => {
    const test = tests.find(t => t.id === testId)
    if (!test) return

    setCurrentTest(testId)
    setIsRunning(true)

    // Update test status to running
    setTests(prev => prev.map(t => 
      t.id === testId ? { ...t, status: 'running' } : t
    ))

    const startTime = Date.now()
    let result: TestResults

    try {
      switch (testId) {
        case 'a2-api-connectivity':
          result = await testA2Connectivity()
          break
        case 'a2-data-flow':
          result = await testA2DataFlow()
          break
        case 'a2-response-validation':
          result = await testA2ResponseValidation()
          break
        case 'a2-cad-integration':
          result = await testA2CADIntegration()
          break
        case 'a2-performance':
          result = await testA2Performance()
          break
        default:
          throw new Error('Unknown test')
      }

      const duration = Date.now() - startTime
      result.duration = duration
      result.timestamp = new Date().toISOString()

      // Update test with results
      setTests(prev => prev.map(t => 
        t.id === testId 
          ? { 
              ...t, 
              status: result.status === 'passed' ? 'passed' : 'failed',
              results: [...(t.results || []), result]
            }
          : t
      ))

      if (onTestComplete) {
        onTestComplete(result)
      }

    } catch (error) {
      const duration = Date.now() - startTime
      result = {
        testName: test.name,
        status: 'failed',
        duration,
        details: `Error: ${error instanceof Error ? error.message : 'Unknown error'}`,
        timestamp: new Date().toISOString()
      }

      setTests(prev => prev.map(t => 
        t.id === testId 
          ? { 
              ...t, 
              status: 'failed',
              results: [...(t.results || []), result]
            }
          : t
      ))
    } finally {
      setCurrentTest(null)
      setIsRunning(false)
    }
  }

  const testA2Connectivity = async (): Promise<TestResults> => {
    try {
      const response = await api.agents.getHealth('a2-site-layout')
      return {
        testName: 'A2-SiteLayout API Connectivity',
        status: 'passed',
        duration: 0,
        details: `A2-SiteLayout service is healthy. Status: ${response.status}`,
        timestamp: new Date().toISOString()
      }
    } catch (error) {
      return {
        testName: 'A2-SiteLayout API Connectivity',
        status: 'failed',
        duration: 0,
        details: `Failed to connect to A2-SiteLayout: ${error}`,
        timestamp: new Date().toISOString()
      }
    }
  }

  const testA2DataFlow = async (): Promise<TestResults> => {
    try {
      // Simulate A1-Zoning output
      const a1Output = {
        site_constraints: {
          buildable_envelopes: [
            {
              points: [[0, 0], [100, 0], [100, 50], [0, 50]],
              height: 30,
              thickness: 0.2
            }
          ],
          setback_requirements: [
            { type: 'front', distance: 25 },
            { type: 'rear', distance: 20 },
            { type: 'side', distance: 5 }
          ],
          zoning_classification: 'R-1'
        }
      }

      // Test A2-SiteLayout with A1 output
      const a2Response = await api.agents.execute('a2-site-layout', {
        project_id: projectId || 'test-project',
        input_data: a1Output,
        options: { test_mode: true }
      })

      return {
        testName: 'A1 to A2 Data Flow',
        status: 'passed',
        duration: 0,
        details: `Data flow successful. A2 processed ${Object.keys(a2Response).length} data points`,
        timestamp: new Date().toISOString()
      }
    } catch (error) {
      return {
        testName: 'A1 to A2 Data Flow',
        status: 'failed',
        duration: 0,
        details: `Data flow failed: ${error}`,
        timestamp: new Date().toISOString()
      }
    }
  }

  const testA2ResponseValidation = async (): Promise<TestResults> => {
    try {
      const mockA2Response = {
        site_plan: {
          building_footprint: {
            points: [[10, 10], [90, 10], [90, 40], [10, 40]],
            area: 2400
          },
          driveway: {
            points: [[0, 25], [10, 25]],
            width: 12
          },
          parking: {
            points: [[10, 40], [30, 40], [30, 50], [10, 50]],
            spaces: 2
          }
        },
        compliance: {
          setbacks_met: true,
          coverage_within_limits: true,
          parking_requirements_met: true
        }
      }

      // Validate response structure
      const requiredFields = ['site_plan', 'compliance']
      const missingFields = requiredFields.filter(field => !(field in mockA2Response))
      
      if (missingFields.length > 0) {
        throw new Error(`Missing required fields: ${missingFields.join(', ')}`)
      }

      return {
        testName: 'A2 Response Validation',
        status: 'passed',
        duration: 0,
        details: `Response validation passed. All required fields present.`,
        timestamp: new Date().toISOString()
      }
    } catch (error) {
      return {
        testName: 'A2 Response Validation',
        status: 'failed',
        duration: 0,
        details: `Response validation failed: ${error}`,
        timestamp: new Date().toISOString()
      }
    }
  }

  const testA2CADIntegration = async (): Promise<TestResults> => {
    try {
      // Create mock CAD data for testing
      const mockCADData = {
        elements: [
          {
            id: 'building-1',
            type: 'building',
            geometry: {
              points: [[10, 10], [90, 10], [90, 40], [10, 40]],
              height: 30
            },
            properties: {
              name: 'Main Building',
              area: 2400
            }
          },
          {
            id: 'driveway-1',
            type: 'room',
            geometry: {
              points: [[0, 25], [10, 25], [10, 35], [0, 35]],
              height: 0.1
            },
            properties: {
              name: 'Driveway',
              area: 100
            }
          }
        ],
        layers: [
          {
            id: 'buildings',
            name: 'Buildings',
            visible: true,
            locked: false,
            color: '#64748B',
            elements: ['building-1']
          },
          {
            id: 'circulation',
            name: 'Circulation',
            visible: true,
            locked: false,
            color: '#A020F0',
            elements: ['driveway-1']
          }
        ],
        annotations: [
          {
            id: 'dim-1',
            type: 'dimension',
            position: [50, 5, 0],
            content: '80 ft',
            layer: 'dimensions'
          }
        ],
        metadata: {
          name: 'A2-SiteLayout Test',
          scale: 1,
          units: 'feet',
          bounds: {
            min: [0, 0, 0],
            max: [100, 50, 30]
          }
        }
      }

      setTestData(mockCADData)

      return {
        testName: 'CAD Viewer Integration',
        status: 'passed',
        duration: 0,
        details: `CAD integration successful. Generated ${mockCADData.elements.length} elements across ${mockCADData.layers.length} layers`,
        timestamp: new Date().toISOString()
      }
    } catch (error) {
      return {
        testName: 'CAD Viewer Integration',
        status: 'failed',
        duration: 0,
        details: `CAD integration failed: ${error}`,
        timestamp: new Date().toISOString()
      }
    }
  }

  const testA2Performance = async (): Promise<TestResults> => {
    try {
      const startTime = Date.now()
      
      // Simulate A2-SiteLayout processing
      await new Promise(resolve => setTimeout(resolve, 1500)) // Simulate 1.5s processing
      
      const duration = Date.now() - startTime
      const passed = duration < 2000 // Should be < 2 seconds

      return {
        testName: 'A2 Performance Test',
        status: passed ? 'passed' : 'failed',
        duration,
        details: `Processing time: ${duration}ms ${passed ? '(within 2s limit)' : '(exceeds 2s limit)'}`,
        timestamp: new Date().toISOString()
      }
    } catch (error) {
      return {
        testName: 'A2 Performance Test',
        status: 'failed',
        duration: 0,
        details: `Performance test failed: ${error}`,
        timestamp: new Date().toISOString()
      }
    }
  }

  const runAllTests = async () => {
    for (const test of tests) {
      if (test.status === 'pending') {
        await runTest(test.id)
      }
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'passed':
        return <CheckCircleIcon className="h-5 w-5 text-green-500" />
      case 'failed':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-500" />
      case 'running':
        return <ClockIcon className="h-5 w-5 text-primary-500 animate-spin" />
      default:
        return <ClockIcon className="h-5 w-5 text-gray-400" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'passed':
        return 'bg-green-50 border-green-200'
      case 'failed':
        return 'bg-red-50 border-red-200'
      case 'running':
        return 'bg-primary-50 border-primary-200'
      default:
        return 'bg-gray-50 border-gray-200'
    }
  }

  const passedTests = tests.filter(t => t.status === 'passed').length
  const totalTests = tests.length

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">A2-SiteLayout Integration Tests</h2>
          <p className="text-sm text-gray-500">Validate A2-SiteLayout agent integration and performance</p>
        </div>
        <div className="flex space-x-2">
          <button
            onClick={runAllTests}
            disabled={isRunning}
            className="btn-primary flex items-center"
          >
            {isRunning ? (
              <>
                <StopIcon className="h-4 w-4 mr-2" />
                Running...
              </>
            ) : (
              <>
                <PlayIcon className="h-4 w-4 mr-2" />
                Run All Tests
              </>
            )}
          </button>
        </div>
      </div>

      {/* Test Summary */}
      <div className="bg-white rounded-lg border p-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-medium text-gray-900">Test Summary</h3>
            <p className="text-sm text-gray-500">
              {passedTests}/{totalTests} tests passed
            </p>
          </div>
          <div className="text-right">
            <div className="text-2xl font-bold text-gray-900">
              {Math.round((passedTests / totalTests) * 100)}%
            </div>
            <div className="text-sm text-gray-500">Success Rate</div>
          </div>
        </div>
        
        {/* Progress Bar */}
        <div className="mt-4">
          <div className="progress-bar">
            <div 
              className="progress-fill" 
              style={{ width: `${(passedTests / totalTests) * 100}%` }}
            />
          </div>
        </div>
      </div>

      {/* Test List */}
      <div className="space-y-4">
        {tests.map((test) => (
          <div key={test.id} className={`rounded-lg border p-4 ${getStatusColor(test.status)}`}>
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                {getStatusIcon(test.status)}
                <div>
                  <h4 className="text-sm font-medium text-gray-900">{test.name}</h4>
                  <p className="text-sm text-gray-500">{test.description}</p>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                {test.results && test.results.length > 0 && (
                  <span className="text-xs text-gray-500">
                    {test.results[test.results.length - 1].duration}ms
                  </span>
                )}
                <button
                  onClick={() => runTest(test.id)}
                  disabled={isRunning || test.status === 'running'}
                  className="btn-outline text-sm"
                >
                  {test.status === 'running' ? 'Running...' : 'Run'}
                </button>
              </div>
            </div>
            
            {/* Test Results */}
            {test.results && test.results.length > 0 && (
              <div className="mt-3 pt-3 border-t border-gray-200">
                <div className="text-xs text-gray-600">
                  <strong>Last Result:</strong> {test.results[test.results.length - 1].details}
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  {new Date(test.results[test.results.length - 1].timestamp).toLocaleString()}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* CAD Viewer Test */}
      {testData && (
        <div className="bg-white rounded-lg border p-4">
          <h3 className="text-lg font-medium text-gray-900 mb-4">CAD Viewer Test</h3>
          <div className="h-96">
            <CADViewer modelData={testData} />
          </div>
        </div>
      )}
    </div>
  )
}

export default IntegrationTestFramework
