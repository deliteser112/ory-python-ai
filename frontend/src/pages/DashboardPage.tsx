import React, { useState, useEffect } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, LineChart, Line } from 'recharts'
import { BarChart3, FileText, MapPin, Building, TrendingUp, Activity, CheckCircle, AlertCircle } from 'lucide-react'
import { dashboardAPI, handleAPIError } from '../services/api'
import { DashboardResponse, ChartData, ProcessingStats, RecentActivity } from '../types'

const DashboardPage: React.FC = () => {
  const [dashboardData, setDashboardData] = useState<DashboardResponse | null>(null)
  const [chartData, setChartData] = useState<{
    agreementTypes: ChartData | null
    jurisdictions: ChartData | null
    industries: ChartData | null
    confidenceDistribution: ChartData | null
  }>({
    agreementTypes: null,
    jurisdictions: null,
    industries: null,
    confidenceDistribution: null
  })
  const [processingStats, setProcessingStats] = useState<ProcessingStats | null>(null)
  const [recentActivity, setRecentActivity] = useState<RecentActivity[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const loadDashboardData = async () => {
      try {
        setIsLoading(true)
        setError(null)

        const [
          dashboard,
          agreementTypesChart,
          jurisdictionsChart,
          industriesChart,
          confidenceChart,
          processing,
          activity
        ] = await Promise.all([
          dashboardAPI.getDashboardData(),
          dashboardAPI.getAgreementTypeChartData(),
          dashboardAPI.getJurisdictionChartData(),
          dashboardAPI.getIndustryChartData(),
          dashboardAPI.getConfidenceDistributionChartData(),
          dashboardAPI.getProcessingStats(),
          dashboardAPI.getRecentActivity()
        ])

        setDashboardData(dashboard)
        setChartData({
          agreementTypes: agreementTypesChart,
          jurisdictions: jurisdictionsChart,
          industries: industriesChart,
          confidenceDistribution: confidenceChart
        })
        setProcessingStats(processing.processing_statistics)
        setRecentActivity(activity.recent_activity || [])
      } catch (error) {
        const errorMessage = handleAPIError(error)
        setError(errorMessage)
      } finally {
        setIsLoading(false)
      }
    }

    loadDashboardData()
  }, [])

  const COLORS = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#06B6D4', '#84CC16', '#F97316']

  const StatCard: React.FC<{ title: string; value: string | number; icon: React.ReactNode; color: string }> = ({ title, value, icon, color }) => (
    <div className="card">
      <div className="flex items-center">
        <div className={`p-3 rounded-lg ${color} mr-4`}>
          {icon}
        </div>
        <div>
          <p className="text-sm font-medium text-gray-600">{title}</p>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
        </div>
      </div>
    </div>
  )

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
          <p className="text-gray-700">Loading dashboard...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="card border-red-200 bg-red-50">
        <div className="flex items-center space-x-2">
          <AlertCircle className="h-5 w-5 text-red-500" />
          <span className="text-red-700">{error}</span>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">Legal Intel Dashboard</h1>
        <p className="text-lg text-gray-600">
          Insights and analytics from your legal document collection
        </p>
      </div>

              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard
          title="Total Documents"
          value={dashboardData?.total_documents || 0}
          icon={<FileText className="h-6 w-6 text-white" />}
          color="bg-blue-500"
        />
        <StatCard
          title="Agreement Types"
          value={Object.keys(dashboardData?.agreement_types || {}).length}
          icon={<BarChart3 className="h-6 w-6 text-white" />}
          color="bg-green-500"
        />
        <StatCard
          title="Jurisdictions"
          value={Object.keys(dashboardData?.jurisdictions || {}).length}
          icon={<MapPin className="h-6 w-6 text-white" />}
          color="bg-purple-500"
        />
        <StatCard
          title="Industries"
          value={Object.keys(dashboardData?.industries || {}).length}
          icon={<Building className="h-6 w-6 text-white" />}
          color="bg-orange-500"
        />
      </div>

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Agreement Types Distribution</h3>
          {chartData.agreementTypes && chartData.agreementTypes.labels.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={chartData.agreementTypes.labels.map((label, index) => ({
                name: label,
                value: chartData.agreementTypes!.datasets[0].data[index]
              }))}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#3B82F6" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="text-center py-16 text-gray-500">
              No agreement type data available
            </div>
          )}
        </div>

        {/* Jurisdictions Chart */}
        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Jurisdictions Distribution</h3>
          {chartData.jurisdictions && chartData.jurisdictions.labels.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={chartData.jurisdictions.labels.map((label, index) => ({
                    name: label,
                    value: chartData.jurisdictions!.datasets[0].data[index]
                  }))}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {chartData.jurisdictions.labels.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="text-center py-16 text-gray-500">
              No jurisdiction data available
            </div>
          )}
        </div>

        {/* Industries Chart */}
        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Industries Distribution</h3>
          {chartData.industries && chartData.industries.labels.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={chartData.industries.labels.map((label, index) => ({
                name: label,
                value: chartData.industries!.datasets[0].data[index]
              }))}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#10B981" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="text-center py-16 text-gray-500">
              No industry data available
            </div>
          )}
        </div>

        {/* Confidence Distribution Chart */}
        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4">Confidence Score Distribution</h3>
          {chartData.confidenceDistribution && chartData.confidenceDistribution.labels.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={chartData.confidenceDistribution.labels.map((label, index) => ({
                name: label,
                value: chartData.confidenceDistribution!.datasets[0].data[index]
              }))}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="value" fill="#F59E0B" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="text-center py-16 text-gray-500">
              No confidence data available
            </div>
          )}
        </div>
      </div>

      {/* Processing Stats and Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Processing Statistics */}
        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center">
            <Activity className="h-5 w-5 text-blue-500 mr-2" />
            Processing Statistics
          </h3>
          {processingStats ? (
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Average Confidence</span>
                <span className="font-medium">{processingStats.average_confidence}%</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">High Confidence (&gt;70%)</span>
                <span className="font-medium">{processingStats.high_confidence_percentage}%</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">High Confidence Count</span>
                <span className="font-medium">{processingStats.high_confidence_count}</span>
              </div>
              {processingStats.status_breakdown && (
                <div className="pt-4 border-t border-gray-200">
                  <h4 className="font-medium text-gray-700 mb-2">Status Breakdown</h4>
                  <div className="space-y-2">
                    {Object.entries(processingStats.status_breakdown).map(([status, count]) => (
                      <div key={status} className="flex justify-between items-center">
                        <span className="text-sm text-gray-600 capitalize">{status}</span>
                        <span className="font-medium">{count}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              No processing statistics available
            </div>
          )}
        </div>

        {/* Recent Activity */}
        <div className="card">
          <h3 className="text-lg font-medium text-gray-900 mb-4 flex items-center">
            <TrendingUp className="h-5 w-5 text-green-500 mr-2" />
            Recent Activity
          </h3>
          {recentActivity.length > 0 ? (
            <div className="space-y-3">
              {recentActivity.slice(0, 5).map((activity, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="flex items-center space-x-3">
                    <div className="p-2 bg-blue-100 rounded-lg">
                      <FileText className="h-4 w-4 text-blue-600" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-900">{activity.filename}</p>
                      <p className="text-xs text-gray-500">
                        {activity.agreement_type || 'Unknown type'} • {activity.file_size_mb}MB
                      </p>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className={`px-2 py-1 rounded-full text-xs font-medium ${
                      activity.confidence_score > 0.7
                        ? 'bg-green-100 text-green-800'
                        : activity.confidence_score > 0.4
                        ? 'bg-yellow-100 text-yellow-800'
                        : 'bg-red-100 text-red-800'
                    }`}>
                      {Math.round(activity.confidence_score * 100)}%
                    </div>
                    <p className="text-xs text-gray-500 mt-1">
                      {new Date(activity.created_at).toLocaleDateString()}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              No recent activity available
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default DashboardPage
