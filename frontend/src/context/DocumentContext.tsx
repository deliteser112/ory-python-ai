import React, { createContext, useContext, useReducer, ReactNode } from 'react'
import { Document, UploadProgress } from '../types'

interface DocumentState {
  documents: Document[]
  uploadProgress: UploadProgress[]
  isLoading: boolean
  error: string | null
}

type DocumentAction =
  | { type: 'SET_DOCUMENTS'; payload: Document[] }
  | { type: 'ADD_DOCUMENT'; payload: Document }
  | { type: 'UPDATE_DOCUMENT'; payload: Document }
  | { type: 'DELETE_DOCUMENT'; payload: number }
  | { type: 'SET_UPLOAD_PROGRESS'; payload: UploadProgress[] }
  | { type: 'UPDATE_UPLOAD_PROGRESS'; payload: { filename: string; updates: Partial<UploadProgress> } }
  | { type: 'SET_LOADING'; payload: boolean }
  | { type: 'SET_ERROR'; payload: string | null }
  | { type: 'CLEAR_ERROR' }

const initialState: DocumentState = {
  documents: [],
  uploadProgress: [],
  isLoading: false,
  error: null,
}

function documentReducer(state: DocumentState, action: DocumentAction): DocumentState {
  switch (action.type) {
    case 'SET_DOCUMENTS':
      return { ...state, documents: action.payload }
    
    case 'ADD_DOCUMENT':
      return { ...state, documents: [...state.documents, action.payload] }
    
    case 'UPDATE_DOCUMENT':
      return {
        ...state,
        documents: state.documents.map(doc =>
          doc.id === action.payload.id ? action.payload : doc
        ),
      }
    
    case 'DELETE_DOCUMENT':
      return {
        ...state,
        documents: state.documents.filter(doc => doc.id !== action.payload),
      }
    
    case 'SET_UPLOAD_PROGRESS':
      return { ...state, uploadProgress: action.payload }
    
    case 'UPDATE_UPLOAD_PROGRESS':
      return {
        ...state,
        uploadProgress: state.uploadProgress.map(progress =>
          progress.filename === action.payload.filename
            ? { ...progress, ...action.payload.updates }
            : progress
        ),
      }
    
    case 'SET_LOADING':
      return { ...state, isLoading: action.payload }
    
    case 'SET_ERROR':
      return { ...state, error: action.payload }
    
    case 'CLEAR_ERROR':
      return { ...state, error: null }
    
    default:
      return state
  }
}

interface DocumentContextType {
  state: DocumentState
  dispatch: React.Dispatch<DocumentAction>
  addDocument: (document: Document) => void
  updateDocument: (document: Document) => void
  deleteDocument: (id: number) => void
  setDocuments: (documents: Document[]) => void
  setUploadProgress: (progress: UploadProgress[]) => void
  updateUploadProgress: (filename: string, updates: Partial<UploadProgress>) => void
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
  clearError: () => void
}

const DocumentContext = createContext<DocumentContextType | undefined>(undefined)

export function DocumentProvider({ children }: { children: ReactNode }) {
  const [state, dispatch] = useReducer(documentReducer, initialState)

  const addDocument = (document: Document) => {
    dispatch({ type: 'ADD_DOCUMENT', payload: document })
  }

  const updateDocument = (document: Document) => {
    dispatch({ type: 'UPDATE_DOCUMENT', payload: document })
  }

  const deleteDocument = (id: number) => {
    dispatch({ type: 'DELETE_DOCUMENT', payload: id })
  }

  const setDocuments = (documents: Document[]) => {
    dispatch({ type: 'SET_DOCUMENTS', payload: documents })
  }

  const setUploadProgress = (progress: UploadProgress[]) => {
    dispatch({ type: 'SET_UPLOAD_PROGRESS', payload: progress })
  }

  const updateUploadProgress = (filename: string, updates: Partial<UploadProgress>) => {
    dispatch({ type: 'UPDATE_UPLOAD_PROGRESS', payload: { filename, updates } })
  }

  const setLoading = (loading: boolean) => {
    dispatch({ type: 'SET_LOADING', payload: loading })
  }

  const setError = (error: string | null) => {
    dispatch({ type: 'SET_ERROR', payload: error })
  }

  const clearError = () => {
    dispatch({ type: 'CLEAR_ERROR' })
  }

  const value: DocumentContextType = {
    state,
    dispatch,
    addDocument,
    updateDocument,
    deleteDocument,
    setDocuments,
    setUploadProgress,
    updateUploadProgress,
    setLoading,
    setError,
    clearError,
  }

  return (
    <DocumentContext.Provider value={value}>
      {children}
    </DocumentContext.Provider>
  )
}

export function useDocumentContext() {
  const context = useContext(DocumentContext)
  if (context === undefined) {
    throw new Error('useDocumentContext must be used within a DocumentProvider')
  }
  return context
}
