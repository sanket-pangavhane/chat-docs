# ChatDoc - RAG System

A complete RAG (Retrieval-Augmented Generation) system that allows users to upload PDF documents and chat with them using AI. Built with FastAPI backend, Next.js frontend, and PostgreSQL with pgvector for vector storage.

## Features

- **User Authentication**: JWT-based registration and login
- **PDF Upload**: Upload and process PDF documents with automatic text extraction
- **Document Management**: View, search, and delete your uploaded documents
- **AI Chat**: Chat with your documents using OpenAI's GPT models
- **Vector Search**: Efficient similarity search using pgvector
- **User Isolation**: Each user's documents are completely isolated
- **Modern UI**: Responsive design with Tailwind CSS and Shadcn/ui components

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Database with pgvector extension
- **SQLAlchemy** - ORM for database operations
- **LangChain** - Document processing and text splitting
- **OpenAI** - Embeddings and chat completion
- **JWT** - Authentication and authorization

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **Shadcn/ui** - Modern UI components
- **TanStack Query** - Server state management
- **Zustand** - Client state management

## Quick Start with Docker

### Prerequisites
- Docker and Docker Compose installed
- OpenAI API key

### Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd RAG
   ```

2. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your OpenAI API key:
   ```env
   OPENAI_API_KEY=your-openai-api-key-here
   ```

3. **Start the application**
   ```bash
   docker-compose up --build
   ```

4. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key (required) | - |
| `POSTGRES_DB` | Database name | `rag_db` |
| `POSTGRES_USER` | Database user | `rag_user` |
| `POSTGRES_PASSWORD` | Database password | `rag_password_change_this_in_production` |
| `SECRET_KEY` | JWT secret key | `your-super-secret-key-change-this-in-production` |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration time | `30` |

## Development Setup

### Backend Development

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up database**
   ```bash
   docker-compose up database -d
   python setup_db.py
   ```

5. **Run the backend**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

### Frontend Development

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Run the frontend**
   ```bash
   npm run dev
   ```

## API Endpoints

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login user

### Documents
- `GET /documents/` - Get user's documents
- `POST /documents/upload` - Upload a PDF document
- `DELETE /documents/{document_id}` - Delete a document

### Chat
- `GET /chat/sessions` - Get user's chat sessions
- `POST /chat/sessions` - Create a new chat session
- `POST /chat/sessions/{session_id}/messages` - Send a message

## Project Structure

```
RAG/
├── backend/
│   ├── app/
│   │   ├── api/           # API routes
│   │   ├── core/          # Core functionality
│   │   ├── models/        # Database models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   └── utils/         # Utilities
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/           # Next.js app directory
│   │   ├── components/    # React components
│   │   ├── hooks/         # Custom hooks
│   │   ├── lib/           # Utilities and API
│   │   └── stores/        # State management
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── .env
└── README.md
```

## Security Notes

⚠️ **Important**: 
1. Change the default database password in `.env`
2. Generate a strong JWT secret key
3. Use environment-specific configuration
4. Configure proper CORS origins

## Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   - Ensure your OpenAI API key is correctly set in `.env`
   - Verify the key has sufficient credits

2. **Database Connection Error**
   - Wait for the database to fully initialize (check logs)
   - Ensure PostgreSQL service is healthy

3. **Frontend Can't Connect to Backend**
   - Verify backend is running on port 8000
   - Check CORS configuration in backend

### Logs

View logs for debugging:
```bash
# All services
docker-compose logs

# Specific service
docker-compose logs backend
docker-compose logs frontend
docker-compose logs database
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request
