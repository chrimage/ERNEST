import React from 'react'
import { MessageCircle, History, Settings, Trash2, X } from 'lucide-react'
import './Sidebar.css'

const Sidebar = ({ isOpen, onClose, currentView, onViewChange, onClearSession }) => {
  const menuItems = [
    { id: 'chat', label: 'Chat', icon: MessageCircle },
    { id: 'history', label: 'History', icon: History },
    { id: 'settings', label: 'Settings', icon: Settings },
  ]

  const handleClearSession = () => {
    if (window.confirm('Clear current session? This will remove the conversation context but keep your history.')) {
      onClearSession()
    }
  }

  return (
    <>
      {isOpen && <div className="sidebar-overlay" onClick={onClose} />}
      
      <div className={`sidebar ${isOpen ? 'sidebar-open' : ''}`}>
        <div className="sidebar-header">
          <h3>ERNEST</h3>
          <button className="sidebar-close" onClick={onClose}>
            <X size={20} />
          </button>
        </div>
        
        <nav className="sidebar-nav">
          {menuItems.map(item => {
            const IconComponent = item.icon
            return (
              <button
                key={item.id}
                className={`nav-item ${currentView === item.id ? 'nav-item-active' : ''}`}
                onClick={() => {
                  onViewChange(item.id)
                  onClose()
                }}
              >
                <IconComponent size={18} />
                <span>{item.label}</span>
              </button>
            )
          })}
        </nav>
        
        <div className="sidebar-footer">
          <button 
            className="clear-session-btn"
            onClick={handleClearSession}
          >
            <Trash2 size={16} />
            Clear Session
          </button>
        </div>
      </div>
    </>
  )
}

export default Sidebar