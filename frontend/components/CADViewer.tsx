import React, { useRef, useState, useCallback, memo } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Environment, Grid, Box, Line } from '@react-three/drei'
import { 
  CubeIcon, 
  Square3Stack3DIcon, 
  ViewfinderCircleIcon,
  MagnifyingGlassPlusIcon,
  MagnifyingGlassMinusIcon,
  ArrowPathIcon,
  Squares2X2Icon,
  PencilIcon,
  EyeIcon,
  EyeSlashIcon,
  DocumentTextIcon,
} from '@heroicons/react/24/outline'
import * as THREE from 'three'

// Helper function to get color based on element type
const getElementColor = (type: string): string => {
  switch (type) {
    case 'wall': return '#64748B' // subtle color
    case 'door': return '#A020F0' // accent color
    case 'window': return '#5243E9' // primary color
    case 'room': return '#e2e8f0' // light gray
    case 'building': return '#475569' // darker subtle
    default: return '#94a3b8' // medium gray
  }
}

interface CADElement {
  id: string
  type: 'wall' | 'door' | 'window' | 'room' | 'building'
  geometry: {
    points: Array<[number, number]>
    height?: number
    thickness?: number
  }
  properties: {
    name?: string
    area?: number
    material?: string
  }
}

interface CADLayer {
  id: string
  name: string
  visible: boolean
  locked: boolean
  color: string
  elements: string[] // element IDs
}

interface CADAnnotation {
  id: string
  type: 'text' | 'dimension' | 'note'
  position: [number, number, number]
  content: string
  layer: string
}

interface CADModel {
  elements: CADElement[]
  layers: CADLayer[]
  annotations: CADAnnotation[]
  metadata: {
    name: string
    scale: number
    units: 'feet' | 'meters'
    bounds: {
      min: [number, number, number]
      max: [number, number, number]
    }
  }
}

interface CADViewerProps {
  modelData: CADModel | null
  onSelectionChange?: (selected: CADElement[]) => void
  className?: string
}

// Component to render a single CAD element
const CADElementRenderer: React.FC<{ 
  element: CADElement, 
  isSelected: boolean,
  onClick: () => void 
}> = memo(({ element, isSelected, onClick }) => {
  const meshRef = useRef<THREE.Mesh>(null)

  // Convert 2D points to 3D geometry
  const createGeometry = useCallback(() => {
    const { points, height = 3, thickness = 0.2 } = element.geometry
    
    if (points.length < 2) return null

    // Create shape from points
    const shape = new THREE.Shape()
    shape.moveTo(points[0][0], points[0][1])
    
    for (let i = 1; i < points.length; i++) {
      shape.lineTo(points[i][0], points[i][1])
    }
    
    // Close the shape if it's a room or building
    if (element.type === 'room' || element.type === 'building') {
      shape.lineTo(points[0][0], points[0][1])
    }

    // Extrude the shape based on type
    let geometry: THREE.BufferGeometry

    if (element.type === 'wall') {
      const extrudeSettings = {
        depth: thickness,
        bevelEnabled: false,
      }
      geometry = new THREE.ExtrudeGeometry(shape, extrudeSettings)
      geometry.rotateX(Math.PI / 2)
      geometry.translate(0, height / 2, 0)
    } else {
      const extrudeSettings = {
        depth: height,
        bevelEnabled: false,
      }
      geometry = new THREE.ExtrudeGeometry(shape, extrudeSettings)
    }

    return geometry
  }, [element])

  // Get material based on element type
  const getMaterial = useCallback(() => {
    const baseColor = isSelected ? '#A020F0' : getElementColor(element.type)
    return new THREE.MeshStandardMaterial({ 
      color: baseColor,
      transparent: element.type === 'room',
      opacity: element.type === 'room' ? 0.3 : 1.0,
    })
  }, [element.type, isSelected])

  const geometry = createGeometry()
  const material = getMaterial()

  if (!geometry) return null

  return (
    <mesh
      ref={meshRef}
      geometry={geometry}
      material={material}
      onClick={onClick}
      castShadow
      receiveShadow
    />
  )
})

CADElementRenderer.displayName = 'CADElementRenderer'

// Main CAD Viewer component
const CADViewer: React.FC<CADViewerProps> = memo(({ 
  modelData, 
  onSelectionChange,
  className = '' 
}) => {
  const [selectedElements, setSelectedElements] = useState<Set<string>>(new Set())
  const [viewMode, setViewMode] = useState<'3d' | '2d'>('3d')
  const [showGrid, setShowGrid] = useState(true)
  const [showLayers, setShowLayers] = useState(false)
  const [showAnnotations, setShowAnnotations] = useState(true)
  const [activeLayer, setActiveLayer] = useState<string | null>(null)
  const controlsRef = useRef<any>(null)

  const handleElementClick = useCallback((element: CADElement) => {
    const newSelected = new Set(selectedElements)
    
    if (newSelected.has(element.id)) {
      newSelected.delete(element.id)
    } else {
      newSelected.add(element.id)
    }
    
    setSelectedElements(newSelected)
    
    if (onSelectionChange) {
      const selectedElementsArray = modelData?.elements.filter(el => 
        newSelected.has(el.id)
      ) || []
      onSelectionChange(selectedElementsArray)
    }
  }, [selectedElements, modelData, onSelectionChange])

  const resetView = useCallback(() => {
    if (controlsRef.current) {
      controlsRef.current.reset()
    }
  }, [])

  const clearSelection = useCallback(() => {
    setSelectedElements(new Set())
    if (onSelectionChange) {
      onSelectionChange([])
    }
  }, [onSelectionChange])

  // Calculate camera position based on model bounds
  const getCameraPosition = useCallback((): [number, number, number] => {
    if (!modelData) return [0, 10, 10]
    
    const { bounds } = modelData.metadata
    const center = [
      (bounds.max[0] + bounds.min[0]) / 2,
      (bounds.max[1] + bounds.min[1]) / 2,
      (bounds.max[2] + bounds.min[2]) / 2,
    ]
    
    const size = [
      bounds.max[0] - bounds.min[0],
      bounds.max[1] - bounds.min[1],
      bounds.max[2] - bounds.min[2],
    ]
    
    const maxSize = Math.max(...size)
    const distance = maxSize * (viewMode === '3d' ? 1.5 : 2)
    
    return viewMode === '3d' 
      ? [center[0] + distance, center[1] + distance, center[2] + distance]
      : [center[0], center[1] + distance, center[2]]
  }, [modelData, viewMode])

  if (!modelData) {
    return (
      <div className={`flex items-center justify-center h-full bg-gray-50 rounded-lg border-2 border-dashed border-gray-300 ${className}`}>
        <div className="text-center">
          <CubeIcon className="mx-auto h-12 w-12 text-gray-400" />
          <h3 className="mt-2 text-sm font-medium text-gray-900">No CAD Data</h3>
          <p className="mt-1 text-sm text-gray-500">Load a project to view architectural plans</p>
        </div>
      </div>
    )
  }

  return (
    <div className={`relative h-full bg-white rounded-lg border ${className}`}>
      {/* Toolbar */}
      <div className="absolute top-4 left-4 z-10 flex space-x-2">
        <div className="bg-white rounded-lg shadow-md border p-1 flex space-x-1">
          <button
            onClick={() => setViewMode(viewMode === '3d' ? '2d' : '3d')}
            className={`p-2 rounded ${viewMode === '3d' ? 'bg-primary-100 text-primary-600' : 'text-gray-500 hover:text-gray-700'}`}
            title={`Switch to ${viewMode === '3d' ? '2D' : '3D'} view`}
          >
            {viewMode === '3d' ? (
              <Square3Stack3DIcon className="h-5 w-5" />
            ) : (
              <ViewfinderCircleIcon className="h-5 w-5" />
            )}
          </button>
          
          <button
            onClick={() => setShowGrid(!showGrid)}
            className={`p-2 rounded ${showGrid ? 'bg-gray-100 text-gray-600' : 'text-gray-400'}`}
            title="Toggle grid"
          >
            <div className="h-5 w-5 grid grid-cols-3 gap-px">
              {[...Array(9)].map((_, i) => (
                <div key={i} className="bg-current rounded-sm"></div>
              ))}
            </div>
          </button>
          
          <button
            onClick={() => setShowLayers(!showLayers)}
            className={`p-2 rounded ${showLayers ? 'bg-primary-100 text-primary-600' : 'text-gray-500 hover:text-gray-700'}`}
            title="Toggle layers panel"
          >
            <Squares2X2Icon className="h-5 w-5" />
          </button>
          
          <button
            onClick={() => setShowAnnotations(!showAnnotations)}
            className={`p-2 rounded ${showAnnotations ? 'bg-accent-100 text-accent-600' : 'text-gray-500 hover:text-gray-700'}`}
            title="Toggle annotations"
          >
            <DocumentTextIcon className="h-5 w-5" />
          </button>
          
          <button
            onClick={resetView}
            className="p-2 rounded text-gray-500 hover:text-gray-700"
            title="Reset view"
          >
            <ArrowPathIcon className="h-5 w-5" />
          </button>
        </div>
      </div>

      {/* Layers Panel */}
      {showLayers && modelData && (
        <div className="absolute top-4 right-4 z-10 bg-white rounded-lg shadow-md border p-4 w-64">
          <div className="flex items-center justify-between mb-3">
            <h4 className="text-sm font-medium text-gray-900">Layers</h4>
            <button
              onClick={() => setShowLayers(false)}
              className="text-gray-400 hover:text-gray-600"
            >
              <EyeSlashIcon className="h-4 w-4" />
            </button>
          </div>
          <div className="space-y-2">
            {modelData.layers.map((layer) => (
              <div key={layer.id} className="flex items-center space-x-2">
                <button
                  onClick={() => setActiveLayer(activeLayer === layer.id ? null : layer.id)}
                  className={`p-1 rounded ${activeLayer === layer.id ? 'bg-primary-100' : 'hover:bg-gray-100'}`}
                >
                  {layer.visible ? (
                    <EyeIcon className="h-4 w-4 text-gray-600" />
                  ) : (
                    <EyeSlashIcon className="h-4 w-4 text-gray-400" />
                  )}
                </button>
                <div 
                  className="w-4 h-4 rounded border"
                  style={{ backgroundColor: layer.color }}
                />
                <span className="text-sm text-gray-700 flex-1">{layer.name}</span>
                <span className="text-xs text-gray-500">{layer.elements.length}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Selection info */}
      {selectedElements.size > 0 && (
        <div className="absolute top-4 right-4 z-10 bg-white rounded-lg shadow-md border p-3 max-w-xs">
          <div className="flex items-center justify-between mb-2">
            <h4 className="text-sm font-medium text-gray-900">
              Selected ({selectedElements.size})
            </h4>
            <button
              onClick={clearSelection}
              className="text-xs text-gray-500 hover:text-gray-700"
            >
              Clear
            </button>
          </div>
          <div className="space-y-1">
            {modelData.elements
              .filter(el => selectedElements.has(el.id))
              .map(el => (
                <div key={el.id} className="text-xs text-gray-600">
                  {el.properties.name || `${el.type} ${el.id.slice(-4)}`}
                </div>
              ))}
          </div>
        </div>
      )}

      {/* 3D Canvas */}
      <div className="w-full h-full">
        <Canvas
          camera={{ 
            position: getCameraPosition(),
            fov: 50 
          }}
          shadows
        >
          {/* Lighting */}
          <ambientLight intensity={0.4} />
          <directionalLight
            position={[10, 10, 5]}
            intensity={0.8}
            castShadow
            shadow-mapSize-width={2048}
            shadow-mapSize-height={2048}
          />

          {/* Environment */}
          <Environment preset="studio" />
          
          {/* Grid */}
          {showGrid && (
            <Grid
              cellSize={1}
              cellThickness={0.5}
              cellColor="#e2e8f0"
              sectionSize={10}
              sectionThickness={1}
              sectionColor="#cbd5e1"
              fadeDistance={100}
              fadeStrength={1}
              infiniteGrid
            />
          )}

          {/* CAD Elements */}
          {modelData.elements.map((element) => (
            <CADElementRenderer
              key={element.id}
              element={element}
              isSelected={selectedElements.has(element.id)}
              onClick={() => handleElementClick(element)}
            />
          ))}

          {/* Controls */}
          <OrbitControls
            ref={controlsRef}
            enablePan={true}
            enableZoom={true}
            enableRotate={viewMode === '3d'}
            maxPolarAngle={viewMode === '3d' ? Math.PI : Math.PI / 2}
            minPolarAngle={viewMode === '3d' ? 0 : Math.PI / 2}
          />
        </Canvas>
      </div>

      {/* Model info */}
      <div className="absolute bottom-4 left-4 z-10 bg-white rounded-lg shadow-md border p-2">
        <div className="text-xs text-gray-500">
          {modelData.metadata.name} | Scale: 1:{modelData.metadata.scale} | {modelData.elements.length} elements
        </div>
      </div>
    </div>
  )
})

CADViewer.displayName = 'CADViewer'

export default CADViewer
