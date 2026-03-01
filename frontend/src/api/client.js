import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const client = axios.create({
    baseURL: BASE_URL,
    timeout: 120000, // Increased to 120s to allow local NLP models to load
    headers: { 'Content-Type': 'application/json' },
})

// Response interceptor – normalize errors
client.interceptors.response.use(
    (res) => res,
    (error) => {
        const message =
            error.response?.data?.detail ||
            error.response?.data?.message ||
            error.message ||
            'An unexpected error occurred'
        return Promise.reject(new Error(message))
    }
)

export const jobsApi = {
    search: (role, location, page = 1, limit = 20) =>
        client.get('/jobs/search', { params: { role, location, page, limit } }).then(r => r.data),

    getById: (id) =>
        client.get(`/jobs/${id}`).then(r => r.data),

    byLocation: (location) =>
        client.get('/jobs/by-location', { params: { location } }).then(r => r.data),
}

export const analysisApi = {
    nlp: (description) =>
        client.post('/analysis/nlp', { description }).then(r => r.data),

    skills: () =>
        client.get('/analysis/skills').then(r => r.data),
}

export const resumeApi = {
    analyze: (file, jobId) => {
        const form = new FormData()
        form.append('file', file)
        form.append('job_id', jobId)
        return client.post('/resume/analyze', form, {
            headers: { 'Content-Type': 'multipart/form-data' },
        }).then(r => r.data)
    },
}

export const chatApi = {
    ask: (jobId, message, history) =>
        client.post('/chat/ask', { job_id: jobId, message, history }).then(r => r.data),
}

export default client
