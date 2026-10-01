# Quran Intelligence

Quran Intelligence is a modern, semantic search platform for exploring the Quran. By leveraging advanced natural language processing (NLP) and vector embeddings, the platform enables users to perform intelligent semantic searches, discover deeply curated topics, and explore textual analytics across the Quran.

---

https://github.com/user-attachments/assets/a01c12ba-2522-4c08-bb70-da56621eb8d5

---

## Features

- **Semantic Search**: Powered by `bge-m3` and FAISS for instant, context-aware verse retrieval.
- **Topic Curation**: Pre-compiled, highly relevant verses grouped by themes like Patience, Mercy, and Justice.
- **Contextual Reading**: Seamlessly view verses with their surrounding context (previous/next Ayah).
- **Text Analytics**: Built-in endpoints to analyze word frequencies and patterns across translations.
- **Modern Architecture**: Fast backend powered by FastAPI, with a dynamic frontend built on React and Vite.

## Architecture overview

The application is split into two primary microservices:

1. **Backend (Python / FastAPI)**
   - **API Layer**: Exposes endpoints via organized routers.
   - **Services Layer**: Houses the `ai_service` for FAISS indexing and `bge-m3` inferences.
   - **Data Layer**: Asynchronous SQLite connections using `aiosqlite`.
   - **Validation**: Strict input/output validation via Pydantic models.

2. **Frontend (React / Vite)**
   - **UI Components**: Built with Tailwind CSS and Framer Motion for smooth animations.
   - **State & Data**: Managed via TanStack Query (React Query) for intelligent caching and fetching.
   - **Performance**: Lazy-loaded routes and optimized asset delivery via Vite.

## Quick Start

### Prerequisites
- [Python 3.10+](https://www.python.org/downloads/)
- [Node.js 18+](https://nodejs.org/) & [pnpm](https://pnpm.io/)
- [uv](https://github.com/astral-sh/uv) (for ultra-fast Python package management)

### 1. Backend Setup

```bash
cd backend
# Create a virtual environment and install dependencies
uv venv
.venv\Scripts\activate
uv pip install -r requirements.txt

# Run the FastAPI server (Default: http://127.0.0.1:8000)
uvicorn main:app --reload
```

### 2. Frontend Setup

```bash
cd frontend
# Install dependencies
pnpm install

# Start the Vite development server (Default: http://localhost:5173)
pnpm run dev
```

## 📖 API Reference (Highlights)

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/surahs` | Retrieves a list of all 114 Surahs. |
| `GET` | `/api/surahs/{id}` | Retrieves all verses for a specific Surah. |
| `GET` | `/api/search?q={query}` | Performs a semantic AI search across the Quran. |
| `GET` | `/api/topics` | Retrieves curated themes and topics. |

## 🛠️ Built With

- **[FastAPI](https://fastapi.tiangolo.com/)** - Backend framework
- **[React](https://react.dev/) & [Vite](https://vitejs.dev/)** - Frontend architecture
- **[Tailwind CSS](https://tailwindcss.com/)** - Styling
- **[FAISS](https://faiss.ai/)** - Vector similarity search
- **[SentenceTransformers](https://www.sbert.net/)** - Embedding models
