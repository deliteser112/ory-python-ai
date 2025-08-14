export interface Document {
  id: number
  filename: string
  file_path: string
  file_size: number
  file_type: string
  agreement_type?: string
  governing_law?: string
  jurisdiction?: string
  geography?: string
  industry?: string
  raw_text: string
  confidence_score: number
  processing_status: string
  created_at: string
  updated_at?: string
}

export interface DocumentList {
  documents: Document[]
  total: number
}

export interface QueryRequest {
  question: string
}

export interface QueryResponse {
  results: any[]
  total_results: number
  query: string
}

export interface DashboardResponse {
  agreement_types: Record<string, number>
  jurisdictions: Record<string, number>
  industries: Record<string, number>
  total_documents: number
  processing_stats: Record<string, any>
}

export interface UploadProgress {
  filename: string
  progress: number
  status: 'uploading' | 'processing' | 'completed' | 'error'
  error?: string
}

export interface ChartData {
  labels: string[]
  datasets: {
    label: string
    data: number[]
    backgroundColor: string[]
  }[]
}

export interface ProcessingStats {
  status_breakdown: Record<string, number>
  file_type_breakdown: Record<string, number>
  average_confidence: number
  high_confidence_count: number
  high_confidence_percentage: number
}

export interface RecentActivity {
  filename: string
  agreement_type?: string
  governing_law?: string
  processing_status: string
  confidence_score: number
  created_at: string
  file_size_mb: number
}
