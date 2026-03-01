import { Link, useNavigate, useLocation } from 'react-router-dom'
import { Briefcase, Bookmark, Search, Zap, MapPin } from 'lucide-react'

export default function Navbar() {
    const location = useLocation()
    const isHome = location.pathname === '/'

    return (
        <nav className="sticky top-0 z-50 border-b border-white/5 bg-surface-950/80 backdrop-blur-xl">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex items-center justify-between h-16">
                    {/* Logo */}
                    <Link to="/" className="flex items-center gap-2.5 group">
                        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-500 to-cyan-500 flex items-center justify-center shadow-lg shadow-brand-500/30 group-hover:shadow-brand-500/50 transition-shadow">
                            <Zap className="w-4 h-4 text-white" />
                        </div>
                        <span className="font-display font-bold text-lg text-white tracking-tight">
                            Job<span className="gradient-text">Lens</span>
                        </span>
                    </Link>

                    {/* Nav Links */}
                    <div className="flex items-center gap-2">
                        <Link
                            to="/"
                            className={`flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-medium transition-all ${location.pathname === '/'
                                ? 'bg-brand-500/20 text-brand-300'
                                : 'text-slate-400 hover:text-slate-200 hover:bg-white/5'
                                }`}
                        >
                            <Search className="w-4 h-4" />
                            Search
                        </Link>
                        <Link
                            to="/explore"
                            className={`flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-medium transition-all ${location.pathname === '/explore'
                                ? 'bg-cyan-500/20 text-cyan-300'
                                : 'text-slate-400 hover:text-slate-200 hover:bg-white/5'
                                }`}
                        >
                            <MapPin className="w-4 h-4" />
                            Explore
                        </Link>
                        <Link
                            to="/bookmarks"
                            className={`flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-medium transition-all ${location.pathname === '/bookmarks'
                                ? 'bg-brand-500/20 text-brand-300'
                                : 'text-slate-400 hover:text-slate-200 hover:bg-white/5'
                                }`}
                        >
                            <Bookmark className="w-4 h-4" />
                            Bookmarks
                        </Link>
                        <Link
                            to="/results?role=Software+Engineer&location=Remote"
                            className="btn-primary py-2 px-4 text-sm flex items-center gap-1.5 ml-2"
                        >
                            <Briefcase className="w-4 h-4" />
                            Browse Jobs
                        </Link>
                    </div>
                </div>
            </div>
        </nav>
    )
}
