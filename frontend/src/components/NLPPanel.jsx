import {
    Brain, CheckCircle2, Lightbulb, Wrench, Clock, Tag, TrendingUp, Star
} from 'lucide-react'

function Section({ icon: Icon, title, children, color = 'text-brand-400' }) {
    return (
        <div className="space-y-3">
            <h3 className="flex items-center gap-2 text-sm font-semibold text-slate-200">
                <Icon className={`w-4 h-4 ${color}`} />
                {title}
            </h3>
            {children}
        </div>
    )
}

function parseMarkdown(text) {
    // Basic parser for **bold** text
    const parts = text.split(/(\*\*.*?\*\*)/g)
    return parts.map((part, i) => {
        if (part.startsWith('**') && part.endsWith('**')) {
            return <strong key={i} className="text-white font-semibold">{part.slice(2, -2)}</strong>
        }
        return part
    })
}

export default function NLPPanel({ analysis }) {
    if (!analysis) {
        return (
            <div className="glass-card p-6 text-center text-slate-500 text-sm">
                NLP analysis not available for this job.
            </div>
        )
    }

    const {
        must_have_skills = [],
        good_to_have_skills = [],
        tools = [],
        experience_required,
        top_keywords = [],
        resume_suggestions = [],
    } = analysis

    return (
        <div className="space-y-6 animate-fade-in">
            {/* Header */}
            <div className="flex items-center gap-3 pb-2 border-b border-white/10">
                <div className="w-8 h-8 rounded-lg bg-brand-500/20 flex items-center justify-center">
                    <Brain className="w-4 h-4 text-brand-400" />
                </div>
                <div>
                    <h2 className="font-semibold text-slate-100 text-base">AI Job Analysis</h2>
                    <p className="text-xs text-slate-500">Powered by NLP + skill intelligence</p>
                </div>
            </div>

            {/* Must-have skills */}
            {must_have_skills.length > 0 && (
                <Section icon={CheckCircle2} title="Must-Have Skills" color="text-emerald-400">
                    <div className="flex flex-wrap gap-2">
                        {must_have_skills.map(skill => (
                            <span key={skill} className="skill-tag-green capitalize">{skill}</span>
                        ))}
                    </div>
                </Section>
            )}

            {/* Good-to-have */}
            {good_to_have_skills.length > 0 && (
                <Section icon={Star} title="Good to Have" color="text-amber-400">
                    <div className="flex flex-wrap gap-2">
                        {good_to_have_skills.map(skill => (
                            <span key={skill} className="skill-tag-amber capitalize">{skill}</span>
                        ))}
                    </div>
                </Section>
            )}

            {/* Tools */}
            {tools.length > 0 && (
                <Section icon={Wrench} title="Tools & Technologies" color="text-indigo-400">
                    <div className="flex flex-wrap gap-2">
                        {tools.map(tool => (
                            <span key={tool} className="skill-tag capitalize">{tool}</span>
                        ))}
                    </div>
                </Section>
            )}

            {/* Experience */}
            {experience_required && (
                <Section icon={Clock} title="Experience Required" color="text-sky-400">
                    <div className="flex items-center gap-2">
                        <p className="text-sm font-semibold text-slate-300">{experience_required}</p>
                    </div>
                </Section>
            )}

            {/* Top Keywords */}
            {top_keywords.length > 0 && (
                <Section icon={Tag} title="Top Keywords" color="text-fuchsia-400">
                    <div className="flex flex-wrap gap-2">
                        {top_keywords.map(kw => (
                            <span
                                key={kw}
                                className="px-2.5 py-1 rounded-full text-xs bg-fuchsia-500/10 text-fuchsia-300 border border-fuchsia-500/20 capitalize"
                            >
                                {kw}
                            </span>
                        ))}
                    </div>
                </Section>
            )}

            {/* Resume Suggestions */}
            {resume_suggestions.length > 0 && (
                <Section icon={TrendingUp} title="Strategic Job Insights" color="text-orange-400">
                    <ul className="space-y-4">
                        {resume_suggestions.map((tip, i) => (
                            <li key={i} className="flex items-start gap-3 bg-white/5 p-4 rounded-xl border border-white/5">
                                <Lightbulb className="w-5 h-5 text-orange-400 flex-shrink-0 mt-0.5" />
                                <span className="text-sm text-slate-300 leading-relaxed">
                                    {parseMarkdown(tip)}
                                </span>
                            </li>
                        ))}
                    </ul>
                </Section>
            )}
        </div>
    )
}
