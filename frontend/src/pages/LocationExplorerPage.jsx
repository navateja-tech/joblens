import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { jobsApi } from '../api/client'
import {
    MapPin, Search, Building2, Briefcase, ChevronDown, ChevronUp,
    ExternalLink, Loader2, ArrowRight, DollarSign, Clock
} from 'lucide-react'

// India-specific city list
const LOCATIONS = [
    'Remote (India)',
    'Bangalore', 'Hyderabad', 'Mumbai', 'Delhi', 'Chennai',
    'Pune', 'Kolkata', 'Ahmedabad', 'Jaipur', 'Noida',
    'Gurgaon', 'Kochi', 'Coimbatore', 'Chandigarh', 'Indore',
    'Bhopal', 'Nagpur', 'Surat', 'Lucknow', 'Patna',
    'Visakhapatnam', 'Mysore', 'Vadodara', 'Thiruvananthapuram',
]

const INDIAN_CITIES_SET = new Set(LOCATIONS.map(l => l.toLowerCase()))

const POPULAR_LOCATIONS = ['Bangalore', 'Hyderabad', 'Mumbai', 'Delhi', 'Pune', 'Remote (India)']

function RoleCard({ roleGroup, location }) {
    const navigate = useNavigate()
    const companiesList = roleGroup.companies.slice(0, 3).join(', ') +
        (roleGroup.companies.length > 3 ? ` and ${roleGroup.companies.length - 3} more` : '')

    return (
        <button
            onClick={() => navigate(`/results?role=${encodeURIComponent(roleGroup.job_title)}&location=${encodeURIComponent(location)}`)}
            className="glass-card p-6 w-full text-left group hover:border-brand-500/30 transition-all duration-300"
            style={{ borderColor: 'rgba(255,255,255,0.06)' }}>

            <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-4">
                    <div className="w-12 h-12 rounded-xl bg-surface-800
                        border border-surface-700/50 flex items-center justify-center flex-shrink-0
                        group-hover:bg-surface-700 transition-all">
                        <Briefcase className="w-6 h-6 text-slate-400 group-hover:scale-110 transition-transform" />
                    </div>
                    <div>
                        <h3 className="font-semibold text-lg text-slate-100 group-hover:text-white transition-colors">
                            {roleGroup.job_title}
                        </h3>
                        <div className="flex items-center gap-2 mt-1">
                            <Building2 className="w-3.5 h-3.5 text-slate-500 flex-shrink-0" />
                            <span className="text-sm text-slate-400 line-clamp-1">{companiesList}</span>
                        </div>
                    </div>
                </div>
                <div className="p-2 flex-shrink-0 rounded-full bg-white/5 text-slate-400 group-hover:text-white group-hover:bg-brand-500/20 transition-all ml-2">
                    <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </div>
            </div>

            <div className="flex items-center gap-3 mt-4 pt-4 border-t border-white/5">
                <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300 text-xs font-medium">
                    {roleGroup.companies.length} Hiring Compan{roleGroup.companies.length === 1 ? 'y' : 'ies'}
                </span>
                <span className="flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/5 text-slate-300 text-xs font-medium">
                    {roleGroup.total_openings} Opening{roleGroup.total_openings === 1 ? '' : 's'}
                </span>
            </div>
        </button>
    )
}

function SkeletonRoleCard() {
    return (
        <div className="glass-card p-6 animate-pulse">
            <div className="flex items-center gap-4 mb-4">
                <div className="w-12 h-12 rounded-xl bg-white/5" />
                <div className="space-y-2 flex-1">
                    <div className="h-4 w-3/4 bg-white/5 rounded" />
                    <div className="h-3 w-1/2 bg-white/5 rounded" />
                </div>
            </div>
            <div className="mt-4 pt-4 border-t border-white/5 flex gap-3">
                <div className="h-6 w-32 bg-white/5 rounded-full" />
                <div className="h-6 w-24 bg-white/5 rounded-full" />
            </div>
        </div>
    )
}

export default function LocationExplorerPage() {
    const [locationInput, setLocationInput] = useState('')
    const [selectedLocation, setSelectedLocation] = useState('')
    const [rolesGrouped, setRolesGrouped] = useState([])
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')
    const [searched, setSearched] = useState(false)

    const handleExplore = async (loc) => {
        const target = loc || locationInput.trim()
        if (!target) return
        setSelectedLocation(target)
        setLoading(true)
        setError('')
        setSearched(true)
        setRolesGrouped([])

        try {
            const data = await jobsApi.byLocation(target)

            // Group the data by role.
            // data is Array of Companies: { company_name, location, roles: [{job_title, ...}] }
            const rolesMap = new Map()
            data.forEach(company => {
                company.roles.forEach(role => {
                    const title = role.job_title
                    if (!rolesMap.has(title)) {
                        rolesMap.set(title, {
                            job_title: title,
                            companies: new Set(),
                            total_openings: 0
                        })
                    }
                    const r = rolesMap.get(title)
                    r.companies.add(company.company_name)
                    r.total_openings += 1
                })
            })

            const rolesArray = Array.from(rolesMap.values()).map(r => ({
                job_title: r.job_title,
                companies: Array.from(r.companies),
                total_openings: r.total_openings
            })).sort((a, b) => b.companies.length - a.companies.length)

            setRolesGrouped(rolesArray)
        } catch (err) {
            setError(err.message || 'Failed to load roles. Make sure the backend is running.')
        } finally {
            setLoading(false)
        }
    }

    const handleSubmit = (e) => {
        e.preventDefault()
        handleExplore()
    }

    return (
        <div className="min-h-screen">
            {/* Hero */}
            <section className="relative overflow-hidden py-20 px-4">
                <div className="absolute inset-0 bg-hero-gradient" />
                <div className="absolute inset-0"
                    style={{
                        backgroundImage:
                            'radial-gradient(ellipse at 40% 30%, rgba(6,182,212,0.15) 0%, transparent 60%), radial-gradient(ellipse at 80% 70%, rgba(42,155,249,0.10) 0%, transparent 60%)',
                    }}
                />
                <div className="absolute inset-0 opacity-30"
                    style={{
                        backgroundImage:
                            'linear-gradient(rgba(255,255,255,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.03) 1px, transparent 1px)',
                        backgroundSize: '40px 40px',
                    }}
                />

                <div className="relative max-w-3xl mx-auto text-center">
                    <div className="flex flex-col items-center gap-3 mb-8">
                        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full
                            bg-surface-800 border border-surface-700/50 text-slate-300 text-sm font-medium">
                            <MapPin className="w-4 h-4" />
                            Explore Roles by Location
                        </div>
                        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full
                            bg-surface-800 border border-surface-700/50 text-slate-400 text-xs font-medium">
                            🇮🇳 India-only job market
                        </div>
                    </div>

                    <h1 className="font-display font-bold text-4xl sm:text-5xl lg:text-6xl text-white
                        leading-tight mb-4">
                        What Roles are Open {' '}
                        <span className="gradient-text">Near You?</span>
                    </h1>
                    <p className="text-slate-300 text-lg max-w-xl mx-auto mb-10 leading-relaxed">
                        Enter a city or choose remote — securely browse available job roles and instantly
                        discover all matching companies hiring near you.
                    </p>

                    {/* Search Form */}
                    <form onSubmit={handleSubmit}
                        className="glass-card p-2 flex flex-col sm:flex-row gap-2 max-w-xl mx-auto"
                        id="location-explore-form">
                        <div className="flex items-center gap-2 px-3 py-3 flex-1">
                            <MapPin className="w-4 h-4 text-slate-500 flex-shrink-0" />
                            <select
                                value={locationInput}
                                onChange={e => setLocationInput(e.target.value)}
                                className="flex-1 bg-transparent text-slate-200 focus:outline-none text-sm
                                    cursor-pointer"
                                id="location-explore-select"
                            >
                                <option value="" className="bg-surface-900 text-slate-400">
                                    — Select a location —
                                </option>
                                {LOCATIONS.map(l => (
                                    <option key={l} value={l} className="bg-surface-900">{l}</option>
                                ))}
                            </select>
                        </div>
                        <button type="submit"
                            disabled={!locationInput || loading}
                            className="btn-primary flex items-center justify-center gap-2 sm:px-8
                                disabled:opacity-50 disabled:cursor-not-allowed"
                            id="explore-btn">
                            {loading
                                ? <><Loader2 className="w-4 h-4 animate-spin" /> Searching…</>
                                : <><Search className="w-4 h-4" /> Explore</>
                            }
                        </button>
                    </form>

                    {/* Quick picks */}
                    <div className="flex flex-wrap gap-2 justify-center mt-5">
                        {POPULAR_LOCATIONS.map(loc => (
                            <button
                                key={loc}
                                onClick={() => { setLocationInput(loc); handleExplore(loc) }}
                                className="text-xs px-3 py-1.5 rounded-full border border-surface-700/50
                                    text-slate-400 hover:border-slate-500 hover:text-slate-200
                                    transition-all"
                            >
                                {loc}
                            </button>
                        ))}
                    </div>
                </div>
            </section>

            {/* Results */}
            <section className="max-w-7xl mx-auto px-4 pb-20">
                {/* Loading */}
                {loading && (
                    <div>
                        <div className="flex items-center justify-between mb-6">
                            <div className="h-6 w-56 bg-white/5 rounded animate-pulse" />
                        </div>
                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
                            {[1, 2, 3, 4, 5, 6, 7, 8].map(i => <SkeletonRoleCard key={i} />)}
                        </div>
                    </div>
                )}

                {/* Error */}
                {!loading && error && (
                    <div className="text-center py-16">
                        <div className="w-16 h-16 rounded-2xl bg-surface-800 flex items-center justify-center
                            mx-auto mb-4">
                            <Search className="w-8 h-8 text-slate-400" />
                        </div>
                        <p className="text-slate-300 font-medium mb-2">Something went wrong</p>
                        <p className="text-slate-500 text-sm">{error}</p>
                    </div>
                )}

                {/* Empty */}
                {!loading && !error && searched && rolesGrouped.length === 0 && (
                    <div className="text-center py-16">
                        <div className="w-16 h-16 rounded-2xl bg-slate-800 flex items-center justify-center
                            mx-auto mb-4">
                            <Briefcase className="w-8 h-8 text-slate-600" />
                        </div>
                        <p className="text-slate-300 font-medium mb-2">No roles found</p>
                        <p className="text-slate-500 text-sm">Try a different location</p>
                    </div>
                )}

                {/* Results grid */}
                {!loading && rolesGrouped.length > 0 && (
                    <div>
                        <div className="flex items-center justify-between mb-6">
                            <div>
                                <h2 className="text-xl font-semibold text-white">
                                    {rolesGrouped.length} Roles Available in{' '}
                                    <span className="gradient-text">{selectedLocation}</span>
                                </h2>
                                <p className="text-slate-400 text-sm mt-1">
                                    Click any role to see the list of companies hiring and their detailed job listings.
                                </p>
                            </div>
                        </div>
                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
                            {rolesGrouped.map((roleGroup, idx) => (
                                <RoleCard
                                    key={`${roleGroup.job_title}-${idx}`}
                                    roleGroup={roleGroup}
                                    location={selectedLocation}
                                />
                            ))}
                        </div>
                    </div>
                )}

                {/* Initial state */}
                {!loading && !searched && (
                    <div className="text-center py-20">
                        <div className="w-20 h-20 rounded-3xl bg-surface-800
                            border border-surface-700/50 flex items-center justify-center mx-auto mb-5">
                            <MapPin className="w-10 h-10 text-slate-400" />
                        </div>
                        <h3 className="text-xl font-semibold text-white mb-2">
                            Pick a Location to Get Started
                        </h3>
                        <p className="text-slate-400 text-sm max-w-md mx-auto">
                            Select a city above or click one of the popular locations to instantly see
                            which roles are in demand and which companies are hiring.
                        </p>
                    </div>
                )}
            </section>
        </div>
    )
}
