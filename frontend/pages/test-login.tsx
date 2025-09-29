import React, { useState } from 'react'
import { api, apiClient } from '@/lib/api'
import toast from 'react-hot-toast'

const TestLogin: React.FC = () => {
  const [result, setResult] = useState<string>('')

  const testApiClient = async () => {
    try {
      console.log('Testing apiClient directly...')
      console.log('apiClient baseURL:', apiClient.defaults.baseURL)
      
      // Test the apiClient directly
      const response = await apiClient.post('/auth/login', {
        email: 'admin@smartprints.com',
        password: 'admin123'
      })
      
      console.log('apiClient successful:', response.data)
      setResult('apiClient successful!')
      toast.success('apiClient successful!')
    } catch (error: any) {
      console.error('apiClient failed:', error)
      console.error('Error details:', {
        message: error.message,
        status: error.response?.status,
        statusText: error.response?.statusText,
        url: error.config?.url,
        baseURL: error.config?.baseURL,
        fullURL: error.config?.baseURL + error.config?.url,
        method: error.config?.method,
        headers: error.config?.headers
      })
      setResult(`apiClient failed: ${error.message}`)
      toast.error('apiClient failed')
    }
  }

  const testAxiosDirect = async () => {
    try {
      console.log('Testing axios direct call...')
      
      // Test axios directly without the api wrapper
      const axios = require('axios')
      const response = await axios.post('http://127.0.0.1:8000/auth/login', {
        email: 'admin@smartprints.com',
        password: 'admin123'
      }, {
        headers: {
          'Content-Type': 'application/json'
        }
      })
      
      console.log('Direct axios successful:', response.data)
      console.log('Direct axios URL used: http://127.0.0.1:8000/auth/login')
      setResult('Direct axios successful!')
      toast.success('Direct axios successful!')
    } catch (error: any) {
      console.error('Direct axios failed:', error)
      setResult(`Direct axios failed: ${error.message}`)
      toast.error('Direct axios failed')
    }
  }

  const testAxiosLogin = async () => {
    try {
      console.log('Testing login with axios...')
      console.log('API base URL:', process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000')
      console.log('NEXT_PUBLIC_API_URL env var:', process.env.NEXT_PUBLIC_API_URL)
      console.log('apiClient defaults:', {
        baseURL: apiClient.defaults.baseURL,
        timeout: apiClient.defaults.timeout,
        headers: apiClient.defaults.headers
      })
      
      const response = await api.auth.login('admin@smartprints.com', 'admin123')
      console.log('Axios login successful:', response)
      setResult('Axios login successful!')
      toast.success('Axios login successful!')
    } catch (error: any) {
      console.error('Axios login failed:', error)
      console.error('Error details:', {
        message: error.message,
        status: error.response?.status,
        statusText: error.response?.statusText,
        url: error.config?.url,
        baseURL: error.config?.baseURL,
        fullURL: error.config?.baseURL + error.config?.url
      })
      setResult(`Axios login failed: ${error.message}`)
      toast.error('Axios login failed')
    }
  }

  const testConnection = async () => {
    try {
      console.log('Testing basic connection...')
      
      // Test basic connection first
      const response = await fetch('http://127.0.0.1:8000/')
      console.log('Basic connection response status:', response.status)
      
      if (response.ok) {
        const data = await response.text()
        console.log('Basic connection successful:', data.substring(0, 100))
        setResult('Basic connection successful!')
        toast.success('Basic connection successful!')
      } else {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      
    } catch (error: any) {
      console.error('Basic connection failed:', error)
      setResult(`Basic connection failed: ${error.message}`)
      toast.error('Basic connection failed')
    }
  }

  const testLogin = async () => {
    try {
      console.log('Testing login with fetch...')
      
      // Test with fetch first
      const response = await fetch('http://127.0.0.1:8000/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: 'admin@smartprints.com',
          password: 'admin123'
        })
      })
      
      console.log('Fetch response status:', response.status)
      console.log('Fetch response headers:', response.headers)
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      
      const data = await response.json()
      console.log('Fetch login successful:', data)
      setResult('Fetch login successful!')
      toast.success('Fetch login successful!')
      
    } catch (error: any) {
      console.error('Fetch login failed:', error)
      setResult(`Fetch login failed: ${error.message}`)
      toast.error('Fetch login failed')
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="max-w-md w-full space-y-8">
        <div>
          <h2 className="mt-6 text-center text-3xl font-extrabold text-gray-900">
            Test Login
          </h2>
        </div>
        
        <div>
          <button
            onClick={testConnection}
            className="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-gray-600 hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-gray-500 mb-4"
          >
            Test Basic Connection
          </button>
          
          <button
            onClick={testLogin}
            className="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 mb-4"
          >
            Test Login (Fetch)
          </button>
          
          <button
            onClick={testAxiosLogin}
            className="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500 mb-4"
          >
            Test Login (Axios)
          </button>
          
          <button
            onClick={testAxiosDirect}
            className="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-purple-600 hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-purple-500 mb-4"
          >
            Test Login (Direct Axios)
          </button>
          
          <button
            onClick={testApiClient}
            className="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-orange-600 hover:bg-orange-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-orange-500"
          >
            Test Login (apiClient)
          </button>
        </div>

        {result && (
          <div className="text-center">
            <p className="text-sm text-gray-600">{result}</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default TestLogin
