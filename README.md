**AI IT Support Ticket Classifier with RAG**  
AWS Bedrock + FastAPI + RAG — Classify IT support tickets and retrieve relevant SOP troubleshooting steps using Generative AI.  
  
---  
**Project Overview**  
This project demonstrates practical GenAI skills for IT Operations and Cloud Support roles:  
  
|  |  |  
| - | - |  
| **Skill Demonstrated** |  **Implementation** |  
| AWS AI Practitioner (AIF-C01) |  Bedrock model invocation, prompt engineering, model selection |  
| Generative AI / RAG |  Semantic search over SOP knowledge base, LLM synthesis |  
| Python / FastAPI |  Async REST API, Pydantic validation, dependency injection |  
| Docker / Containerization |  Multi-stage build, non-root user, health checks |  
| CI/CD Ready |  GitHub Actions workflow, pytest, type hints |  
| IT Domain Knowledge |  Realistic ticket categories, SOP procedures, escalation paths |  
  
   
  
---  
**Quick Start**  
**Prerequisites**  
- Python 3.11+ (or Docker)  
- AWS Account with Bedrock access (Free tier eligible)  
- AWS Credentials with `bedrock:InvokeModel` permissions  
**Option 1: Docker (Recommended)**  
```  
# Clone and enter directory  
 git clone https://github.com/Saad48562/ai-ticket-classifier.git  
 cd ai-ticket-classifier  
   
 # Configure AWS credentials  
 cp .env.example .env  
 # Edit .env with your AWS credentials  
   
 # Build and run  
 docker-compose up --build  
   
 # Open http://localhost:8000  
   
```  
**Option 2: Local Development**  
```  
# Create virtual environment  
 python -m venv .venv  
 source .venv/bin/activate  # Windows: .venv\Scripts\activate  
   
 # Install dependencies  
 pip install -r requirements.txt  
   
 # Generate sample data (tickets + SOPs)  
 python scripts/generate_sample_data.py  
   
 # Configure AWS credentials  
 cp .env.example .env  
 # Edit .env with your AWS credentials  
   
 # Run server  
 uvicorn app.main:app --reload  
   
 # Open http://localhost:8000  
   
```  
  
---  
**Project Structure**  
```  
ai-ticket-classifier/  
 ├── app/  
 │   ├── api/  
 │   │   └── routes.py          # FastAPI endpoints  
 │   ├── core/  
 │   │   └── config.py          # Pydantic Settings  
 │   ├── models/  
 │   │   └── ticket.py          # Pydantic models  
 │   ├── services/  
 │   │   ├── bedrock_service.py # Bedrock client + classification  
 │   │   └── rag_service.py     # RAG retrieval + synthesis  
 │   └── main.py                # FastAPI app + lifespan  
 ├── data/  
 │   ├── sops/                  # SOP markdown files (10 domains)  
 │   └── tickets/               # Sample tickets JSON  
 ├── scripts/  
 │   └── generate_sample_data.py # Synthetic data generator  
 ├── static/  
 │   └── index.html             # Web UI  
 ├── tests/                     # Pytest suite  
 ├── Dockerfile                 # Multi-stage build  
 ├── docker-compose.yml         # Local + dev profiles  
 ├── requirements.txt           # Python dependencies  
 ├── .env.example              # Config template  
 └── README.md  
   
```  
  
---  
**Testing**  
```  
# Run all tests  
 pytest -v  
   
 # Run with coverage  
 pytest --cov=app --cov-report=html  
   
 # Test specific module  
 pytest app/services/test_bedrock_service.py -v  
   
```  
  
---  
**Sample Data**  
The project includes 25 realistic IT tickets across all 11 categories and 10 comprehensive SOPs covering:  
  
|  |  |  
| - | - |  
| **SOP File** |  **Domain** |  
| sop-hardware-troubleshooting.md |  Laptop, keyboard, dock issues |  
| sop-software-troubleshooting.md |  Office, Adobe, Windows updates |  
| sop-network-troubleshooting.md |  WiFi, DNS, wired, internal access |  
| sop-access-management.md |  Lockouts, permissions, MFA |  
| sop-email-troubleshooting.md |  Mail flow, Outbox, phishing |  
| sop-printer-troubleshooting.md |  Paper jams, queue, network printers |  
| sop-vpn-troubleshooting.md |  Certificates, split tunnel, macOS |  
| sop-erp-odoo-qoyod.md |  PO workflow, VAT returns, access |  
| sop-database-troubleshooting.md |  SSRS timeout, PG pool exhaustion |  
| sop-security-incident.md |  Impossible travel, malware, phishing |  
| sop-general-it-support.md |  Triage, documentation, hardware requests |  
  
   
Generate with:  
```  
python scripts/generate_sample_data.py  
   
```  
  
---  
**Web UI**  
Open `http://localhost:8000` for a clean, responsive interface:  
- Ticket Submission Form — Subject, description, optional user/asset  
- Live Results — Category badge, priority badge, confidence bar  
- Reasoning — LLM explanation for classification  
- Synthesized Steps — Actionable troubleshooting from SOPs  
- Source Chunks — Expandable SOP excerpts with similarity scores  
- Quick RAG Search — Search knowledge base directly  
  
---  
**Customization**  
**Add New Ticket Categories**  
Edit `app/core/config.py`:  
```  
ticket_categories: list[str] = [  
     "hardware", "software", "network", "access", "email",  
     "printer", "vpn", "application", "database", "security",  
     "other", "mobile", "cloud"  # Add yours  
 ]  
   
```  
**Add New SOPs**  
1. Create `data/sops/sop-your-domain.md`  
2. Follow existing format (## Headers, ### Sub-headers, numbered steps)  
3. Restart app — auto-loaded on startup  
**Change Bedrock Model**  
Edit `.env`:  
```  
BEDROCK_MODEL_ID=anthropic.claude-3-sonnet-20240229-v1:0  
 BEDROCK_EMBEDDING_MODEL_ID=amazon.titan-embed-text-v2:0  
   
```  
**Use Local Embeddings Only (No Bedrock)**  
The RAG service automatically falls back to `sentence-transformers/all-MiniLM-L6-v2` if Bedrock unavailable. Set `AWS_REGION=invalid` to force local mode.  
  
---  
**CI/CD Pipeline**  
Create `.github/workflows/ci.yml`:  
```  
name: CI  
 on: [push, pull_request]  
 jobs:  
   test:  
     runs-on: ubuntu-latest  
     steps:  
       - uses: actions/checkout@v4  
       - uses: actions/setup-python@v5  
         with: { python-version: '3.11' }  
       - run: pip install -r requirements.txt  
       - run: pytest --cov=app  
       - run: docker build -t ai-ticket-classifier .  
   
```  
  
---  
Built to demonstrate practical GenAI + Cloud skills for IT Operations roles.  
