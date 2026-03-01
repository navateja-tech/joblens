import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Bookmark, Trash2, MapPin, Building2, ArrowRight } from 'lucide-react'
import toast from 'react-hot-toast'

export default function BookmarksPage() {
    const [bookmarks, setBookmarks] = useState([])
    const navigate = useNavigate()

    useEffect(() => {
        const saved = JSON.parse(localStorage.getItem('bookmarks') || '[]')
        setBookmarks(saved)
    }, [])

    const remove = (id) => {
        const updated = bookmarks.filter(b => b.id !== id)
        setBookmarks(updated)
        localStorage.setItem('bookmarks', JSON.stringify(updated))
        toast.success('Bookmark removed')
    }

    const clearAll = () => {
        setBookmarks([])
        localStorage.removeItem('bookmarks')
        toast.success('All bookmarks cleared')
    }

    return (
        <div className="min-h-screen py-8 px-4 max-w-4xl mx-auto">
            <div className="flex items-center justify-between mb-8">
                <div>
                    <h1 className="font-display font-bold text-2xl text-white flex items-center gap-3">
                        <Bookmark className="w-6 h-6 text-brand-400" />
                        Saved Jobs
                    </h1>
                    <p className="text-slate-500 text-sm mt-1">{bookmarks.length} bookmarked job{bookmarks.length !== 1 ? 's' : ''}</p>
                </div>
                {bookmarks.length > 0 && (
                    <button onClick={clearAll} className="btn-secondary text-sm flex items-center gap-2 text-slate-400 border-slate-700/50 hover:border-slate-500 hover:text-slate-200">
                        <Trash2 className="w-4 h-4" /> Clear All
                    </button>
                )}
            </div>

            {bookmarks.length === 0 ? (
                <div className="glass-card p-12 text-center">
                    <Bookmark className="w-12 h-12 text-slate-600 mx-auto mb-4" />
                    <p className="text-slate-300 font-medium mb-2">No bookmarks yet</p>
                    <p className="text-slate-500 text-sm mb-6">Save jobs you're interested in to view them here.</p>
                    <button onClick={() => navigate('/')} className="btn-primary text-sm">
                        Browse Jobs
                    </button>
                </div>
            ) : (
                <div className="space-y-4">
                    {bookmarks.map(job => (
                        <div
                            key={job.id}
                            className="glass-card-hover p-5 flex items-start gap-4 cursor-pointer"
                            onClick={() => navigate(`/jobs/${job.id}`)}
                        >
                            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-slate-400 to-slate-600 flex items-center justify-center text-white font-bold text-lg flex-shrink-0">
                                {job.company_name?.charAt(0).toUpperCase()}
                            </div>
                            <div className="flex-1 min-w-0">
                                <div className="flex items-start justify-between gap-2">
                                    <div>
                                        <p className="text-xs text-slate-500 mb-0.5">{job.company_name}</p>
                                        <p className="font-semibold text-slate-100 line-clamp-1">{job.job_title}</p>
                                    </div>
                                    <button
                                        onClick={e => { e.stopPropagation(); remove(job.id) }}
                                        className="p-1.5 rounded-lg hover:bg-surface-800 text-slate-500 hover:text-slate-300 transition-colors flex-shrink-0"
                                    >
                                        <Trash2 className="w-4 h-4" />
                                    </button>
                                </div>
                                <div className="flex items-center gap-3 mt-2 text-xs text-slate-500">
                                    {job.location && (
                                        <span className="flex items-center gap-1">
                                            <MapPin className="w-3 h-3" />{job.location}
                                        </span>
                                    )}
                                    {job.salary_range && <span>{job.salary_range}</span>}
                                </div>
                            </div>
                            <ArrowRight className="w-4 h-4 text-slate-600 flex-shrink-0 mt-1" />
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}
