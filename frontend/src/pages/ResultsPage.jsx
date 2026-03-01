import { useState, useEffect } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import { Search, Filter, ChevronLeft, ChevronRight, AlertCircle, Loader2, MapPin, Briefcase } from 'lucide-react'
import { jobsApi } from '../api/client'
import JobCard from '../components/JobCard'
import SkeletonCard from '../components/SkeletonCard'
import toast from 'react-hot-toast'

export default function ResultsPage() {
    const [searchParams, setSearchParams] = useSearchParams()
    const [jobs, setJobs] = useState([])
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState(null)
    const [page, setPage] = useState(1)
    const [roleInput, setRoleInput] = useState(searchParams.get('role') || '')
    const [locationInput, setLocationInput] = useState(searchParams.get('location') || 'Remote')

    const currentRole = searchParams.get('role') || ''
    const currentLocation = searchParams.get('location') || 'Remote'

    useEffect(() => {
        if (currentRole) {
            fetchJobs(currentRole, currentLocation, 1)
        }
    }, [currentRole, currentLocation])

    const fetchJobs = async (role, location, pg = 1) => {
        setLoading(true)
        setError(null)
        try {
            const data = await jobsApi.search(role, location, pg)
            setJobs(data)
            setPage(pg)
        } catch (err) {
            setError(err.message)
            toast.error(err.message)
        } finally {
            setLoading(false)
        }
    }

    const handleSearch = (e) => {
        e.preventDefault()
        if (!roleInput.trim()) return
        setSearchParams({ role: roleInput, location: locationInput })
    }

    return (
        <div className="min-h-screen py-8 px-4 max-w-7xl mx-auto">
            {/* Search bar */}
            <div className="mb-8">
                <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-3">
                    <div className="flex items-center gap-2 flex-1 glass-card px-4 py-3">
                        <Briefcase className="w-4 h-4 text-slate-500 flex-shrink-0" />
                        <input
                            type="text"
                            placeholder="Job role..."
                            value={roleInput}
                            onChange={e => setRoleInput(e.target.value)}
                            className="flex-1 bg-transparent text-slate-100 placeholder-slate-500 focus:outline-none text-sm"
                            id="results-role-input"
                        />
                    </div>
                    <div className="flex items-center gap-2 glass-card px-4 py-3">
                        <MapPin className="w-4 h-4 text-slate-500 flex-shrink-0" />
                        <input
                            type="text"
                            placeholder="Location..."
                            value={locationInput}
                            onChange={e => setLocationInput(e.target.value)}
                            className="bg-transparent text-slate-100 placeholder-slate-500 focus:outline-none text-sm w-36"
                        />
                    </div>
                    <button type="submit" className="btn-primary flex items-center gap-2 px-6" id="results-search-btn">
                        <Search className="w-4 h-4" />
                        Search
                    </button>
                </form>
            </div>

            {/* Header */}
            {currentRole && (
                <div className="flex items-center justify-between mb-6">
                    <div>
                        <h1 className="font-display font-bold text-xl text-white">
                            {loading ? 'Searching...' : `${jobs.length} jobs found`}
                        </h1>
                        <p className="text-slate-500 text-sm mt-0.5">
                            "{currentRole}" in {currentLocation}
                        </p>
                    </div>
                    <Link to="/" className="btn-secondary flex items-center gap-2 text-sm">
                        <ChevronLeft className="w-4 h-4" /> Back
                    </Link>
                </div>
            )}

            {/* Loading grid */}
            {loading && (
                <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
                    {Array.from({ length: 9 }).map((_, i) => (
                        <SkeletonCard key={i} />
                    ))}
                </div>
            )}

            {/* Error */}
            {error && !loading && (
                <div className="glass-card p-8 text-center">
                    <AlertCircle className="w-12 h-12 text-slate-400 mx-auto mb-4" />
                    <p className="text-slate-300 font-medium mb-2">Search failed</p>
                    <p className="text-slate-500 text-sm mb-4">{error}</p>
                    <button
                        onClick={() => fetchJobs(currentRole, currentLocation)}
                        className="btn-secondary text-sm"
                    >
                        Try again
                    </button>
                </div>
            )}

            {/* Empty state */}
            {!loading && !error && jobs.length === 0 && currentRole && (
                <div className="glass-card p-12 text-center">
                    <Briefcase className="w-12 h-12 text-slate-600 mx-auto mb-4" />
                    <p className="text-slate-300 font-medium mb-2">No jobs found</p>
                    <p className="text-slate-500 text-sm">Try a different role or location</p>
                </div>
            )}

            {/* Job grid */}
            {!loading && !error && jobs.length > 0 && (
                <>
                    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
                        {jobs.map(job => (
                            <JobCard key={job.id} job={job} />
                        ))}
                    </div>

                    {/* Pagination */}
                    <div className="flex items-center justify-center gap-3 mt-10">
                        <button
                            className="btn-secondary flex items-center gap-1.5 text-sm"
                            onClick={() => fetchJobs(currentRole, currentLocation, Math.max(1, page - 1))}
                            disabled={page === 1 || loading}
                        >
                            <ChevronLeft className="w-4 h-4" /> Prev
                        </button>
                        <span className="text-sm text-slate-500 px-3">Page {page}</span>
                        <button
                            className="btn-secondary flex items-center gap-1.5 text-sm"
                            onClick={() => fetchJobs(currentRole, currentLocation, page + 1)}
                            disabled={jobs.length < 20 || loading}
                        >
                            Next <ChevronRight className="w-4 h-4" />
                        </button>
                    </div>
                </>
            )}

            {/* Landing state */}
            {!currentRole && !loading && (
                <div className="glass-card p-12 text-center">
                    <Search className="w-12 h-12 text-slate-600 mx-auto mb-4" />
                    <p className="text-slate-300 font-medium mb-2">Enter a job role to start searching</p>
                    <p className="text-slate-500 text-sm">e.g. "Python Developer", "Data Scientist"</p>
                </div>
            )}
        </div>
    )
}
