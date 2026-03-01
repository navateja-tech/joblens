import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import HomePage from './pages/HomePage'
import ResultsPage from './pages/ResultsPage'
import JobDetailPage from './pages/JobDetailPage'
import BookmarksPage from './pages/BookmarksPage'
import LocationExplorerPage from './pages/LocationExplorerPage'

export default function App() {
    return (
        <div className="min-h-screen bg-surface-950 flex flex-col">
            <Navbar />
            <main className="flex-1">
                <Routes>
                    <Route path="/" element={<HomePage />} />
                    <Route path="/results" element={<ResultsPage />} />
                    <Route path="/explore" element={<LocationExplorerPage />} />
                    <Route path="/jobs/:id" element={<JobDetailPage />} />
                    <Route path="/bookmarks" element={<BookmarksPage />} />
                </Routes>
            </main>
        </div>
    )
}
