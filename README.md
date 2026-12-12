**# EduMind AI â€“ Intelligent Personalized Learning \& Knowledge Platform**



**EduMind AI is a full-stack, AI-powered personalized learning platform that helps students improve their learning through AI tutoring, adaptive learning paths, assessments, knowledge retrieval, progress analytics, and machine-learning-based practice recommendations.**



**## Key Features**



**### 1. Learning Management System**

**- Student, instructor, and administrator roles.**

**- Course and lesson management.**

**- Course enrollment and lesson progress tracking.**

**- Student learning goals and skill tracking.**

**- Personalized course and lesson recommendations.**

**- Adaptive learning paths.**



**### 2. AI-Powered Learning**

**- Conversational AI tutor powered by Google Gemini.**

**- Context-aware tutoring conversations.**

**- AI-generated practice quizzes.**

**- Automated quiz scoring and explanations.**

**- Student skill progression based on assessment performance.**



**### 3. Knowledge Base and RAG**

**- Upload PDF, DOCX, and PPTX documents.**

**- Document processing and text extraction.**

**- Document-based question answering.**

**- Semantic search using PostgreSQL and pgvector.**

**- Retrieval-Augmented Generation (RAG).**

**- Source-aware answers with document references.**



**### 4. Machine Learning**

**- Student practice prediction.**

**- Practice recommendation probabilities.**

**- FastAPI-based model inference service.**

**- Prediction history and dashboard integration.**



**\*\*Important:\*\* The current ML demonstration model uses synthetic training data. Its predictions are experimental and are not intended for real student evaluation or consequential decisions.**



**### 5. Analytics Dashboard**

**- Student learning progress.**

**- Assessment performance.**

**- Skill proficiency tracking.**

**- Learning goal progress.**

**- Recommended lessons.**

**- ML prediction history.**



**## Technology Stack**



**| Layer | Technologies |**

**|---|---|**

**| Frontend | React 19, Vite, React Router, Bootstrap 5 |**

**| Backend | Python, Django, Django REST Framework |**

**| Authentication | JWT, Simple JWT |**

**| API Documentation | drf-spectacular, Swagger UI |**

**| Database | PostgreSQL, pgvector |**

**| AI Integration | Google Gemini, Google GenAI |**

**| RAG | Embeddings, vector similarity search |**

**| Machine Learning | NumPy, Pandas, Scikit-learn, Joblib |**

**| ML API | FastAPI, Uvicorn |**

**| Document Processing | pypdf, python-docx, python-pptx |**

**| Containers | Docker, Docker Compose, Nginx |**



**## System Architecture**



**```mermaid**

**flowchart TD**

&#x20;   **A\[Student / Instructor / Admin] --> B\[React Frontend]**

&#x20;   **B --> C\[Django REST API]**

&#x20;   **C --> D\[(PostgreSQL + pgvector)]**

&#x20;   **C --> E\[Google Gemini]**

&#x20;   **C --> F\[FastAPI ML Service]**

&#x20;   **C --> G\[RAG Knowledge Base]**

&#x20;   **G --> D**

&#x20;   **F --> H\[ML Prediction Model]**

**```**



**## Project Structure**



**```text**

**edumind-ai/**

**â”œâ”€â”€ ai\_engine/**

**â”œâ”€â”€ backend/**

**â”‚   â”œâ”€â”€ apps/**

**â”‚   â”‚   â”œâ”€â”€ ai\_tutor/**

**â”‚   â”‚   â”œâ”€â”€ analytics/**

**â”‚   â”‚   â”œâ”€â”€ assessments/**

**â”‚   â”‚   â”œâ”€â”€ courses/**

**â”‚   â”‚   â”œâ”€â”€ enrollments/**

**â”‚   â”‚   â”œâ”€â”€ knowledge\_base/**

**â”‚   â”‚   â”œâ”€â”€ lessons/**

**â”‚   â”‚   â”œâ”€â”€ ml\_predictions/**

**â”‚   â”‚   â”œâ”€â”€ notifications/**

**â”‚   â”‚   â”œâ”€â”€ tutor/**

**â”‚   â”‚   â””â”€â”€ users/**

**â”‚   â”œâ”€â”€ config/**

**â”‚   â”œâ”€â”€ Dockerfile**

**â”‚   â””â”€â”€ requirements.txt**

**â”œâ”€â”€ docs/**

**â”œâ”€â”€ frontend/**

**â”‚   â”œâ”€â”€ src/**

**â”‚   â”œâ”€â”€ Dockerfile**

**â”‚   â””â”€â”€ package.json**

**â”œâ”€â”€ infra/**

**â”œâ”€â”€ ml/**

**â”‚   â”œâ”€â”€ Dockerfile**

**â”‚   â”œâ”€â”€ model\_inference\_api.py**

**â”‚   â”œâ”€â”€ edumind\_student\_practice\_model.joblib**

**â”‚   â””â”€â”€ requirements.txt**

**â”œâ”€â”€ ml\_models/**

**â”œâ”€â”€ tests/**

**â”œâ”€â”€ docker-compose.yml**

**â””â”€â”€ README.md**

**```**



**## Getting Started with Docker**



**### Prerequisites**

**- Git**

**- Docker Desktop**



**### 1. Clone the Repository**



**```bash**

**git clone YOUR\_GITHUB\_REPOSITORY\_URL**

**cd edumind-ai**

**```**



**Replace `YOUR\_GITHUB\_REPOSITORY\_URL` with your actual GitHub repository URL.**



**### 2. Configure Environment Variables**



**Create your local environment file:**



**```powershell**

**Copy-Item .\\backend\\.env.example .\\backend\\.env**

**```**



**Configure the following in `backend/.env`:**



**- Django secret key.**

**- PostgreSQL username and password.**

**- Google Gemini API key.**

**- Database configuration.**



**Never upload your actual `.env` file or API keys to GitHub.**



**### 3. Build and Start the Application**



**```powershell**

**docker compose --env-file .\\backend\\.env up -d --build**

**```**



**This starts the following services:**



**- PostgreSQL with pgvector.**

**- Django REST backend.**

**- FastAPI ML service.**

**- React frontend served through Nginx.**



**### 4. Access the Application**



**| Component | URL |**

**|---|---|**

**| React Frontend | http://localhost:3000/ |**

**| Django Backend | http://localhost:8000/ |**

**| REST API | http://localhost:8000/api/v1/ |**

**| Swagger Documentation | http://localhost:8000/api/docs/ |**

**| FastAPI ML Documentation | http://localhost:8001/docs |**

**| ML Health Check | http://localhost:8001/health |**



**For a fresh installation, create an administrator account if required:**



**```powershell**

**docker compose --env-file .\\backend\\.env exec backend python manage.py createsuperuser**

**```**



**### 5. Useful Docker Commands**



**Check running containers:**



**```powershell**

**docker compose ps**

**```**



**View backend logs:**



**```powershell**

**docker compose logs -f backend**

**```**



**View all service logs:**



**```powershell**

**docker compose logs -f**

**```**



**Stop the application:**



**```powershell**

**docker compose down**

**```**



**\*\*Warning:\*\* `docker compose down -v` removes database volumes and permanently deletes their stored data. Do not use it unless you intend to delete that data.**



**## Running Without Docker**



**### Backend**



**```powershell**

**cd backend**

**python -m venv .venv**

**.\\.venv\\Scripts\\Activate.ps1**

**pip install -r requirements.txt**

**python manage.py migrate**

**python manage.py runserver**

**```**



**Configure environment variables before starting Django.**



**### Frontend**



**```powershell**

**cd frontend**

**npm install**

**npm run dev**

**```**



**### ML Service**



**```powershell**

**cd ml**

**python -m venv .venv**

**.\\.venv\\Scripts\\Activate.ps1**

**pip install -r requirements.txt**

**uvicorn model\_inference\_api:app --reload --port 8001**

**```**



**## Testing and Validation**



**Run the Django backend tests:**



**```powershell**

**cd backend**

**python manage.py test**

**```**



**Build the frontend:**



**```powershell**

**cd frontend**

**npm run build**

**```**



**The backend test suite has previously passed \*\*65 tests\*\*, and the frontend production build completed successfully.**



**## Security Notes**



**- Never commit `.env` files, passwords, or API keys.**

**- Do not upload local database backups or private development data.**

**- Use a strong Django secret key.**

**- Configure allowed hosts and trusted origins appropriately.**

**- The supplied Docker configuration is intended for local development and demonstration, not production deployment.**

**- Use a production-grade application server and HTTPS before public deployment.**



**## Project Objective**



**EduMind AI demonstrates practical full-stack development, REST API design, authentication, relational and vector databases, AI integration, Retrieval-Augmented Generation, machine learning, analytics, and Docker-based application development.**



**Project Name:** EduMind AI

**Category:** Full-Stack Development | Artificial Intelligence | Machine Learning
