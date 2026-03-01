import { useState, useEffect } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import {
    ArrowLeft, MapPin, Building2, DollarSign, Clock, ExternalLink,
    Bookmark, BookmarkCheck, ChevronDown, ChevronUp, Loader2, AlertCircle
} from 'lucide-react'
import { jobsApi } from '../api/client'
import NLPPanel from '../components/NLPPanel'
import ResumeUploader from '../components/ResumeUploader'
import JobChat from '../components/JobChat'
import toast from 'react-hot-toast'

function timeAgo(dateStr) {
    if (!dateStr) return 'Recently'
    const date = new Date(dateStr)
    const diff = Math.floor((Date.now() - date) / 1000)
    if (diff < 3600) return `${Math.floor(diff / 60)} minutes ago`
    if (diff < 86400) return `${Math.floor(diff / 3600)} hours ago`
    return `${Math.floor(diff / 86400)} days ago`
}

function HighlightedDescription({ text, keywords = [] }) {
    if (!keywords.length) return <p className="text-slate-300 leading-relaxed whitespace-pre-line">{text}</p>

    // Simple highlight: bold skill mention occurrences
    let highlighted = text
    const allKw = [...keywords]
    allKw.sort((a, b) => b.length - a.length)

    return (
        <div className="text-slate-300 leading-relaxed whitespace-pre-line text-sm">
            {text.split(/(\n)/).map((line, li) => {
                if (line === '\n') return <br key={li} />
                const parts = []
                let remaining = line
                let cursor = 0

                for (const kw of allKw.slice(0, 10)) {
                    const idx = remaining.toLowerCase().indexOf(kw.toLowerCase())
                    if (idx !== -1) {
                        if (idx > 0) parts.push(remaining.slice(0, idx))
                        parts.push(
                            <mark
                                key={`${kw}-${cursor}`}
                                className="bg-cyan-500/20 text-cyan-300 rounded px-0.5 not-italic"
                            >
                                {remaining.slice(idx, idx + kw.length)}
                            </mark>
                        )
                        remaining = remaining.slice(idx + kw.length)
                        cursor++
                    }
                }
                if (remaining) parts.push(remaining)
                return <span key={li}>{parts.length ? parts : line}</span>
            })}
        </div>
    )
}

export default function JobDetailPage() {
    const { id } = useParams()
    const navigate = useNavigate()
    const [job, setJob] = useState(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)
    const [expanded, setExpanded] = useState(false)
    const [bookmarked, setBookmarked] = useState(false)
    const [activeTab, setActiveTab] = useState('analysis') // 'analysis' | 'resume' | 'chat'

    useEffect(() => {
        fetchJob()
        const saved = JSON.parse(localStorage.getItem('bookmarks') || '[]')
        setBookmarked(saved.some(b => b.id === id))
    }, [id])

    const fetchJob = async () => {
        setLoading(true)
        setError(null)
        try {
            const data = await jobsApi.getById(id)
            setJob(data)
        } catch (err) {
            setError(err.message)
            toast.error('Could not load job details')
        } finally {
            setLoading(false)
        }
    }

    const toggleBookmark = () => {
        const saved = JSON.parse(localStorage.getItem('bookmarks') || '[]')
        let updated
        if (bookmarked) {
            updated = saved.filter(b => b.id !== id)
            toast.success('Bookmark removed')
        } else {
            updated = [...saved, job]
            toast.success('Job bookmarked!')
        }
        localStorage.setItem('bookmarks', JSON.stringify(updated))
        setBookmarked(!bookmarked)
    }

    if (loading) {
        return (
            <div className="min-h-screen flex items-center justify-center">
                <div className="text-center">
                    <Loader2 className="w-10 h-10 text-brand-400 animate-spin mx-auto mb-4" />
                    <p className="text-slate-400">Loading job details...</p>
                </div>
            </div>
        )
    }

    if (error || !job) {
        return (
            <div className="min-h-screen flex items-center justify-center px-4">
                <div className="glass-card p-10 text-center max-w-md">
                    <AlertCircle className="w-12 h-12 text-slate-400 mx-auto mb-4" />
                    <p className="text-slate-300 font-medium mb-2">Could not load job</p>
                    <p className="text-slate-500 text-sm mb-6">{error}</p>
                    <button onClick={() => navigate(-1)} className="btn-primary">Go Back</button>
                </div>
            </div>
        )
    }

    const allKeywords = [
        ...(job.nlp_analysis?.must_have_skills || []),
        ...(job.nlp_analysis?.top_keywords || []),
        ...(job.nlp_analysis?.tools || []),
    ]

    const descToShow = expanded
        ? job.full_description || job.short_description || ''
        : (job.full_description || job.short_description || '').slice(0, 1200)

    const descFull = job.full_description || job.short_description || ''
    const needsToggle = descFull.length > 1200

    return (
        <div className="min-h-screen py-8 px-4 max-w-7xl mx-auto animate-fade-in">
            {/* Back */}
            <button
                onClick={() => navigate(-1)}
                className="flex items-center gap-2 text-slate-400 hover:text-slate-200 transition-colors mb-6 text-sm"
            >
                <ArrowLeft className="w-4 h-4" /> Back to results
            </button>

            <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
                {/* ─── Left: Main Content ─────── */}
                <div className="xl:col-span-2 space-y-6">
                    {/* Job Header Card */}
                    <div className="glass-card p-6">
                        <div className="flex items-start justify-between gap-4">
                            <div className="flex-1">
                                {/* Company */}
                                <div className="flex items-center gap-2 mb-2">
                                    <Building2 className="w-4 h-4 text-slate-500" />
                                    <span className="text-slate-400 text-sm font-medium">{job.company_name}</span>
                                </div>
                                {/* Title */}
                                <h1 className="font-display font-bold text-2xl text-white mb-3">{job.job_title}</h1>

                                {/* Meta */}
                                <div className="flex flex-wrap gap-4 text-sm text-slate-400">
                                    {job.location && (
                                        <span className="flex items-center gap-1.5">
                                            <MapPin className="w-4 h-4" />{job.location}
                                        </span>
                                    )}
                                    {job.salary_range && (
                                        <span className="flex items-center gap-1.5">
                                            <DollarSign className="w-4 h-4" />{job.salary_range}
                                        </span>
                                    )}
                                    <span className="flex items-center gap-1.5">
                                        <Clock className="w-4 h-4" />{timeAgo(job.scraped_at)}
                                    </span>
                                </div>
                            </div>

                            {/* Actions */}
                            <div className="flex flex-col gap-2">
                                <button
                                    onClick={toggleBookmark}
                                    className={`p-2.5 rounded-xl border transition-all ${bookmarked
                                        ? 'bg-brand-500/20 border-brand-500/40 text-brand-300'
                                        : 'border-slate-700 text-slate-400 hover:border-brand-500/40 hover:text-brand-300'
                                        }`}
                                    id="bookmark-btn"
                                >
                                    {bookmarked ? <BookmarkCheck className="w-5 h-5" /> : <Bookmark className="w-5 h-5" />}
                                </button>
                                {job.apply_url && (
                                    <a
                                        href={job.apply_url}
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        className="p-2.5 rounded-xl border border-slate-700 text-slate-400 hover:border-slate-400/40 hover:text-slate-200 transition-all"
                                        id="apply-link"
                                    >
                                        <ExternalLink className="w-5 h-5" />
                                    </a>
                                )}
                            </div>
                        </div>

                        {/* Apply button */}
                        {job.apply_url && (
                            <div className="mt-5 pt-5 border-t border-white/5">
                                <a
                                    href={job.apply_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="btn-primary inline-flex items-center gap-2 text-sm"
                                    id="apply-btn"
                                >
                                    Apply Now <ExternalLink className="w-4 h-4" />
                                </a>
                            </div>
                        )}
                    </div>

                    {/* Job Description */}
                    <div className="glass-card p-6">
                        <h2 className="section-title">Job Description</h2>
                        <div className="text-sm leading-relaxed">
                            <HighlightedDescription text={descToShow} keywords={allKeywords} />
                        </div>
                        {needsToggle && (
                            <button
                                onClick={() => setExpanded(!expanded)}
                                className="mt-4 flex items-center gap-1.5 text-sm text-brand-400 hover:text-brand-300 transition-colors"
                            >
                                {expanded ? (
                                    <><ChevronUp className="w-4 h-4" /> Show less</>
                                ) : (
                                    <><ChevronDown className="w-4 h-4" /> Read full description</>
                                )}
                            </button>
                        )}
                    </div>
                </div>

                {/* ─── Right: Analysis Sidebar ─── */}
                <div className="space-y-6">
                    {/* Tabs */}
                    <div className="glass-card p-1 flex gap-1">
                        <button
                            onClick={() => setActiveTab('analysis')}
                            id="tab-analysis"
                            className={`flex-1 py-2.5 rounded-xl text-sm font-medium transition-all ${activeTab === 'analysis'
                                ? 'bg-violet-500/20 text-violet-300'
                                : 'text-slate-400 hover:text-slate-200'
                                }`}
                        >
                            AI Analysis
                        </button>
                        <button
                            onClick={() => setActiveTab('resume')}
                            id="tab-resume"
                            className={`flex-1 py-2.5 rounded-xl text-sm font-medium transition-all ${activeTab === 'resume'
                                ? 'bg-surface-800 text-slate-200'
                                : 'text-slate-400 hover:text-slate-200'
                                }`}
                        >
                            Resume Match
                        </button>
                        <button
                            onClick={() => setActiveTab('chat')}
                            id="tab-chat"
                            className={`flex-1 py-2.5 rounded-xl text-sm font-medium transition-all ${activeTab === 'chat'
                                ? 'bg-brand-500/20 text-brand-300'
                                : 'text-slate-400 hover:text-slate-200'
                                }`}
                        >
                            Ask AI
                        </button>
                    </div>

                    {/* Tab content */}
                    <div className="glass-card p-6">
                        {activeTab === 'analysis' && <NLPPanel analysis={job.nlp_analysis} />}
                        {activeTab === 'resume' && <ResumeUploader jobId={id} />}
                        {activeTab === 'chat' && <JobChat jobId={id} />}
                    </div>
                </div>
            </div>
        </div>
    )
}
