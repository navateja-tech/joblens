# JobLens 🎯

A production-ready, full-stack web application designed for intelligent job searching, NLP-powered role analysis, and AI resume matching. Built with a sleek, modern monochrome UI that puts your data first.

![JobLens Banner](https://via.placeholder.com/1200x400/18181b/ffffff?text=JobLens+-+AI+Job+Intelligence)

## 🌟 Key Features

- **Live Job Scraping** – Fetches real-time tech jobs across India via the JSearch API.
- **NLP Job Analysis** – Extracts must-have skills, required experience, and categorizes tools using local NLP models (spaCy + KeyBERT).
- **Resume Matcher** – Upload a PDF resume to get a highly contextual match score (0-100), powered by local SentenceTransformers and FAISS vector search.
- **Interactive AI Chat** – Have a conversation with Google Gemini about any job description directly in your dashboard.
- **Skill Gap Detection** – See exactly what skills you're missing compared to a specific job listing.
- **Location Explorer** – Browse current tech hiring trends by major Indian tech hubs.
- **Bookmarks** – Save and revisit favorite jobs seamlessly.

---

## 🏗️ Architecture Stack

| Layer | Technologies Used |
|-------|------------------|
| **Backend** | Python, FastAPI, SQLAlchemy, asyncpg, PostgreSQL |
| **Frontend** | React 18, Vite, TailwindCSS (Monochrome Theme), Lucide Icons |
| **NLP & AI** | spaCy, KeyBERT, SentenceTransformers, FAISS, Google Gemini SDK |
| **Data Aggregation** | RapidAPI (JSearch) |
| **Caching** | Redis |
| **DevOps** | Docker, Docker Compose |

---

## 🚀 Quick Setup Instructions (Running Locally)

Follow these steps exactly to run the complete stack on your local machine.

### Prerequisites
Before you start, ensure you have the following installed:
1. **Python 3.10+** (For the backend)
2. **Node.js 18+** (For the frontend)
3. **Docker Desktop** (Required to run the PostgreSQL database and Redis cache easily)
4. A free API key from [Google AI Studio](https://aistudio.google.com/) for the chat feature.
5. A free API key from [JSearch on RapidAPI](https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch) for live job data.

### Step 1: Clone the Repository
```bash
git clone https://github.com/your-username/JobLens.git
cd JobLens
```

### Step 2: Set Up Environment Variables
Create a file named `.env` in the root `job-intelligence` folder and paste the following, replacing the API keys with your own:

```env
POSTGRES_USER=jobuser
POSTGRES_PASSWORD=jobpassword
POSTGRES_DB=jobdb
DATABASE_URL=postgresql+asyncpg://jobuser:jobpassword@localhost:5432/jobdb
REDIS_URL=redis://localhost:6379

SECRET_KEY=your-super-secret-key-change-this
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Live APIs
RAPIDAPI_KEY=your_rapid_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# Settings
HEADLESS_BROWSER=true
MAX_UPLOAD_SIZE_MB=10
SPACY_MODEL=en_core_web_sm
SENTENCE_TRANSFORMER_MODEL=all-MiniLM-L6-v2
RATE_LIMIT_PER_MINUTE=60
ENVIRONMENT=development
DEBUG=true
```

### Step 3: Start Infrastructure (Postgres & Redis)
You need the database and cache running before the backend can start. We will use Docker for this.
```bash
docker-compose up -d postgres redis
```

### Step 4: Install & Start the Backend (FastAPI)
Open a new terminal session.
```bash
cd backend

# Create and activate a virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download the required NLP model
python -m spacy download en_core_web_sm

# Start the server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
*The backend should now be running at `http://localhost:8000`*

### Step 5: Install & Start the Frontend (React)
Open a new terminal session.
```bash
cd frontend

# Install node modules
npm install

# Start the development server
npm run dev
```
*The frontend should now be running at `http://localhost:5173`*

**🎉 You're done! Open `http://localhost:5173` in your browser to experience JobLens.**

*(Alternatively, you can just double click `start.bat` on Windows after installing the prerequisites to launch both servers simultaneously).*

---

## 📡 Core API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/jobs/search?role=&location=` | Search jobs via JSearch |
| `GET` | `/jobs/by-location?location=` | Get companies hiring in a specific hub |
| `GET` | `/jobs/{id}` | Job detail + Automatic NLP analysis |
| `POST` | `/resume/analyze` | Upload a PDF resume + get a vector match score |
| `POST` | `/chat/ask` | Chat with Gemini about a specific job description |

---

## 📝 Design Philosophy
JobLens takes a bold step away from hyper-colored interfaces. It utilizes a premium **Monochrome Design System** (slate, zinc, true black) to reduce visual fatigue during long job searches. We then strategically re-introduce vibrant semantic colors (emerald greens, cyan blues, amber warnings) *only* on the most critical data points—like your match score and missing framework requirements—allowing important information to instantly catch your eye.
