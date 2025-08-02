import React, { useState, useEffect } from 'react'
import { Moon, Sun, Bot, User, Settings, History } from 'lucide-react'
import ChatInterface from './components/ChatInterface'
import Header from './components/Header'
import Sidebar from './components/Sidebar'
import { useTheme } from './hooks/useTheme'
import { useChat } from './hooks/useChat'
import './App.css'

function App() {
  const { theme, toggleTheme } = useTheme()
  const { 
    messages, 
    isLoading, 
    sendMessage, 
    clearSession,
    getHistory,
    searchHistory 
  } = useChat()
  
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [currentView, setCurrentView] = useState('chat')

  return (
    <div className="app" data-theme={theme}>
      <Header 
        theme={theme}
        toggleTheme={toggleTheme}
        toggleSidebar={() => setSidebarOpen(!sidebarOpen)}
      />
      
      <div className="app-body">
        <Sidebar 
          isOpen={sidebarOpen}
          onClose={() => setSidebarOpen(false)}
          currentView={currentView}
          onViewChange={setCurrentView}
          onClearSession={clearSession}
        />
        
        <main className="main-content">
          {currentView === 'chat' && (
            <ChatInterface 
              messages={messages}
              isLoading={isLoading}
              onSendMessage={sendMessage}
            />
          )}
          
          {currentView === 'history' && (
            <div className="history-view">
              <h2>Conversation History</h2>
              <p>History view coming soon...</p>
            </div>
          )}
          
          {currentView === 'settings' && (
            <div className="settings-view">
              <h2>Settings</h2>
              <p>Settings view coming soon...</p>
            </div>
          )}
        </main>
      </div>
    </div>
  )
}

export default App