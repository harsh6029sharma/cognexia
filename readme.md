📁 app
├── 📁 core           # Global configs (API keys, Prompt templates)
├── 📁 db             # Database connections (SQL & Vector DB)
├── 📁 models         # SQL models (Auth + Document Metadata)
├── 📁 routers        # API Endpoints
│   ├── auth_routes.py
│   └── rag_routes.py  <-- New (File upload & Chat)
├── 📁 services       # Business Logic
│   ├── auth_services.py
│   └── rag_services.py <-- New (Logic for Chunks, Embeddings, Retrieval)
├── 📁 utils          # Helpers
│   ├── auth_utils.py
│   └── rag_utils.py    <-- New (PDF parsing, Text cleaning)
└── 🐍 main.py
📁 data               # Local storage for uploaded PDFs (Optional)