import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react'
import toast from 'react-hot-toast'

interface WebSocketMessage {
  type: string
  data: any
}

interface WebSocketContextType {
  ws: WebSocket | null
  isConnected: boolean
  lastMessage: WebSocketMessage | null
  subscribeToProject: (projectId: string) => void
  unsubscribeFromProject: (projectId: string) => void
}

const WebSocketContext = createContext<WebSocketContextType | undefined>(undefined)

export const useWebSocket = () => {
  const context = useContext(WebSocketContext)
  if (context === undefined) {
    throw new Error('useWebSocket must be used within a WebSocketProvider')
  }
  return context
}

interface WebSocketProviderProps {
  children: ReactNode
  projectId?: string
}

export const WebSocketProvider: React.FC<WebSocketProviderProps> = ({ children, projectId }) => {
  const [ws, setWs] = useState<WebSocket | null>(null)
  const [isConnected, setIsConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null)

  useEffect(() => {
    // Initialize WebSocket connection using FastAPI native WebSocket
    const wsUrl = projectId 
      ? `ws://127.0.0.1:8000/ws/project/${projectId}`
      : 'ws://127.0.0.1:8000/ws'
    
    const websocket = new WebSocket(wsUrl)

    // Connection event handlers
    websocket.onopen = () => {
      console.log('WebSocket connected to:', wsUrl)
      setIsConnected(true)
    }

    websocket.onclose = () => {
      console.log('WebSocket disconnected from:', wsUrl)
      setIsConnected(false)
    }

    websocket.onerror = (error) => {
      console.error('WebSocket connection error:', error)
      setIsConnected(false)
    }

    websocket.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data)
        setLastMessage(message)
        
        // Handle different message types
        switch (message.type) {
          case 'workflow.progress':
            console.log('Workflow progress:', message.data)
            toast.success(`Workflow progress: ${message.data.progress}%`)
            break
          case 'workflow.completed':
            console.log('Workflow completed:', message.data)
            toast.success('Workflow completed successfully!')
            break
          case 'workflow.failed':
            console.log('Workflow failed:', message.data)
            toast.error(`Workflow failed: ${message.data.error}`)
            break
          case 'workflow.checkpoint':
            console.log('HITL checkpoint:', message.data)
            toast.success(`Checkpoint reached: ${message.data.checkpoint_name}`)
            break
          case 'agent.started':
            console.log('Agent started:', message.data)
            toast.success(`Agent ${message.data.agent_name} started`)
            break
          case 'agent.completed':
            console.log('Agent completed:', message.data)
            toast.success(`Agent ${message.data.agent_name} completed`)
            break
          case 'agent.failed':
            console.log('Agent failed:', message.data)
            toast.error(`Agent ${message.data.agent_name} failed: ${message.data.error}`)
            break
          default:
            console.log('Unknown message type:', message.type, message.data)
        }
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error)
      }
    }

    setWs(websocket)

    // Cleanup on unmount
    return () => {
      websocket.close()
    }
  }, [projectId])

  const subscribeToProject = (projectId: string) => {
    if (ws && isConnected) {
      // Send subscription message if needed
      ws.send(JSON.stringify({ type: 'subscribe', project_id: projectId }))
      console.log(`Subscribed to project ${projectId}`)
    }
  }

  const unsubscribeFromProject = (projectId: string) => {
    if (ws && isConnected) {
      // Send unsubscription message if needed
      ws.send(JSON.stringify({ type: 'unsubscribe', project_id: projectId }))
      console.log(`Unsubscribed from project ${projectId}`)
    }
  }

  const value: WebSocketContextType = {
    ws,
    isConnected,
    lastMessage,
    subscribeToProject,
    unsubscribeFromProject,
  }

  return (
    <WebSocketContext.Provider value={value}>
      {children}
    </WebSocketContext.Provider>
  )
}
