import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Search, Briefcase, Brain, FileText, Zap, ChevronDown, MapPin, ArrowRight, Star } from 'lucide-react'

const JOB_ROLES = [
    'Software Engineer', 'Frontend Developer', 'Backend Developer', 'Full Stack Developer',
    'Data Scientist', 'Machine Learning Engineer', 'DevOps Engineer', 'Cloud Architect',
    'Product Manager', 'UX Designer', 'Data Analyst', 'AI Engineer',
    'Mobile Developer', 'React Developer', 'Python Developer', 'Node.js Developer',
    'Security Engineer', 'QA Engineer', 'Site Reliability Engineer', 'Database Administrator',
]

const LOCATIONS = [
    'Remote (India)',
    'Bangalore', 'Hyderabad', 'Mumbai', 'Delhi', 'Chennai',
    'Pune', 'Kolkata', 'Ahmedabad', 'Jaipur', 'Noida',
    'Gurgaon', 'Kochi', 'Coimbatore', 'Chandigarh', 'Indore',
    'Bhopal', 'Nagpur', 'Surat', 'Lucknow', 'Patna',
    'Visakhapatnam', 'Mysore', 'Vadodara', 'Thiruvananthapuram',
]

const FEATURES = [
    {
        icon: Brain,
        title: 'AI-Powered NLP',
        description: 'Instantly extract must-have skills, tools, and keywords from any job description.',
        color: 'text-brand-400',
        bg: 'bg-brand-500/10',
    },
    {
        icon: FileText,
        title: 'Resume Matcher',
        description: 'Upload your PDF and get a compatibility score with missing skills identified.',
        color: 'text-slate-200',
        bg: 'bg-surface-800',
    },
    {
        icon: Zap,
        title: 'Live Scraping',
        description: 'Real-time job data from Indeed, Wellfound, and more — always fresh.',
        color: 'text-slate-300',
        bg: 'bg-surface-800',
    },
    {
        icon: Star,
        title: 'Smart Bookmarks',
        description: 'Save your favorite jobs and track opportunities you want to revisit.',
        color: 'text-slate-400',
        bg: 'bg-surface-800',
    },
]

const STATS = [
    { value: '10K+', label: 'Jobs Indexed' },
    { value: '200+', label: 'Skills Tracked' },
    { value: '95%', label: 'Match Accuracy' },
    { value: '2', label: 'Live Sources' },
]

export default function HomePage() {
    const [role, setRole] = useState('')
    const [location, setLocation] = useState('Remote (India)')
    const [roleQuery, setRoleQuery] = useState('')
    const [showRoleDropdown, setShowRoleDropdown] = useState(false)
    const navigate = useNavigate()

    const filteredRoles = JOB_ROLES.filter(r =>
        r.toLowerCase().includes(roleQuery.toLowerCase())
    )

    const handleSearch = (e) => {
        e.preventDefault()
        const searchRole = role || roleQuery
        if (!searchRole.trim()) return
        navigate(`/results?role=${encodeURIComponent(searchRole)}&location=${encodeURIComponent(location)}`)
    }

    return (
        <div className="min-h-screen">
            {/* Hero */}
            <section className="relative overflow-hidden py-24 px-4">
                {/* Background */}
                <div className="absolute inset-0 bg-hero-gradient" />
                <div className="absolute inset-0"
                    style={{
                        backgroundImage: 'radial-gradient(ellipse at 60% 20%, rgba(42,155,249,0.15) 0%, transparent 60%), radial-gradient(ellipse at 20% 80%, rgba(6,182,212,0.12) 0%, transparent 60%)',
                    }}
                />
                {/* Grid pattern */}
                <div className="absolute inset-0 opacity-30"
                    style={{
                        backgroundImage: 'linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px)',
                        backgroundSize: '40px 40px',
                    }}
                />

                <div className="relative max-w-4xl mx-auto text-center">
                    {/* Badge */}
                    <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300 text-sm font-medium mb-8">
                        <Zap className="w-4 h-4" />
                        AI-Powered Job Intelligence Platform
                    </div>

                    <h1 className="font-display font-bold text-5xl sm:text-6xl lg:text-7xl text-white leading-tight mb-6 text-shadow">
                        Find Your{' '}
                        <span className="gradient-text">Dream Job</span>
                        <br />with AI Insights
                    </h1>
                    <p className="text-slate-300 text-lg sm:text-xl max-w-2xl mx-auto mb-12 leading-relaxed">
                        Search jobs, analyze descriptions with NLP, and match your resume — all in one place.
                        Powered by spaCy, KeyBERT, and SentenceTransformers.
                    </p>

                    {/* Search Form */}
                    <form
                        onSubmit={handleSearch}
                        className="glass-card p-2 flex flex-col sm:flex-row gap-2 max-w-2xl mx-auto"
                        id="job-search-form"
                    >
                        {/* Role selector */}
                        <div className="relative flex-1">
                            <div className="flex items-center gap-2 px-3 py-3 bg-transparent">
                                <Briefcase className="w-4 h-4 text-slate-500 flex-shrink-0" />
                                <input
                                    type="text"
                                    placeholder="Job role or title..."
                                    className="flex-1 bg-transparent text-slate-100 placeholder-slate-500 focus:outline-none text-sm"
                                    value={roleQuery}
                                    onChange={e => {
                                        setRoleQuery(e.target.value)
                                        setRole('')
                                        setShowRoleDropdown(true)
                                    }}
                                    onFocus={() => setShowRoleDropdown(true)}
                                    onBlur={() => setTimeout(() => setShowRoleDropdown(false), 150)}
                                    id="role-input"
                                />
                                <ChevronDown className="w-4 h-4 text-slate-500" />
                            </div>
                            {showRoleDropdown && filteredRoles.length > 0 && (
                                <div className="absolute top-full left-0 right-0 mt-1 glass-card border border-white/10 rounded-xl overflow-hidden z-50 shadow-2xl">
                                    {filteredRoles.slice(0, 8).map(r => (
                                        <button
                                            key={r}
                                            type="button"
                                            className="w-full text-left px-4 py-2.5 text-sm text-slate-300 hover:bg-white/10 hover:text-white transition-colors"
                                            onMouseDown={() => { setRole(r); setRoleQuery(r); setShowRoleDropdown(false) }}
                                        >
                                            {r}
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>

                        {/* Divider */}
                        <div className="hidden sm:block w-px bg-white/10 my-2" />

                        {/* Location selector */}
                        <div className="flex items-center gap-2 px-3 py-3">
                            <MapPin className="w-4 h-4 text-slate-500 flex-shrink-0" />
                            <select
                                value={location}
                                onChange={e => setLocation(e.target.value)}
                                className="bg-transparent text-slate-300 focus:outline-none text-sm cursor-pointer"
                                id="location-select"
                            >
                                {LOCATIONS.map(l => (
                                    <option key={l} value={l} className="bg-surface-900">{l}</option>
                                ))}
                            </select>
                        </div>

                        {/* Search button */}
                        <button
                            type="submit"
                            className="btn-primary flex items-center justify-center gap-2 sm:px-6"
                            id="search-btn"
                        >
                            <Search className="w-4 h-4" />
                            Search
                        </button>
                    </form>

                    {/* Quick searches */}
                    <div className="flex flex-wrap gap-2 justify-center mt-6">
                        {['Python Developer', 'React Developer', 'Data Scientist', 'DevOps Engineer'].map(q => (
                            <button
                                key={q}
                                onClick={() => navigate(`/results?role=${encodeURIComponent(q)}&location=Bangalore`)}
                                className="text-xs px-3 py-1.5 rounded-full border border-white/10 text-slate-400 hover:border-brand-500/40 hover:text-brand-300 transition-all"
                            >
                                {q}
                            </button>
                        ))}
                    </div>
                    {/* India badge */}
                    <p className="text-xs text-slate-600 mt-4">🇮🇳 Showing jobs across Indian cities only</p>
                </div>
            </section>

            {/* Stats */}
            <section className="py-12 border-y border-white/5">
                <div className="max-w-5xl mx-auto px-4">
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-6">
                        {STATS.map(stat => (
                            <div key={stat.label} className="text-center">
                                <p className="font-display font-bold text-3xl gradient-text mb-1">{stat.value}</p>
                                <p className="text-sm text-slate-500">{stat.label}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* Features */}
            <section className="py-20 px-4">
                <div className="max-w-5xl mx-auto">
                    <div className="text-center mb-12">
                        <h2 className="font-display font-bold text-3xl sm:text-4xl text-white mb-4">
                            Everything You Need to{' '}
                            <span className="gradient-text">Land the Job</span>
                        </h2>
                        <p className="text-slate-400 text-lg max-w-xl mx-auto">
                            AI-powered tools to give you an unfair advantage in your job search.
                        </p>
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
                        {FEATURES.map(feature => (
                            <div key={feature.title} className="glass-card-hover p-6">
                                <div className={`w-10 h-10 rounded-xl ${feature.bg} flex items-center justify-center mb-4`}>
                                    <feature.icon className={`w-5 h-5 ${feature.color}`} />
                                </div>
                                <h3 className="font-semibold text-slate-100 mb-2">{feature.title}</h3>
                                <p className="text-sm text-slate-400 leading-relaxed">{feature.description}</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* CTA */}
            <section className="py-16 px-4">
                <div className="max-w-2xl mx-auto text-center glass-card p-10">
                    <h2 className="font-display font-bold text-2xl sm:text-3xl text-white mb-4">
                        Ready to Find Your Next Role?
                    </h2>
                    <p className="text-slate-400 mb-8">
                        Start searching now and let AI guide your career path.
                    </p>
                    <button
                        onClick={() => navigate('/results?role=Software+Engineer&location=Remote')}
                        className="btn-primary inline-flex items-center gap-2"
                    >
                        Browse Latest Jobs <ArrowRight className="w-4 h-4" />
                    </button>
                </div>
            </section>
        </div>
    )
}
