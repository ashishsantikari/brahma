import React from 'react'

export interface LayoutContainerProps extends React.HTMLAttributes<HTMLDivElement> {}

export const LayoutContainer: React.FC<LayoutContainerProps> = ({ children, className = '', ...props }) => (
  <div className={`min-h-screen bg-background ${className}`} {...props}>
    {children}
  </div>
)

export const LayoutHeader: React.FC<LayoutContainerProps> = ({ children, className = '', ...props }) => (
  <header className={`border-b ${className}`} {...props}>
    <div className="container mx-auto px-4 py-4">
      {children}
    </div>
  </header>
)

export const LayoutTitle: React.FC<React.HTMLAttributes<HTMLHeadingElement>> = ({ children, className = '', ...props }) => (
  <h1 className={`text-2xl font-bold ${className}`} {...props}>
    {children}
  </h1>
)

export const LayoutDescription: React.FC<React.HTMLAttributes<HTMLParagraphElement>> = ({ children, className = '', ...props }) => (
  <p className={`text-muted-foreground ${className}`} {...props}>
    {children}
  </p>
)

export const LayoutDashboard: React.FC<LayoutContainerProps> = ({ children, className = '', ...props }) => (
  <div className={`grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 p-6 ${className}`} {...props}>
    {children}
  </div>
)