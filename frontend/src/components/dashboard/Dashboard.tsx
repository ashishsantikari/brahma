import { Card, CardDescription, CardHeader, CardTitle, CardContent } from '@/components/ui'
import { FileText, TrendingUp, Clock } from '@/components/ui'
import { useHealthCheck, useExecutions } from '@/hooks/useApi'

export function Dashboard() {
  const { data: healthData, loading: healthLoading } = useHealthCheck();
  const { data: executions, loading: executionsLoading } = useExecutions();

  // Calculate stats from real data
  const totalExecutions = executions?.length || 0;
  const runningExecutions = executions?.filter(e => e.status === 'running').length || 0;
  const successRate = executions && executions?.length > 0
    ? Math.round((executions.filter(e => e.status === 'completed').length / executions.length) * 100)
    : 0;

  return (
    <div className="space-y-6">
      {/* Stats Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Executions</CardTitle>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{executionsLoading ? "..." : totalExecutions}</div>
            <p className="text-xs text-muted-foreground">
              Total executions
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Running</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-600">{executionsLoading ? "..." : runningExecutions}</div>
            <p className="text-xs text-muted-foreground">
              Currently running
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Success Rate</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{executionsLoading ? "..." : successRate}%</div>
            <p className="text-xs text-muted-foreground">
              Success rate
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">LM Studio Models</CardTitle>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{healthLoading ? "..." : (healthData?.summary?.loaded_models || 0)}</div>
            <p className="text-xs text-muted-foreground">
              Models loaded
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Health Status */}
      <Card>
        <CardHeader>
          <CardTitle>System Health</CardTitle>
          <CardDescription>LM Studio, databases, and overall system status</CardDescription>
        </CardHeader>
        <CardContent>
          {healthLoading ? (
            <div className="text-center py-8">
              <Clock className="mx-auto h-12 w-12 mb-4 opacity-50 animate-pulse" />
              <p className="text-muted-foreground">Loading system health...</p>
            </div>
          ) : healthData ? (
            <div className="space-y-6">
              {/* Overall Status */}
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-muted-foreground">Overall Status</p>
                  <p className={`font-medium ${healthData.status === 'healthy' ? 'text-green-600' : 'text-red-600'}`}>
                    {healthData.status}
                  </p>
                </div>
                <div>
                  <p className="text-muted-foreground">LM Studio</p>
                  <p className="font-medium">{healthData.lmstudio_status || 'Unknown'}</p>
                </div>
              </div>

              {/* LM Studio Details */}
              {healthData.summary && (
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <p className="text-muted-foreground">Models Loaded</p>
                    <p className="font-medium">{healthData.summary.loaded_models}/{healthData.summary.total_models}</p>
                  </div>
                  <div>
                    <p className="text-muted-foreground">Healthy Models</p>
                    <p className="font-medium text-green-600">{healthData.summary.healthy_models}</p>
                  </div>
                </div>
              )}

              {/* Database Health */}
              {healthData.database_health && (
                <div className="border-t pt-4">
                  <h4 className="text-sm font-medium mb-3">Database Health</h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {/* SQLite */}
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <p className="text-sm text-muted-foreground">SQLite Database</p>
                        <div className={`w-2 h-2 rounded-full ${
                          healthData.database_health.sqlite.status === 'healthy'
                            ? 'bg-green-500'
                            : 'bg-red-500'
                        }`} />
                      </div>
                      <div className="text-xs text-muted-foreground space-y-1">
                        <p>Status: <span className={`font-medium ${
                          healthData.database_health.sqlite.status === 'healthy'
                            ? 'text-green-600'
                            : 'text-red-600'
                        }`}>
                          {healthData.database_health.sqlite.status}
                        </span></p>
                        {healthData.database_health.sqlite.details.response_time && (
                          <p>Response: {(healthData.database_health.sqlite.details.response_time * 1000).toFixed(1)}ms</p>
                        )}
                        {healthData.database_health.sqlite.details.candidates_count !== undefined && (
                          <p>Candidates: {healthData.database_health.sqlite.details.candidates_count}</p>
                        )}
                        {healthData.database_health.sqlite.details.executions_count !== undefined && (
                          <p>Executions: {healthData.database_health.sqlite.details.executions_count}</p>
                        )}
                      </div>
                    </div>

                    {/* ChromaDB */}
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <p className="text-sm text-muted-foreground">ChromaDB (Vectors)</p>
                        <div className={`w-2 h-2 rounded-full ${
                          healthData.database_health.chromadb.status === 'healthy'
                            ? 'bg-green-500'
                            : 'bg-red-500'
                        }`} />
                      </div>
                      <div className="text-xs text-muted-foreground space-y-1">
                        <p>Status: <span className={`font-medium ${
                          healthData.database_health.chromadb.status === 'healthy'
                            ? 'text-green-600'
                            : 'text-red-600'
                        }`}>
                          {healthData.database_health.chromadb.status}
                        </span></p>
                        {healthData.database_health.chromadb.details.response_time && (
                          <p>Response: {(healthData.database_health.chromadb.details.response_time * 1000).toFixed(1)}ms</p>
                        )}
                        <p className="text-xs">{healthData.database_health.chromadb.details.collections_status}</p>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="text-center py-8">
              <div className="w-4 h-4 bg-red-500 rounded-full mx-auto mb-4"></div>
              <p className="text-red-600">Failed to load system health</p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}