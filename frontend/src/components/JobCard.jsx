import { useNavigate } from 'react-router-dom'
import { Bookmark, BookmarkCheck, MapPin, Building2, Clock, ExternalLink, ArrowRight, DollarSign } from 'lucide-react'
import { useState, useEffect } from 'react'

const SOURCE_COLORS = {
    indeed: 'bg-slate-500/20 text-slate-300 border-slate-500/30',
    wellfound: 'bg-zinc-500/20 text-zinc-300 border-zinc-500/30',
    mock_linkedin: 'bg-stone-500/20 text-stone-300 border-stone-500/30',
    unknown: 'bg-neutral-500/20 text-neutral-300 border-neutral-500/30',
}

const SOURCE_LABELS = {
    indeed: 'Indeed',
    wellfound: 'Wellfound',
    mock_linkedin: 'LinkedIn (Demo)',
    unknown: 'Unknown',
}

function timeAgo(dateStr) {
    if (!dateStr) return 'Recently'
    const date = new Date(dateStr)
    const diff = Math.floor((Date.now() - date) / 1000)
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`
    return `${Math.floor(diff / 86400)}d ago`
}

function CompanyInitial({ name }) {
    const colors = [
        'from-sky-500 to-indigo-500',
        'from-fuchsia-500 to-pink-500',
        'from-emerald-500 to-teal-500',
        'from-orange-500 to-amber-500',
        'from-rose-500 to-red-500',
    ]
    const idx = name ? name.charCodeAt(0) % colors.length : 0
    return (
        <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${colors[idx]} flex items-center justify-center text-white font-bold text-lg shadow-lg flex-shrink-0`}>
            {name ? name.charAt(0).toUpperCase() : '?'}
        </div>
    )
}

export default function JobCard({ job }) {
    const navigate = useNavigate()
    const [bookmarked, setBookmarked] = useState(false)

    useEffect(() => {
        const saved = JSON.parse(localStorage.getItem('bookmarks') || '[]')
        setBookmarked(saved.some(b => b.id === job.id))
    }, [job.id])

    const toggleBookmark = (e) => {
        e.stopPropagation()
        const saved = JSON.parse(localStorage.getItem('bookmarks') || '[]')
        let updated
        if (bookmarked) {
            updated = saved.filter(b => b.id !== job.id)
        } else {
            updated = [...saved, job]
        }
        localStorage.setItem('bookmarks', JSON.stringify(updated))
        setBookmarked(!bookmarked)
    }

    const topSkills = [
        ...(job.nlp_analysis?.must_have_skills || []).slice(0, 2),
        ...(job.nlp_analysis?.tools || []).slice(0, 1),
    ].slice(0, 3)

    const sourceKey = job.source || 'unknown'
    const sourceColor = SOURCE_COLORS[sourceKey] || SOURCE_COLORS.unknown
    const sourceLabel = SOURCE_LABELS[sourceKey] || sourceKey

    return (
        <div
            className="glass-card-hover p-6 cursor-pointer group animate-fade-in"
            onClick={() => navigate(`/jobs/${job.id}`)}
            id={`job-card-${job.id}`}
        >
            {/* Header */}
            <div className="flex items-start justify-between gap-3 mb-4">
                <div className="flex items-start gap-3 flex-1 min-w-0">
                    <CompanyInitial name={job.company_name} />
                    <div className="min-w-0 flex-1">
                        <p className="text-xs font-medium text-slate-400 mb-0.5 truncate">{job.company_name}</p>
                        <h3 className="font-semibold text-slate-100 leading-tight line-clamp-2 group-hover:text-brand-300 transition-colors">
                            {job.job_title}
                        </h3>
                    </div>
                </div>
                <button
                    onClick={toggleBookmark}
                    className="flex-shrink-0 p-2 rounded-lg hover:bg-white/10 transition-colors"
                    aria-label="Bookmark job"
                >
                    {bookmarked
                        ? <BookmarkCheck className="w-4 h-4 text-brand-400" />
                        : <Bookmark className="w-4 h-4 text-slate-500 hover:text-slate-300" />
                    }
                </button>
            </div>

            {/* Meta */}
            <div className="flex flex-wrap gap-x-3 gap-y-1 mb-3 text-xs text-slate-400">
                {job.location && (
                    <span className="flex items-center gap-1">
                        <MapPin className="w-3 h-3" />{job.location}
                    </span>
                )}
                {job.salary_range && (
                    <span className="flex items-center gap-1">
                        <DollarSign className="w-3 h-3" />{job.salary_range}
                    </span>
                )}
                <span className="flex items-center gap-1">
                    <Clock className="w-3 h-3" />{timeAgo(job.scraped_at)}
                </span>
            </div>

            {/* Description */}
            <p className="text-sm text-slate-400 line-clamp-2 mb-4 leading-relaxed">
                {job.short_description || 'No description available'}
            </p>

            {/* Skill tags */}
            {topSkills.length > 0 && (
                <div className="flex flex-wrap gap-1.5 mb-4">
                    {topSkills.map(skill => (
                        <span key={skill} className="skill-tag capitalize">{skill}</span>
                    ))}
                </div>
            )}

            {/* Footer */}
            <div className="flex items-center justify-between pt-3 border-t border-white/5">
                <span className={`text-xs px-2.5 py-1 rounded-full border ${sourceColor}`}>
                    {sourceLabel}
                </span>
                <button
                    className="flex items-center gap-1.5 text-xs font-medium text-brand-400 hover:text-brand-300 transition-colors group/btn"
                    onClick={(e) => { e.stopPropagation(); navigate(`/jobs/${job.id}`) }}
                >
                    View Details
                    <ArrowRight className="w-3 h-3 group-hover/btn:translate-x-1 transition-transform" />
                </button>
            </div>
        </div>
    )
}
