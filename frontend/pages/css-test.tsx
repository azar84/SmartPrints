import React from 'react'

const CSSTest: React.FC = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-4xl font-bold text-gray-900 mb-8 text-center">
          CSS Test Page
        </h1>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {/* Card 1 */}
          <div className="bg-white rounded-lg shadow-lg p-6 transform hover:scale-105 transition-transform duration-200">
            <div className="w-12 h-12 bg-blue-500 rounded-lg flex items-center justify-center mb-4">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Tailwind CSS</h3>
            <p className="text-gray-600">If you can see this styled card, Tailwind CSS is working correctly!</p>
          </div>
          
          {/* Card 2 */}
          <div className="bg-white rounded-lg shadow-lg p-6 transform hover:scale-105 transition-transform duration-200">
            <div className="w-12 h-12 bg-green-500 rounded-lg flex items-center justify-center mb-4">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Components</h3>
            <p className="text-gray-600">Custom components and utilities are also working!</p>
          </div>
          
          {/* Card 3 */}
          <div className="bg-white rounded-lg shadow-lg p-6 transform hover:scale-105 transition-transform duration-200">
            <div className="w-12 h-12 bg-purple-500 rounded-lg flex items-center justify-center mb-4">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v12a4 4 0 01-4 4zM21 5a2 2 0 00-2-2h-4a2 2 0 00-2 2v12a4 4 0 004 4h4a2 2 0 002-2V5z" />
              </svg>
            </div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Animations</h3>
            <p className="text-gray-600">Hover effects and transitions are functioning!</p>
          </div>
        </div>
        
        {/* Button Test */}
        <div className="mt-8 text-center">
          <button className="btn btn-primary mr-4">
            Primary Button
          </button>
          <button className="btn btn-secondary mr-4">
            Secondary Button
          </button>
          <button className="btn btn-success mr-4">
            Success Button
          </button>
          <button className="btn btn-danger">
            Danger Button
          </button>
        </div>
        
        {/* Progress Bar Test */}
        <div className="mt-8">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Progress Bars</h3>
          <div className="space-y-4">
            <div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: '75%' }}></div>
              </div>
              <p className="text-sm text-gray-600 mt-1">75% Complete</p>
            </div>
            <div>
              <div className="progress-bar">
                <div className="progress-fill bg-green-500" style={{ width: '100%' }}></div>
              </div>
              <p className="text-sm text-gray-600 mt-1">100% Complete</p>
            </div>
          </div>
        </div>
        
        {/* Badge Test */}
        <div className="mt-8">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Badges</h3>
          <div className="flex flex-wrap gap-2">
            <span className="badge badge-success">Success</span>
            <span className="badge badge-warning">Warning</span>
            <span className="badge badge-danger">Danger</span>
            <span className="badge badge-info">Info</span>
            <span className="badge badge-gray">Gray</span>
          </div>
        </div>
      </div>
    </div>
  )
}

export default CSSTest
