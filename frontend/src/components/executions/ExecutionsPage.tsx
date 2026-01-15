import { Card, CardContent, CardDescription, CardHeader, CardTitle, Button } from '@/components/ui'
import { Search, Filter, Download, Eye, PlayCircle } from '@/components/ui'

export function ExecutionsPage() {
  const executions = [
    {
      id: '1',
      agentType: 'resume-builder',
      status: 'completed',
      createdAt: '2024-01-14T10:30:00Z',
      completedAt: '2024-01-14T10:32:30Z',
      progress: 100,
      input: { job_description: 'Google SDE position', candidate_id: '123' },
      output: { resume_generated: true, judge_score: 87 }
    },
    {
      id: '2',
      agentType: 'job-applier',
      status: 'running',
      createdAt: '2024-01-14T10:25:00Z',
      progress: 65,
      input: { job_url: 'https://meta.com/careers/123', candidate_id: '123' },
      output: null
    },
    {
      id: '3',
      agentType: 'resume-builder',
      status: 'failed',
      createdAt: '2024-01-14T09:45:00Z',
      completedAt: '2024-01-14T09:47:12Z',
      progress: 45,
      input: { job_description: 'Startup backend role', candidate_id: '456' },
      output: null,
      error: 'LaTeX compilation failed: Missing required packages'
    }
  ]

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed': return 'text-green-600'
      case 'running': return 'text-blue-600'
      case 'failed': return 'text-red-600'
      case 'pending': return 'text-yellow-600'
      default: return 'text-gray-600'
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed': return '✓'
      case 'running': return '⟳'
      case 'failed': return '✗'
      case 'pending': return '⏳'
      default: return '?'
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold">Executions</h1>
          <p className="text-muted-foreground">
            Monitor and manage agent execution history
          </p>
        </div>
        <div className="flex space-x-2">
          <Button variant="outline">
            <Filter className="mr-2 h-4 w-4" />
            Filter
          </Button>
          <Button variant="outline">
            <Search className="mr-2 h-4 w-4" />
            Search
          </Button>
        </div>
      </div>

      {/* Execution Stats */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">Total Executions</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">156</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">Success Rate</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">87%</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">Currently Running</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-600">3</div>
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">Avg Runtime</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">2.3m</div>
          </CardContent>
        </Card>
      </div>

      {/* Executions List */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Executions</CardTitle>
          <CardDescription>
            Latest agent executions with real-time status updates
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {executions.map((execution) => (
              <div key={execution.id} className="border rounded-lg p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <div className={`w-8 h-8 rounded-full flex items-center justify-center text-white text-sm font-bold ${getStatusColor(execution.status)}`}>
                      {getStatusIcon(execution.status)}
                    </div>
                    <div>
                      <p className="font-medium">
                        {execution.agentType === 'resume-builder' ? 'Resume Builder' : 'Job Applier'} 
                        <span className="text-sm text-muted-foreground ml-2">#{execution.id}</span>
                      </p>
                      <p className="text-sm text-muted-foreground">
                        Started {new Date(execution.createdAt).toLocaleString()}
                      </p>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-4">
                    <span className={`text-sm font-medium capitalize ${getStatusColor(execution.status)}`}>
                      {execution.status}
                    </span>
                    
                    {execution.status === 'running' && (
                      <div className="w-32">
                        <div className="bg-gray-200 rounded-full h-2">
                          <div 
                            className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                            style={{ width: `${execution.progress}%` }}
                          ></div>
                        </div>
                        <p className="text-xs text-muted-foreground mt-1">{execution.progress}%</p>
                      </div>
                    )}
                    
                    <div className="flex space-x-2">
                      <Button variant="outline" size="sm">
                        <Eye className="h-4 w-4" />
                      </Button>
                      
                      {execution.status === 'completed' && (
                        <Button variant="outline" size="sm">
                          <Download className="h-4 w-4" />
                        </Button>
                      )}
                      
                      {execution.status === 'failed' && (
                        <Button variant="outline" size="sm">
                          <PlayCircle className="h-4 w-4" />
                        </Button>
                      )}
                    </div>
                  </div>
                </div>
                
                {execution.error && (
                  <div className="bg-red-50 border border-red-200 rounded-md p-3">
                    <p className="text-sm text-red-800">{execution.error}</p>
                  </div>
                )}
                
                {execution.output && (
                  <div className="bg-green-50 border border-green-200 rounded-md p-3">
                    <p className="text-sm text-green-800">
                      Resume generated successfully | Judge Score: {execution.output.judge_score}
                    </p>
                  </div>
                )}
                
                <div className="text-sm text-muted-foreground">
                  <strong>Input:</strong> {JSON.stringify(execution.input, null, 2)}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}