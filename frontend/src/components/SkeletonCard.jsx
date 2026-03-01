export default function SkeletonCard() {
    return (
        <div className="glass-card p-6 space-y-4">
            <div className="flex items-start justify-between">
                <div className="space-y-2 flex-1">
                    <div className="h-4 w-24 rounded shimmer bg-white/5" />
                    <div className="h-5 w-48 rounded shimmer bg-white/5" />
                </div>
                <div className="w-10 h-10 rounded-xl shimmer bg-white/5" />
            </div>
            <div className="space-y-2">
                <div className="h-3 w-full rounded shimmer bg-white/5" />
                <div className="h-3 w-4/5 rounded shimmer bg-white/5" />
                <div className="h-3 w-3/5 rounded shimmer bg-white/5" />
            </div>
            <div className="flex gap-2">
                <div className="h-6 w-16 rounded-full shimmer bg-white/5" />
                <div className="h-6 w-20 rounded-full shimmer bg-white/5" />
                <div className="h-6 w-14 rounded-full shimmer bg-white/5" />
            </div>
            <div className="flex items-center justify-between pt-2">
                <div className="h-4 w-20 rounded shimmer bg-white/5" />
                <div className="h-8 w-24 rounded-lg shimmer bg-white/5" />
            </div>
        </div>
    )
}
