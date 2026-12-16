# Search-Based_RAG

# Nova AI — Intelligent AI Assistant

Nova AI is an AI-powered assistant designed to bring multiple intelligent capabilities together in one platform. It combines conversational AI, search-based information retrieval, document interaction, image tools, and voice features through a modern application interface.

The project follows a modular architecture, making it easier to extend, maintain, and integrate different AI services.

---

## Features

### AI-Powered Conversations
- Interactive AI chatbot.
- Context-aware conversations.
- Conversation history management.
- Multiple AI model provider integrations.
- Customizable model selection.

### Search and Information Retrieval
- Search-based information retrieval.
- Web search integration.
- URL content extraction and summarization.
- AI-assisted responses using retrieved information.

### Document Intelligence
- Document upload and processing.
- AI-assisted document interaction.
- Information extraction and summarization.

### Image Capabilities
- AI image generation integration.
- Image search capabilities.
- Dedicated image workspace.

### Voice Interaction
- Speech-to-text integration.
- Text-to-speech support.
- Voice-based interaction.

### Additional Capabilities
- AI coding assistance.
- AI mentor functionality.
- User authentication.
- API key configuration.
- Usage analytics and rate limiting.

---

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, JavaScript, CSS |
| Backend | Python, FastAPI |
| Alternative Interface | Streamlit |
| Database | SQLAlchemy, SQLite |
| AI Integration | Groq, OpenAI, Google Gemini, Anthropic, Ollama |
| API Communication | REST API |
| Frontend Build Tool | Vite |

---

## Supported AI Model Providers

Nova AI is designed to support multiple AI model providers:

- **Groq** — Currently working.
- OpenAI
- Google Gemini
- Anthropic
- Ollama

The platform uses a flexible provider-based architecture, allowing users to configure and switch between supported AI services.

---

## Project Architecture

Nova AI follows a modular frontend-backend architecture.

```text
                       NOVA AI
                          |
              +-----------+-----------+
              |                       |
        React Frontend           Streamlit UI
              |                       |
              +-----------+-----------+
                          |
                       FastAPI
                          |
             +------------+------------+
             |            |            |
          AI Engine    Database    AI Services
             |                         |
        +----+-----+              +----+-----+
        |    |     |              |    |    |
       Chat Search Models       Images Voice
             |
       Document Processing
```

---

## Project Structure

```text
NovaAI/
│
├── backend/
│   └── app/
│       ├── ai/
│       ├── auth/
│       ├── chat/
│       ├── code/
│       ├── documents/
│       ├── image/
│       ├── mentor/
│       ├── tools/
│       ├── voice/
│       ├── config.py
│       ├── database.py
│       ├── models.py
│       └── main.py
│
├── frontend-react/
│   └── src/
│       ├── components/
│       ├── App.jsx
│       ├── api.js
│       ├── styles.css
│       └── main.jsx
│
├── frontend-streamlit/
│   ├── app.py
│   ├── api.py
│   └── requirements.txt
│
└── .gitignore
```

---

## Installation and Setup

### Prerequisites

Make sure you have the following installed:

- Python 3.10 or later
- Node.js and npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/sArMiTha-Mn/Search-Based_RAG.git
cd Search-Based_RAG
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\activate
```

Install the required backend dependencies using the project's dependency file.

Create a `.env` file with your configuration.

### 3. Frontend Setup

Open another terminal and navigate to the React frontend:

```bash
cd frontend-react
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

---

## Configuration

Configure your API keys and application settings through environment variables.

Example:

```env
SECRET_KEY=your_secret_key
DATABASE_URL=sqlite:///nova.db

OPENAI_API_KEY=
GEMINI_API_KEY=
ANTHROPIC_API_KEY=
GROQ_API_KEY=

ALLOW_SERVER_KEYS=true
DEMO_OTP_MODE=true
```

**Important:**
- Never upload your `.env` file to GitHub.
- Replace placeholder secrets before deployment.
- Disable demo OTP mode in production.
- Configure the API keys for the providers you intend to use.

---

## Project Objectives

- Build a unified AI assistant platform.
- Integrate multiple AI model providers.
- Implement search-based information retrieval.
- Develop an interactive and responsive user interface.
- Combine conversational AI with document, image, and voice capabilities.
- Create a modular architecture that supports future expansion.

---

## Future Enhancements

- Advanced Retrieval-Augmented Generation (RAG).
- Vector database integration.
- Improved information retrieval and response accuracy.
- Additional AI model integrations.
- Enhanced multimodal interaction.
- Cloud deployment and scalability improvements.

---

## Developer

**Sarmitha M N**  
Computer and Communication Engineering

GitHub: [@sArMiTha-Mn](https://github.com/sArMiTha-Mn)

---

## License

This project is developed for educational and development purposes.

A formal open-source license can be added when the distribution terms are decided.

---

<p align="center">
  <b>Nova AI — One Platform. Multiple AI Possibilities.</b>
</p>
