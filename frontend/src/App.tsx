import { Routes, Route } from 'react-router-dom'
import { Layout } from '@/components/layouts/Layout'
import { Dashboard } from '@/components/dashboard/Dashboard'
import { AgentsPage } from '@/components/agents/AgentsPage'
import { ExecutionsPage } from '@/components/executions/ExecutionsPage'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/agents" element={<AgentsPage />} />
        <Route path="/executions" element={<ExecutionsPage />} />
      </Routes>
    </Layout>
  )
}

export default App