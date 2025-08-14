import React, { useState, useEffect } from 'react'
import { Search, Lightbulb, FileText, MapPin, Building, Scale } from 'lucide-react'
import { queryAPI, handleAPIError } from '../services/api'
import { QueryRequest, QueryResponse } from '../types'

const QueryPage: React.FC = () => {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<QueryResponse | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [suggestions, setSuggestions] = useState<any[]>([])
  const [patterns, setPatterns] = useState<any>(null)

  useEffect(() => {
    const loadQueryData = async () => {
      try {
        const [suggestionsData, patternsData] = await Promise.all([
          queryAPI.getQuerySuggestions(),
          queryAPI.getQueryPatterns()
        ])
        setSuggestions(suggestionsData.suggestions || [])
        setPatterns(patternsData)
      } catch (error) {
        console.error('Error loading query data:', error)
      }
    }
    loadQueryData()
  }, [])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!query.trim()) return

    setIsLoading(true)
    setError(null)
    setResults(null)

    try {
      const response = await queryAPI.processQuery({ question: query.trim() })
      setResults(response)
    } catch (error) {
      const errorMessage = handleAPIError(error)
      setError(errorMessage)
    } finally {
      setIsLoading(false)
    }
  }

  const handleSuggestionClick = (suggestion: string) => {
    setQuery(suggestion)
  }

  const getFieldIcon = (field: string) => {
    switch (field) {
      case 'agreement_type':
        return <FileText className="h-4 w-4" />
      case 'governing_law':
        return <Scale className="h-4 w-4" />
      case 'industry':
        return <Building className="h-4 w-4" />
      case 'geography':
        return <MapPin className="h-4 w-4" />
      default:
        return <FileText className="h-4 w-4" />
    }
  }

  const formatFieldValue = (value: any) => {
    if (value === null || value === undefined) return '-'
    if (typeof value === 'number') return value.toFixed(2)
    return value.toString()
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">Natural Language Query</h1>
        <p className="text-lg text-gray-600">
          Ask questions about your legal documents in plain English
        </p>
      </div>

      <div className="card mb-8">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="query" className="block text-sm font-medium text-gray-700 mb-2">
              Your Question
            </label>
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                id="query"
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g., Which agreements are governed by UAE law?"
                className="input-field pl-10 text-lg"
                disabled={isLoading}
              />
            </div>
          </div>
          <button
            type="submit"
            disabled={!query.trim() || isLoading}
            className="btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? 'Processing...' : 'Ask Question'}
          </button>
        </form>
      </div>

      {error && (
        <div className="card mb-6 border-red-200 bg-red-50">
          <div className="flex items-center space-x-2">
            <span className="text-red-700">{error}</span>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center">
            <Lightbulb className="h-5 w-5 text-yellow-500 mr-2" />
            Query Suggestions
          </h3>
          <div className="space-y-3">
            {suggestions.map((category, index) => (
              <div key={index}>
                <h4 className="font-medium text-gray-700 mb-2">{category.category}</h4>
                <div className="space-y-2">
                  {category.examples.map((example: string, exampleIndex: number) => (
                    <button
                      key={exampleIndex}
                      onClick={() => handleSuggestionClick(example)}
                      className="block w-full text-left text-sm text-gray-600 hover:text-primary-600 hover:bg-gray-50 p-2 rounded transition-colors duration-200"
                    >
                      {example}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Query Patterns</h3>
          <div className="space-y-3">
            {patterns && (
              <>
                <div>
                  <h4 className="font-medium text-gray-700 mb-2">Supported Query Types</h4>
                  <div className="flex flex-wrap gap-2">
                    {patterns.supported_query_types?.map((type: string) => (
                      <span
                        key={type}
                        className="px-2 py-1 bg-primary-100 text-primary-800 text-xs rounded-full"
                      >
                        {type}
                      </span>
                    ))}
                  </div>
                </div>
                <div>
                  <h4 className="font-medium text-gray-700 mb-2">Extracted Metadata</h4>
                  <div className="flex flex-wrap gap-2">
                    {patterns.extracted_metadata?.map((field: string) => (
                      <span
                        key={field}
                        className="px-2 py-1 bg-gray-100 text-gray-800 text-xs rounded-full"
                      >
                        {field}
                      </span>
                    ))}
                  </div>
                </div>
              </>
            )}
          </div>
        </div>
      </div>

      {results && (
        <div className="card">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-medium text-gray-900">Query Results</h3>
            <div className="text-sm text-gray-500">
              {results.total_results} result{results.total_results !== 1 ? 's' : ''} found
            </div>
          </div>

          {results.results.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="table-header">Document</th>
                    <th className="table-header">Agreement Type</th>
                    <th className="table-header">Governing Law</th>
                    <th className="table-header">Industry</th>
                    <th className="table-header">Geography</th>
                    <th className="table-header">Confidence</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {results.results.map((result, index) => (
                    <tr key={index} className="hover:bg-gray-50">
                      <td className="table-cell font-medium">{result.document}</td>
                      <td className="table-cell">
                        {result.agreement_type ? (
                          <span className="flex items-center space-x-2">
                            {getFieldIcon('agreement_type')}
                            <span>{result.agreement_type}</span>
                          </span>
                        ) : (
                          '-'
                        )}
                      </td>
                      <td className="table-cell">
                        {result.governing_law ? (
                          <span className="flex items-center space-x-2">
                            {getFieldIcon('governing_law')}
                            <span>{result.governing_law}</span>
                          </span>
                        ) : (
                          '-'
                        )}
                      </td>
                      <td className="table-cell">
                        {result.industry ? (
                          <span className="flex items-center space-x-2">
                            {getFieldIcon('industry')}
                            <span>{result.industry}</span>
                          </span>
                        ) : (
                          '-'
                        )}
                      </td>
                      <td className="table-cell">
                        {result.geography ? (
                          <span className="flex items-center space-x-2">
                            {getFieldIcon('geography')}
                            <span>{result.geography}</span>
                          </span>
                        ) : (
                          '-'
                        )}
                      </td>
                      <td className="table-cell">
                        {result.confidence_score !== undefined ? (
                          <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                            result.confidence_score > 0.7
                              ? 'bg-green-100 text-green-800'
                              : result.confidence_score > 0.4
                              ? 'bg-yellow-100 text-yellow-800'
                              : 'bg-red-100 text-red-800'
                          }`}>
                            {Math.round(result.confidence_score * 100)}%
                          </span>
                        ) : (
                          '-'
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              No results found for your query.
            </div>
          )}
        </div>
      )}

      {isLoading && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
            <p className="text-gray-700">Processing your query...</p>
          </div>
        </div>
      )}
    </div>
  )
}

export default QueryPage
