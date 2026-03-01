import { Trophy, AlertTriangle, CheckCircle, TrendingUp } from 'lucide-react'

function getScoreColor(score) {
    if (score >= 80) return { bar: 'from-emerald-500 to-green-400', text: 'text-emerald-400', ring: '#10b981' }
    if (score >= 60) return { bar: 'from-sky-500 to-cyan-400', text: 'text-sky-400', ring: '#0ea5e9' }
    if (score >= 40) return { bar: 'from-amber-500 to-yellow-400', text: 'text-amber-400', ring: '#f59e0b' }
    return { bar: 'from-red-500 to-rose-400', text: 'text-red-400', ring: '#ef4444' }
}

function getLabel(score) {
    if (score >= 80) return { text: 'Excellent Match', icon: Trophy }
    if (score >= 60) return { text: 'Good Match', icon: TrendingUp }
    if (score >= 40) return { text: 'Moderate Match', icon: AlertTriangle }
    return { text: 'Low Match', icon: AlertTriangle }
}

function parseMarkdown(text) {
    const parts = text.split(/(\*\*.*?\*\*)/g)
    return parts.map((part, i) => {
        if (part.startsWith('**') && part.endsWith('**')) {
            return <strong key={i} className="text-white font-semibold">{part.slice(2, -2)}</strong>
        }
        return part
    })
}

export default function MatchScore({ result }) {
    if (!result) return null

    const { match_score, missing_skills, suggested_keywords, improvement_tips, matched_skills } = result
    const colors = getScoreColor(match_score)
    const label = getLabel(match_score)
    const LabelIcon = label.icon

    return (
        <div className="space-y-6 animate-slide-up">
            {/* Score Display */}
            <div className="glass-card p-6 flex items-center gap-6">
                {/* Circular indicator */}
                <div className="relative flex-shrink-0">
                    <svg className="w-24 h-24 -rotate-90" viewBox="0 0 100 100">
                        <circle cx="50" cy="50" r="40" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="10" />
                        <circle
                            cx="50" cy="50" r="40" fill="none"
                            stroke={colors.ring} strokeWidth="10"
                            strokeDasharray={`${2 * Math.PI * 40}`}
                            strokeDashoffset={`${2 * Math.PI * 40 * (1 - match_score / 100)}`}
                            strokeLinecap="round"
                            style={{ transition: 'stroke-dashoffset 1s ease-out' }}
                        />
                    </svg>
                    <div className="absolute inset-0 flex flex-col items-center justify-center">
                        <span className={`text-2xl font-bold ${colors.text}`}>{match_score}%</span>
                    </div>
                </div>

                {/* Label & Bar */}
                <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                        <LabelIcon className={`w-5 h-5 ${colors.text}`} />
                        <span className={`font-semibold ${colors.text}`}>{label.text}</span>
                    </div>
                    <div className="h-2 rounded-full bg-white/10 overflow-hidden">
                        <div
                            className={`h-full rounded-full bg-gradient-to-r ${colors.bar} transition-all duration-1000`}
                            style={{ width: `${match_score}%` }}
                        />
                    </div>
                    <p className="text-xs text-slate-500 mt-1.5">Resume-to-job compatibility score</p>
                </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {/* Matched Skills */}
                {matched_skills?.length > 0 && (
                    <div className="glass-card p-4 space-y-3">
                        <h4 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
                            <CheckCircle className="w-4 h-4 text-emerald-400" />
                            Matched Skills
                        </h4>
                        <div className="flex flex-wrap gap-1.5">
                            {matched_skills.map(s => (
                                <span key={s} className="skill-tag-green text-xs capitalize">{s}</span>
                            ))}
                        </div>
                    </div>
                )}

                {/* Missing Skills */}
                {missing_skills?.length > 0 && (
                    <div className="glass-card p-4 space-y-3">
                        <h4 className="text-sm font-semibold text-slate-200 flex items-center gap-2">
                            <AlertTriangle className="w-4 h-4 text-red-400" />
                            Missing Skills
                        </h4>
                        <div className="flex flex-wrap gap-1.5">
                            {missing_skills.map(s => (
                                <span key={s} className="skill-tag-red text-xs capitalize">{s}</span>
                            ))}
                        </div>
                    </div>
                )}
            </div>

            {/* Suggested Keywords */}
            {suggested_keywords?.length > 0 && (
                <div className="glass-card p-4 space-y-3">
                    <h4 className="text-sm font-semibold text-slate-200">💡 Add These Keywords to Your Resume</h4>
                    <div className="flex flex-wrap gap-1.5">
                        {suggested_keywords.map(kw => (
                            <span key={kw} className="skill-tag-amber text-xs capitalize">{kw}</span>
                        ))}
                    </div>
                </div>
            )}

            {/* Improvement Tips */}
            {improvement_tips?.length > 0 && (
                <div className="glass-card p-4 space-y-4">
                    <h4 className="text-sm font-semibold text-slate-200">🚀 Strategic Improvement Tips</h4>
                    <ul className="space-y-4">
                        {improvement_tips.map((tip, i) => (
                            <li key={i} className="text-sm text-slate-300 flex items-start gap-3 bg-white/5 p-3 rounded-lg border border-white/5">
                                <span className={`font-bold mt-0.5 flex-shrink-0 ${colors.text}`}>›</span>
                                <span className="leading-relaxed">{parseMarkdown(tip)}</span>
                            </li>
                        ))}
                    </ul>
                </div>
            )}
        </div>
    )
}
