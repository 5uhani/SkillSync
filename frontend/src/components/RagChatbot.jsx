import React, { useState, useRef, useEffect } from 'react'
import api from '../services/api.js'
import { useAuth } from '../context/AuthContext.jsx'

const PROMPT_SUGGESTIONS = [
  'What are my current skill gaps?',
  'Find available SME mentors for Cloud Security',
  'Recommend courses for Kubernetes & Cloud',
  'What are top industry market trends for 2026?',
  'How do I request a live training session?'
]

export default function RagChatbot() {
  const { user } = useAuth()
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState([
    {
      id: 'init-1',
      sender: 'ai',
      text: `Hello ${user?.full_name || 'there'}! I am **SkillSync AI**, your enterprise intelligence & skill-development advisor. Ask me anything about your current skills, project requirements, faculty mentors, or 2026 market trends.`,
      sources: [],
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    if (isOpen) {
      scrollToBottom()
    }
  }, [messages, isOpen])

  const handleSend = async (textToSend) => {
    const query = (textToSend || input).trim()
    if (!query || loading) return

    const userMsg = {
      id: `u-${Date.now()}`,
      sender: 'user',
      text: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }

    setMessages((prev) => [...prev, userMsg])
    setInput('')
    setLoading(true)

    // Build recent conversation context for RAG
    const conversationHistory = messages.slice(-4).map((m) => ({
      role: m.sender === 'user' ? 'user' : 'assistant',
      content: m.text
    }))

    try {
      const res = await api.chat.ask({
        question: query,
        conversation: conversationHistory,
        n_results: 4
      })

      if (res && res.success) {
        const aiMsg = {
          id: `ai-${Date.now()}`,
          sender: 'ai',
          text: res.answer || 'I could not find an answer in the current knowledge base.',
          sources: res.sources || [],
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
        setMessages((prev) => [...prev, aiMsg])
      } else {
        throw new Error(res?.message || 'Chat service query failed')
      }
    } catch (err) {
      const errorMsg = {
        id: `err-${Date.now()}`,
        sender: 'ai',
        text: `⚠️ ${err?.message || 'Unable to query AI Intelligence pipeline. Please ensure the backend is running.'}`,
        sources: [],
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }
      setMessages((prev) => [...prev, errorMsg])
    } finally {
      setLoading(false)
    }
  }

  // Format markdown bold, headers, and bullet lists
  const renderFormattedText = (text) => {
    if (!text) return ''
    const lines = text.split('\n')
    return lines.map((line, idx) => {
      // Header formatting
      if (line.startsWith('### ')) {
        return (
          <h4 key={idx} className="font-bold text-sm text-indigo-300 mt-2 mb-1">
            {line.replace('### ', '')}
          </h4>
        )
      }
      if (line.startsWith('## ')) {
        return (
          <h3 key={idx} className="font-bold text-sm text-indigo-200 mt-2 mb-1">
            {line.replace('## ', '')}
          </h3>
        )
      }

      // Bold and inline formatting
      const parts = line.split(/(\*\*.*?\*\*)/g)
      const isBullet = line.startsWith('- ') || line.startsWith('• ') || /^\d+\.\s/.test(line)

      return (
        <p
          key={idx}
          className={`${
            isBullet ? 'ml-2 my-1 text-slate-200 flex items-start gap-1.5' : 'my-1 text-slate-100'
          }`}
        >
          {isBullet && <span className="text-indigo-400 font-bold shrink-0">•</span>}
          <span>
            {parts.map((p, pIdx) => {
              if (p.startsWith('**') && p.endsWith('**')) {
                return (
                  <strong key={pIdx} className="font-bold text-white tracking-wide">
                    {p.slice(2, -2)}
                  </strong>
                )
              }
              return isBullet ? p.replace(/^[-•]\s+|\d+\.\s+/, '') : p
            })}
          </span>
        </p>
      )
    })
  }

  return (
    <div className="fixed bottom-6 right-6 z-50">
      {/* Floating Toggle Launcher */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className="group relative flex items-center gap-3 bg-gradient-to-r from-indigo-600 to-violet-600 hover:from-indigo-500 hover:to-violet-500 text-white px-5 py-3.5 rounded-full shadow-[0_8px_30px_rgba(79,70,229,0.45)] transition-all duration-300 hover:scale-105 active:scale-95 border border-indigo-400/40"
          aria-label="Open SkillSync AI Assistant"
        >
          <div className="relative flex items-center justify-center">
            <span className="flex h-3 w-3 absolute -top-1 -right-1">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
            </span>
            <span className="text-lg">✦</span>
          </div>
          <span className="font-bold text-sm tracking-wide hidden sm:inline text-white">Ask SkillSync AI</span>
        </button>
      )}

      {/* Chat Window */}
      {isOpen && (
        <div className="w-[92vw] sm:w-[440px] h-[600px] max-h-[85vh] bg-[#0d1222] border border-[#273256] rounded-2xl shadow-[0_20px_60px_rgba(0,0,0,0.85)] flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-200">
          {/* Header */}
          <div className="p-4 bg-[#141b30] border-b border-[#273256] flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-indigo-600 to-sky-400 flex items-center justify-center text-white font-black text-base shadow-md">
                ✦
              </div>
              <div>
                <h3 className="font-bold text-sm text-white flex items-center gap-2">
                  SkillSync AI
                  <span className="text-[10px] uppercase tracking-wider font-extrabold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-400 border border-emerald-500/40">
                    Live RAG
                  </span>
                </h3>
                <p className="text-[11px] text-slate-400 font-medium">Hybrid Database + Semantic Intelligence</p>
              </div>
            </div>
            <div className="flex items-center gap-1.5">
              <button
                onClick={() => setMessages([messages[0]])}
                title="Clear conversation"
                className="px-2.5 py-1 text-slate-300 hover:text-white hover:bg-white/10 rounded-lg transition-colors text-xs font-medium border border-transparent hover:border-slate-600"
              >
                Clear
              </button>
              <button
                onClick={() => setIsOpen(false)}
                title="Close chat"
                className="p-1.5 text-slate-400 hover:text-white hover:bg-white/10 rounded-lg transition-colors"
              >
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>

          {/* Messages Body */}
          <div className="flex-1 p-4 overflow-y-auto space-y-4 text-xs bg-[#090d19]">
            {messages.map((m) => (
              <div
                key={m.id}
                className={`flex flex-col ${m.sender === 'user' ? 'items-end' : 'items-start'}`}
              >
                <div
                  className={`max-w-[88%] rounded-2xl px-4 py-3 shadow-md leading-relaxed ${
                    m.sender === 'user'
                      ? 'bg-gradient-to-r from-indigo-600 to-indigo-500 text-white rounded-br-none border border-indigo-400/30'
                      : 'bg-[#161d33] border border-[#2b365c] text-slate-100 rounded-bl-none'
                  }`}
                >
                  {renderFormattedText(m.text)}

                  {/* Sources tag list if available */}
                  {m.sources && m.sources.length > 0 && (
                    <div className="mt-3 pt-2.5 border-t border-[#2b365c] text-[10px] text-slate-400">
                      <span className="font-bold text-indigo-300 block mb-1">Grounding References:</span>
                      <div className="flex flex-wrap gap-1">
                        {m.sources.map((s, idx) => (
                          <span
                            key={idx}
                            className="inline-block bg-[#0f1424] text-slate-300 px-2 py-0.5 rounded border border-[#273256]"
                          >
                            {typeof s === 'string' ? s : s.title || s.source}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
                <span className="text-[10px] text-slate-500 mt-1 px-1 font-medium">{m.timestamp}</span>
              </div>
            ))}

            {loading && (
              <div className="flex items-center gap-2.5 text-slate-300 bg-[#161d33] border border-[#2b365c] rounded-xl px-3.5 py-2.5 w-fit shadow-md">
                <span className="animate-spin text-sm text-indigo-400">✦</span>
                <span className="text-xs font-medium">Synthesizing live database context & knowledge...</span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Prompt Suggestions */}
          <div className="px-3 py-2.5 border-t border-[#202947] bg-[#0e1424] flex gap-1.5 overflow-x-auto no-scrollbar">
            {PROMPT_SUGGESTIONS.map((p, idx) => (
              <button
                key={idx}
                onClick={() => handleSend(p)}
                className="whitespace-nowrap text-[11px] font-medium bg-[#161d33] hover:bg-indigo-600/30 hover:border-indigo-400/50 hover:text-white text-indigo-200 px-3 py-1 rounded-full border border-[#2b365c] transition-colors shrink-0 shadow-sm"
              >
                {p}
              </button>
            ))}
          </div>

          {/* Input Bar */}
          <form
            onSubmit={(e) => {
              e.preventDefault()
              handleSend()
            }}
            className="p-3 bg-[#141b30] border-t border-[#273256] flex items-center gap-2"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask anything about skills, gaps, courses, or mentors..."
              className="flex-1 bg-[#090d19] border border-[#2b365c] rounded-xl px-3.5 py-2.5 text-xs text-white placeholder-slate-400 outline-none focus:border-indigo-500 focus:bg-[#0c1224] transition-all"
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 disabled:cursor-not-allowed text-white p-2.5 rounded-xl transition-all shrink-0 shadow-md font-bold"
              aria-label="Send message"
            >
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M14 5l7 7m0 0l-7 7m7-7H3" />
              </svg>
            </button>
          </form>
        </div>
      )}
    </div>
  )
}
