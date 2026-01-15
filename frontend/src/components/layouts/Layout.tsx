import { Link, useLocation } from 'react-router-dom'
import { LayoutContainer, LayoutHeader } from '@/components/ui'
import { TrendingUp, Users } from '@/components/ui'

interface NavigationItem {
  name: string
  href: string
  icon: React.FC<any>
}

export function Layout({ children }: { children: React.ReactNode }) {
  const location = useLocation()
  const navigation: NavigationItem[] = [
    { name: 'Dashboard', href: '/', icon: TrendingUp },
    { name: 'Agents', href: '/agents', icon: Users },
  ]


  return (
    <LayoutContainer>
      <LayoutHeader>
        <h1 className="text-2xl font-bold text-primary">My Agents</h1>
        <p className="text-sm text-muted-foreground">Personal AI Assistant</p>
      </LayoutHeader>
      
      <div className="flex flex-1 h-screen">
        <nav className="px-4 space-y-2 bg-card border-r">
          <div className="p-6">
            <h1 className="text-2xl font-bold text-primary">My Agents</h1>
            <p className="text-sm text-muted-foreground">Personal AI Assistant</p>
          </div>
          
          <div className="space-y-2">
            {navigation.map((item) => {
              const Icon = item.icon
              const isActive = location.pathname === item.href
              
              return (
                <Link
                  key={item.name}
                  to={item.href}
                  className={`flex items-center space-x-3 px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                    isActive
                      ? "bg-primary text-primary-foreground"
                      : "text-muted-foreground hover:text-foreground hover:bg-accent"
                  }`}
                >
                  <Icon className="h-5 w-5" />
                  <span>{item.name}</span>
                </Link>
              )
            })}
          </div>
        </nav>
        
        <main className="flex-1 p-6">
          {children}
        </main>
      </div>
    </LayoutContainer>
  )
}