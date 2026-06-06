import { useState, useRef, useEffect } from 'react'
import { botAPI } from '../api/bot'
import { Send, Bot, X, MessageSquare } from 'lucide-react'

export default function ChatBot({ defaultOpen = false }) {
  const [open,    setOpen]    = useState(defaultOpen)
  const [msgs,    setMsgs]    = useState([{ role: 'assistant', content: 'Namaste! 🙏 I\'m Rakshak. How can I help you today?' }])
  const [input,   setInput]   = useState('')
  const [loading, setLoading] = useState(false)
  const bottom = useRef(null)

  useEffect(() => { bottom.current?.scrollIntoView({ behavior: 'smooth' }) }, [msgs])

  const send = async () => {
    if (!input.trim() || loading) return
    const msg = input.trim()
    setInput('')
    setMsgs(m => [...m, { role: 'user', content: msg }])
    setLoading(true)
    try {
      const { data } = await botAPI.chat(msg)
      setMsgs(m => [...m, { role: 'assistant', content: data.reply }])
    } catch {
      setMsgs(m => [...m, { role: 'assistant', content: 'Sorry, I\'m having trouble connecting. Please try again.' }])
    } finally { setLoading(false) }
  }

  if (!open) return (
    <button onClick={() => setOpen(true)}
      className="fixed bottom-6 right-6 w-14 h-14 bg-blood rounded-full shadow-blood flex items-center justify-center hover:bg-blood-dark transition-colors z-50">
      <MessageSquare size={22} className="text-white" />
    </button>
  )

  return (
    <div className="fixed bottom-6 right-6 w-80 h-[480px] bg-white rounded-2xl shadow-hover border border-navy/10 flex flex-col z-50 animate-slide-up">
      {/* Header */}
      <div className="flex items-center gap-3 px-4 py-3 bg-navy rounded-t-2xl">
        <div className="w-8 h-8 bg-blood rounded-full flex items-center justify-center">
          <Bot size={16} className="text-white" />
        </div>
        <div>
          <p className="text-white text-sm font-semibold">Rakshak Bot</p>
          <p className="text-white/50 text-[10px]">LifeLink AI Assistant</p>
        </div>
        <button onClick={() => setOpen(false)} className="ml-auto text-white/40 hover:text-white">
          <X size={16} />
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        {msgs.map((m, i) => (
          <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={m.role === 'user' ? 'bubble-user' : 'bubble-bot'}
              style={{ whiteSpace: 'pre-wrap' }}>
              {m.content}
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bubble-bot flex items-center gap-1">
              <span className="w-1.5 h-1.5 bg-navy/30 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
              <span className="w-1.5 h-1.5 bg-navy/30 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
              <span className="w-1.5 h-1.5 bg-navy/30 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
            </div>
          </div>
        )}
        <div ref={bottom} />
      </div>

      {/* Input */}
      <div className="p-3 border-t border-navy/5">
        <div className="flex gap-2">
          <input value={input} onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && send()}
            placeholder="Type a message…"
            className="input text-xs py-2 flex-1" />
          <button onClick={send} disabled={loading || !input.trim()}
            className="btn-primary p-2 flex-shrink-0">
            <Send size={14} />
          </button>
        </div>
      </div>
    </div>
  )
}