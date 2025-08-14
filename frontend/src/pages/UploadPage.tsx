import React, { useState, useCallback, useRef } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText, CheckCircle, AlertCircle, X } from 'lucide-react'
import { documentAPI, handleAPIError } from '../services/api'
import { useDocumentContext } from '../context/DocumentContext'
import { UploadProgress } from '../types'

const UploadPage: React.FC = () => {
  const { state, addDocument, setUploadProgress, updateUploadProgress, setError, clearError } = useDocumentContext()
  const [isUploading, setIsUploading] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return

    clearError()
    setIsUploading(true)

    const progress: UploadProgress[] = acceptedFiles.map(file => ({
      filename: file.name,
      progress: 0,
      status: 'uploading'
    }))
    setUploadProgress(progress)

    try {
      const uploadedDocuments = await documentAPI.uploadDocuments(acceptedFiles)
      
      progress.forEach(p => {
        updateUploadProgress(p.filename, { status: 'completed', progress: 100 })
      })

      uploadedDocuments.forEach(doc => addDocument(doc))

      setTimeout(() => {
        setUploadProgress([])
      }, 3000)

    } catch (error) {
      const errorMessage = handleAPIError(error)
      setError(errorMessage)
      
      // Update progress to error
      progress.forEach(p => {
        updateUploadProgress(p.filename, { status: 'error', error: errorMessage })
      })
    } finally {
      setIsUploading(false)
    }
  }, [addDocument, setUploadProgress, updateUploadProgress, setError, clearError])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
    },
            maxSize: 10 * 1024 * 1024,
    multiple: true
  })

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files
    if (files) {
      onDrop(Array.from(files))
    }
  }

  const removeFile = (filename: string) => {
    updateUploadProgress(filename, { status: 'uploading', progress: 0 })
    setUploadProgress(state.uploadProgress.filter(p => p.filename !== filename))
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-5 w-5 text-green-500" />
      case 'error':
        return <AlertCircle className="h-5 w-5 text-red-500" />
      default:
        return <FileText className="h-5 w-5 text-blue-500" />
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-600 bg-green-50 border-green-200'
      case 'error':
        return 'text-red-600 bg-red-50 border-red-200'
      default:
        return 'text-blue-600 bg-blue-50 border-blue-200'
    }
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">Upload Legal Documents</h1>
        <p className="text-lg text-gray-600">
          Upload PDF and DOCX files to extract metadata and enable intelligent querying
        </p>
      </div>

      {/* Upload Area */}
      <div className="card mb-8">
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors duration-200 ${
            isDragActive
              ? 'border-primary-400 bg-primary-50'
              : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
          }`}
        >
          <input {...getInputProps()} />
          <input
            ref={fileInputRef}
            type="file"
            multiple
            accept=".pdf,.docx"
            onChange={handleFileSelect}
            className="hidden"
          />
          
          <Upload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
          <div className="text-lg font-medium text-gray-900 mb-2">
            {isDragActive ? 'Drop files here' : 'Drag & drop files here'}
          </div>
          <p className="text-gray-600 mb-4">
            or{' '}
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="text-primary-600 hover:text-primary-700 font-medium"
            >
              browse files
            </button>
          </p>
          <p className="text-sm text-gray-500">
            Supports PDF and DOCX files up to 10MB
          </p>
        </div>
      </div>

      {/* Error Display */}
      {state.error && (
        <div className="card mb-6 border-red-200 bg-red-50">
          <div className="flex items-center space-x-2">
            <AlertCircle className="h-5 w-5 text-red-500" />
            <span className="text-red-700">{state.error}</span>
            <button
              onClick={clearError}
              className="ml-auto text-red-500 hover:text-red-700"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}

      {/* Upload Progress */}
      {state.uploadProgress.length > 0 && (
        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Upload Progress</h3>
          <div className="space-y-3">
            {state.uploadProgress.map((file) => (
              <div
                key={file.filename}
                className={`flex items-center justify-between p-3 rounded-lg border ${getStatusColor(file.status)}`}
              >
                <div className="flex items-center space-x-3">
                  {getStatusIcon(file.status)}
                  <span className="font-medium">{file.filename}</span>
                </div>
                
                <div className="flex items-center space-x-3">
                  {file.status === 'uploading' && (
                    <div className="flex items-center space-x-2">
                      <div className="w-20 bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${file.progress}%` }}
                        />
                      </div>
                      <span className="text-sm">{file.progress}%</span>
                    </div>
                  )}
                  
                  {file.status === 'completed' && (
                    <span className="text-sm font-medium">Completed</span>
                  )}
                  
                  {file.status === 'error' && (
                    <div className="flex items-center space-x-2">
                      <span className="text-sm">{file.error}</span>
                      <button
                        onClick={() => removeFile(file.filename)}
                        className="text-red-500 hover:text-red-700"
                      >
                        <X className="h-4 w-4" />
                      </button>
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Document List */}
      {state.documents.length > 0 && (
        <div className="card mt-8">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Uploaded Documents</h3>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="table-header">Filename</th>
                  <th className="table-header">Type</th>
                  <th className="table-header">Agreement Type</th>
                  <th className="table-header">Jurisdiction</th>
                  <th className="table-header">Industry</th>
                  <th className="table-header">Confidence</th>
                  <th className="table-header">Status</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {state.documents.map((doc) => (
                  <tr key={doc.id} className="hover:bg-gray-50">
                    <td className="table-cell font-medium">{doc.filename}</td>
                    <td className="table-cell">{doc.file_type}</td>
                    <td className="table-cell">{doc.agreement_type || '-'}</td>
                    <td className="table-cell">{doc.governing_law || '-'}</td>
                    <td className="table-cell">{doc.industry || '-'}</td>
                    <td className="table-cell">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                        doc.confidence_score > 0.7
                          ? 'bg-green-100 text-green-800'
                          : doc.confidence_score > 0.4
                          ? 'bg-yellow-100 text-yellow-800'
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {Math.round(doc.confidence_score * 100)}%
                      </span>
                    </td>
                    <td className="table-cell">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                        doc.processing_status === 'completed'
                          ? 'bg-green-100 text-green-800'
                          : doc.processing_status === 'pending'
                          ? 'bg-yellow-100 text-yellow-800'
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {doc.processing_status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Loading State */}
      {isUploading && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
            <p className="text-gray-700">Processing documents...</p>
          </div>
        </div>
      )}
    </div>
  )
}

export default UploadPage
