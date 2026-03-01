import { useState, useRef, useEffect } from 'react'
import { Send, Bot, User, Loader2, AlertCircle } from 'lucide-react'
import { chatApi } from '../api/client'

export default function JobChat({ jobId }) {
    const [messages, setMessages] = useState([
        { role: 'assistant', content: "Hi! I'm your AI career advisor. I've read this job description. What would you like to know?" }
    ])
    const [input, setInput] = useState('')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState(null)
    const messagesEndRef = useRef(null)

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }

    useEffect(() => {
        scrollToBottom()
    }, [messages])

    const handleSubmit = async (e) => {
        e.preventDefault()
        if (!input.trim() || loading) return

        const userMsg = { role: 'user', content: input.trim() }
        const currentHistory = [...messages]

        setMessages([...currentHistory, userMsg])
        setInput('')
        setLoading(true)
        setError(null)

        try {
            // we skip the very first welcome message when sending history 
            // to save a bit of token context if we wanted, but sending it is fine too.
            const apiHistory = currentHistory.filter(m => m.role !== 'system')

            const response = await chatApi.ask(jobId, userMsg.content, apiHistory)

            setMessages(prev => [...prev, { role: 'assistant', content: response.reply }])
        } catch (err) {
            setError(err.message || 'Failed to get a response from the AI.')
            // Remove the user message if it failed so they can try again? 
            // For now, let's keep it and just show the error.
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="flex flex-col h-[500px]">
            {/* Header */}
            <div className="flex items-center gap-3 mb-4 pb-4 border-b border-surface-700/50">
                <div className="w-10 h-10 rounded-full bg-violet-500/10 border border-violet-500/20 flex items-center justify-center">
                    <Bot className="w-5 h-5 text-violet-400" />
                </div>
                <div>
                    <h3 className="font-semibold text-slate-200">Job Assistant</h3>
                    <p className="text-xs text-slate-500">Powered by Google Gemini</p>
                </div>
            </div>

            {/* Chat Area */}
            <div className="flex-1 overflow-y-auto pr-2 space-y-4 custom-scrollbar mb-4">
                {messages.map((msg, idx) => {
                    const isUser = msg.role === 'user'
                    return (
                        <div key={idx} className={`flex gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
                            {/* Avatar */}
                            <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${isUser
                                    ? 'bg-brand-500/20 border border-brand-500/30'
                                    : 'bg-surface-800 border border-surface-700/50'
                                }`}>
                                {isUser ? <User className="w-4 h-4 text-brand-300" /> : <Bot className="w-4 h-4 text-slate-300" />}
                            </div>

                            {/* Bubble */}
                            <div className={`max-w-[80%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${isUser
                                    ? 'bg-brand-500/10 text-slate-200 border border-brand-500/20 rounded-tr-sm'
                                    : 'bg-surface-800 text-slate-300 border border-surface-700/50 rounded-tl-sm'
                                }`}>
                                {msg.content}
                            </div>
                        </div>
                    )
                })}

                {loading && (
                    <div className="flex gap-3">
                        <div className="w-8 h-8 rounded-full bg-surface-800 border border-surface-700/50 flex items-center justify-center flex-shrink-0">
                            <Bot className="w-4 h-4 text-slate-400" />
                        </div>
                        <div className="bg-surface-800 border border-surface-700/50 rounded-2xl rounded-tl-sm px-4 py-3">
                            <Loader2 className="w-4 h-4 text-slate-500 animate-spin" />
                        </div>
                    </div>
                )}

                {error && (
                    <div className="flex items-center gap-2 text-red-400 text-sm bg-red-500/10 p-3 rounded-lg border border-red-500/20">
                        <AlertCircle className="w-4 h-4 flex-shrink-0" />
                        {error}
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            {/* Input Form */}
            <form onSubmit={handleSubmit} className="relative mt-auto">
                <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Ask about salary, remote work, requirements..."
                    disabled={loading}
                    className="w-full bg-surface-900 border border-surface-700/50 text-slate-200 text-sm rounded-xl py-3 pl-4 pr-12 focus:outline-none focus:border-brand-500/50 focus:ring-1 focus:ring-brand-500/50 disabled:opacity-50 transition-all shadow-inner"
                />
                <button
                    type="submit"
                    disabled={!input.trim() || loading}
                    className="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 bg-brand-500/20 text-brand-300 hover:bg-brand-500/30 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                    <Send className="w-4 h-4" />
                </button>
            </form>
        </div>
    )
}
