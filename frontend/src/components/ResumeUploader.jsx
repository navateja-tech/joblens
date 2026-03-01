import { useState, useRef } from 'react'
import { Upload, FileText, X, Loader2, Sparkles } from 'lucide-react'
import { resumeApi } from '../api/client'
import MatchScore from './MatchScore'
import toast from 'react-hot-toast'

export default function ResumeUploader({ jobId }) {
    const [file, setFile] = useState(null)
    const [loading, setLoading] = useState(false)
    const [result, setResult] = useState(null)
    const [drag, setDrag] = useState(false)
    const inputRef = useRef()

    const handleFile = (f) => {
        if (!f) return
        if (!f.name.toLowerCase().endsWith('.pdf')) {
            toast.error('Only PDF files are supported')
            return
        }
        if (f.size > 10 * 1024 * 1024) {
            toast.error('File too large (max 10MB)')
            return
        }
        setFile(f)
        setResult(null)
    }

    const handleDrop = (e) => {
        e.preventDefault()
        setDrag(false)
        const f = e.dataTransfer.files[0]
        handleFile(f)
    }

    const analyze = async () => {
        if (!file) return
        setLoading(true)
        try {
            const data = await resumeApi.analyze(file, jobId)
            setResult(data)
            toast.success('Resume analyzed successfully!')
        } catch (err) {
            toast.error(err.message || 'Analysis failed')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="space-y-6">
            <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-lg bg-surface-800 flex items-center justify-center">
                    <Sparkles className="w-4 h-4 text-slate-300" />
                </div>
                <div>
                    <h2 className="font-semibold text-slate-100">Resume Match Analysis</h2>
                    <p className="text-xs text-slate-500">Upload your PDF resume to see how well you match</p>
                </div>
            </div>

            {/* Drop zone */}
            {!file ? (
                <div
                    className={`relative border-2 border-dashed rounded-2xl p-8 transition-all duration-200 cursor-pointer text-center
            ${drag ? 'border-brand-400 bg-brand-500/10' : 'border-slate-700 hover:border-brand-500/50 hover:bg-white/5'}`}
                    onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
                    onDragLeave={() => setDrag(false)}
                    onDrop={handleDrop}
                    onClick={() => inputRef.current?.click()}
                >
                    <input
                        ref={inputRef}
                        type="file"
                        accept=".pdf"
                        className="hidden"
                        onChange={(e) => handleFile(e.target.files[0])}
                        id="resume-upload-input"
                    />
                    <Upload className="w-10 h-10 text-slate-500 mx-auto mb-3" />
                    <p className="text-sm font-medium text-slate-300 mb-1">
                        Drop your resume here or <span className="text-brand-400">browse</span>
                    </p>
                    <p className="text-xs text-slate-500">PDF only · Max 10MB</p>
                </div>
            ) : (
                /* File preview */
                <div className="glass-card p-4 flex items-center gap-3">
                    <div className="w-10 h-10 rounded-lg bg-surface-800 flex items-center justify-center flex-shrink-0">
                        <FileText className="w-5 h-5 text-slate-300" />
                    </div>
                    <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-slate-200 truncate">{file.name}</p>
                        <p className="text-xs text-slate-500">{(file.size / 1024).toFixed(1)} KB</p>
                    </div>
                    <button
                        onClick={() => { setFile(null); setResult(null) }}
                        className="p-1.5 rounded-lg hover:bg-white/10 text-slate-500 hover:text-slate-300 transition-colors"
                    >
                        <X className="w-4 h-4" />
                    </button>
                </div>
            )}

            {/* Analyze button */}
            {file && !result && (
                <button
                    onClick={analyze}
                    disabled={loading}
                    className="btn-primary w-full flex items-center justify-center gap-2"
                    id="analyze-resume-btn"
                >
                    {loading ? (
                        <><Loader2 className="w-4 h-4 animate-spin" /> Analyzing Resume...</>
                    ) : (
                        <><Sparkles className="w-4 h-4" /> Analyze Match Score</>
                    )}
                </button>
            )}

            {/* Results */}
            {result && <MatchScore result={result} />}
        </div>
    )
}
