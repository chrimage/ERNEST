import { useState, useCallback } from 'react'

const API_BASE = '/api'

export const useChat = () => {
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)

  const sendMessage = useCallback(async (message) => {
    if (!message.trim()) return

    // Add user message immediately
    const userMessage = {
      type: 'user',
      content: message,
      timestamp: new Date().toISOString()
    }
    
    setMessages(prev => [...prev, userMessage])
    setIsLoading(true)

    try {
      const response = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message }),
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const data = await response.json()
      
      // Add assistant response
      const assistantMessage = {
        type: 'assistant',
        content: data.response,
        agent: data.agent,
        success: data.success,
        metadata: data.metadata,
        routing: data.routing,
        error: data.error,
        timestamp: new Date().toISOString()
      }

      setMessages(prev => [...prev, assistantMessage])

    } catch (error) {
      console.error('Error sending message:', error)
      
      // Add error message
      const errorMessage = {
        type: 'assistant',
        content: 'Sorry, I encountered an error while processing your message. Please try again.',
        agent: 'system',
        success: false,
        error: error.message,
        timestamp: new Date().toISOString()
      }

      setMessages(prev => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }, [])

  const clearSession = useCallback(async () => {
    try {
      await fetch(`${API_BASE}/clear-session`, {
        method: 'POST',
      })
      setMessages([])
    } catch (error) {
      console.error('Error clearing session:', error)
    }
  }, [])

  const getHistory = useCallback(async (limit = 20) => {
    try {
      const response = await fetch(`${API_BASE}/history?limit=${limit}`)
      if (!response.ok) throw new Error('Failed to fetch history')
      const data = await response.json()
      return data.conversations
    } catch (error) {
      console.error('Error fetching history:', error)
      return []
    }
  }, [])

  const searchHistory = useCallback(async (query, limit = 5) => {
    try {
      const response = await fetch(`${API_BASE}/search?q=${encodeURIComponent(query)}&limit=${limit}`)
      if (!response.ok) throw new Error('Failed to search history')
      const data = await response.json()
      return data.results
    } catch (error) {
      console.error('Error searching history:', error)
      return []
    }
  }, [])

  return {
    messages,
    isLoading,
    sendMessage,
    clearSession,
    getHistory,
    searchHistory
  }
}