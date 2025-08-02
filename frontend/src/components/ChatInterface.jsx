import React, { useState, useRef, useEffect } from 'react'
import { Send, Bot, User, Loader2 } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import './ChatInterface.css'

const ChatInterface = ({ messages, isLoading, onSendMessage }) => {
  const [input, setInput] = useState('')
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSubmit = (e) => {
    e.preventDefault()
    if (input.trim() && !isLoading) {
      onSendMessage(input.trim())
      setInput('')
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  const getAgentColor = (agent) => {
    const colors = {
      chat: '#007bff',
      research: '#28a745', 
      file: '#fd7e14',
      system: '#6c757d'
    }
    return colors[agent] || colors.system
  }

  const getAgentIcon = (agent) => {
    switch (agent) {
      case 'research': return '🔍'
      case 'file': return '📁'
      case 'chat': return '💬'
      default: return '🤖'
    }
  }

  return (
    <div className="chat-interface">
      <div className="messages-container">
        {messages.length === 0 && (
          <div className="welcome-message">
            <Bot size={48} className="welcome-icon" />
            <h2>Welcome to ERNEST</h2>
            <p>Your local AI assistant with specialized agents for different tasks:</p>
            <ul>
              <li><strong>Chat:</strong> General conversation and questions</li>
              <li><strong>Research:</strong> Web search and information gathering</li>
              <li><strong>Files:</strong> Safe file operations in your Documents folder</li>
            </ul>
            <p>Start by typing a message below!</p>
          </div>
        )}
        
        {messages.map((message, index) => (
          <div key={index} className={`message ${message.type}`}>
            <div className="message-avatar">
              {message.type === 'user' ? (
                <User size={20} />
              ) : (
                <Bot size={20} />
              )}
            </div>
            
            <div className="message-content">
              {message.type === 'assistant' && message.agent && (
                <div className="agent-indicator">
                  <span 
                    className="agent-badge"
                    style={{ backgroundColor: getAgentColor(message.agent) }}
                  >
                    {getAgentIcon(message.agent)} {message.agent}
                  </span>
                </div>
              )}
              
              <div className="message-text">
                {message.type === 'user' ? (
                  message.content
                ) : (
                  <ReactMarkdown>{message.content}</ReactMarkdown>
                )}
              </div>
              
              {message.error && (
                <div className="message-error">
                  Error: {message.error}
                </div>
              )}
            </div>
          </div>
        ))}
        
        {isLoading && (
          <div className="message assistant">
            <div className="message-avatar">
              <Bot size={20} />
            </div>
            <div className="message-content">
              <div className="typing-indicator">
                <Loader2 size={16} className="spinning" />
                <span>ERNEST is thinking...</span>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>
      
      <form className="input-form" onSubmit={handleSubmit}>
        <div className="input-container">
          <textarea
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your message... (Shift+Enter for new line)"
            className="message-input"
            rows={1}
            disabled={isLoading}
          />
          <button 
            type="submit" 
            className="send-button"
            disabled={!input.trim() || isLoading}
          >
            <Send size={20} />
          </button>
        </div>
      </form>
    </div>
  )
}

export default ChatInterface