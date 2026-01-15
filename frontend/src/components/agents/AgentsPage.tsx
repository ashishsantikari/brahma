import { Card, CardContent, CardDescription, CardHeader, CardTitle, Button } from '@/components/ui'
import { FileText, Users, Settings, Bot } from '@/components/ui'

export function AgentsPage() {
  const agents = [
    {
      id: 'resume-builder',
      name: 'Resume Builder',
      description: 'Creates tailored resumes using RAG and LaTeX templates',
      status: 'active',
      icon: FileText,
      lastRun: '2 minutes ago',
      totalRuns: 42,
      successRate: 95
    },
    {
      id: 'job-applier',
      name: 'Job Applier',
      description: 'Automatically applies to jobs using browser automation',
      status: 'active',
      icon: Users,
      lastRun: '5 minutes ago',
      totalRuns: 18,
      successRate: 78
    }
  ]

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold">Agents</h1>
          <p className="text-muted-foreground">
            Manage and monitor your AI agents
          </p>
        </div>
        <Button>
          <Bot className="mr-2 h-4 w-4" />
          Add New Agent
        </Button>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {agents.map((agent) => {
          const Icon = agent.icon
          
          return (
            <Card key={agent.id} className="relative">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <Icon className="h-8 w-8 text-primary" />
                    <div>
                      <CardTitle>{agent.name}</CardTitle>
                      <CardDescription>{agent.description}</CardDescription>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className={`w-2 h-2 rounded-full ${
                      agent.status === 'active' ? 'bg-green-500' : 'bg-gray-400'
                    }`}></div>
                    <span className="text-sm capitalize">{agent.status}</span>
                  </div>
                </div>
              </CardHeader>
              
              <CardContent>
                <div className="space-y-4">
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <p className="text-muted-foreground">Last Run</p>
                      <p className="font-medium">{agent.lastRun}</p>
                    </div>
                    <div>
                      <p className="text-muted-foreground">Total Runs</p>
                      <p className="font-medium">{agent.totalRuns}</p>
                    </div>
                    <div>
                      <p className="text-muted-foreground">Success Rate</p>
                      <p className="font-medium">{agent.successRate}%</p>
                    </div>
                    <div>
                      <p className="text-muted-foreground">Avg Runtime</p>
                      <p className="font-medium">2.3 min</p>
                    </div>
                  </div>
                  
                  <div className="flex space-x-2">
                    <Button className="flex-1">Run Agent</Button>
                    <Button variant="outline" size="icon">
                      <Settings className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          )
        })}
      </div>

      {/* Agent Configuration Section */}
      <Card>
        <CardHeader>
          <CardTitle>Agent Configuration</CardTitle>
          <CardDescription>
            Configure agent settings and parameters
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="text-center py-8 text-muted-foreground">
            <Settings className="mx-auto h-12 w-12 mb-4 opacity-50" />
            <p>Advanced configuration options coming soon</p>
            <Button variant="outline" className="mt-4">
              Configure Agents
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}