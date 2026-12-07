# FounderReach AI

### Discover relevant founders. Build meaningful connections.

FounderReach AI is an intelligent founder discovery and personalized
outreach platform designed to help job seekers connect with relevant
Indian startup founders.

Built for the Proofr Founding Full-Stack Tech Internship assignment.

## Overview

Traditional cold outreach requires candidates to manually research
companies, identify relevant founders, find professional contact
information and write personalized emails.

FounderReach AI brings these activities into a unified workspace using
semantic matching, structured candidate profiles, source-backed founder
data and controlled email delivery.

## Key Features

- Secure registration, login and JWT authentication.
- Interactive demo mode without external API credentials.
- Resume parsing for PDF, DOCX and TXT files.
- NLP-based extraction of skills, education, experience and interests.
- Editable candidate profiles.
- Ranked founder recommendations using semantic similarity.
- Explainable matching scores and evidence coverage.
- Founder dossiers with professional backgrounds and source links.
- Source-backed professional email discovery.
- Email syntax, domain and DNS/MX validation.
- Personalized email generation with multiple tones.
- Draft editing, regeneration and version history.
- Email quality checks and explicit approval.
- Safe SMTP test delivery and simulated delivery.
- Duplicate-delivery protection.
- Outreach pipeline with stage history and next actions.
- Dashboard analytics and activity visualization.
- Responsive interface with light and dark themes.
- Resume removal and account deletion.

## Technology Stack

### Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- Axios
- React Router
- Recharts
- Lucide React

### Backend

- Python 3.12
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- JWT
- Argon2 password hashing

### AI and NLP

- Sentence Transformers
- all-MiniLM-L6-v2
- PyTorch
- spaCy
- scikit-learn
- NumPy
- Structured, evidence-grounded email templates

### Email and Testing

- Python smtplib
- SMTP with STARTTLS
- email-validator
- dnspython
- pytest
- FastAPI TestClient

## System Architecture

```mermaid
flowchart TD
    A[React TypeScript Frontend] --> B[FastAPI REST API]
    B --> C[Authentication and Profile Services]
    B --> D[Founder Discovery]
    B --> E[Matching Engine]
    B --> F[Outreach Service]
    B --> G[Pipeline and Analytics]
    C --> H[Resume Parser and NLP]
    D --> I[Founder Dataset]
    E --> J[Sentence Transformer]
    F --> K[Personalization and Quality Checks]
    K --> L[User Approval]
    L --> M[Safe SMTP or Demo Simulation]
    C --> N[(SQLite)]
    D --> N
    E --> N
    F --> N
    G --> N
```

## Founder Dataset

The repository includes a curated sample dataset of Indian startups
and founders, with public source references.

| Metric | Value |
|---|---:|
| Startups | 6 |
| Founder records | 15 |
| Registered source URLs | 10 |
| Source-backed professional email records | 1 |
| Email coverage | 6.67% |
| Individually verified mailboxes | 0 |

Included startups:

- Sarvam AI
- Composio
- Atomicwork
- Clueso
- Arintra
- Dashverse

The dataset is intentionally small to demonstrate the complete workflow.
Unavailable information is represented as unknown rather than invented.

Source references and evidence are stored in:

- backend/data/startups.json
- backend/data/founders.json
- backend/data/sources.json
- backend/data/email_evidence.json

Not every profile field or registered source has been independently
verified. Dataset validation checks structural integrity rather than
guaranteeing factual accuracy.

## Matching Methodology

The recommendation engine combines semantic similarity with
structured candidate and founder/company information.

| Matching dimension | Weight |
|---|---:|
| Semantic similarity | 40% |
| Skills alignment | 25% |
| Industry and interests | 15% |
| Professional and educational background | 10% |
| Location compatibility | 10% |

Semantic embeddings are generated locally using all-MiniLM-L6-v2.

When matching dimensions are unavailable, the remaining weights
are normalized. Evidence coverage indicates the proportion of
matching dimensions with available inputs.

Matching scores are relevance heuristics, not probabilities of
employment or successful outreach.

## Email Discovery and Verification

Professional email evidence is collected from publicly accessible
sources with explicit attribution.

The verification pipeline checks:

1. Email syntax.
2. Company domain alignment.
3. DNS and MX records.
4. Published source evidence.
5. Founder attribution.
6. Generic versus individual contact classification.

The confidence score represents a heuristic evidence assessment.
DNS/MX validation does not establish individual mailbox ownership
or guarantee deliverability.

The system does not generate guessed founder email addresses or
perform intrusive SMTP mailbox probing.

## Email Personalization

Email drafts are generated using structured candidate information,
founder/company context and available matching evidence.

The generation process includes:

- Relevant skills and interests.
- Candidate projects and professional background.
- Company-specific context.
- Professional, friendly and concise tone options.
- Explicit user review and approval.
- Draft version history and quality checks.

The current implementation uses deterministic, evidence-grounded
templates rather than a paid generative AI API.

## Email Safety

FounderReach AI does not send emails to actual founders.

Two delivery modes are supported:

### Demo Mode

Simulates email delivery and records an outreach event without
sending an actual email.

### SMTP Test Mode

Sends a real test email exclusively to the configured SMTP account's
own email address.

The sender and test recipient must match. Test mode must remain
enabled, and messages include a clear test-delivery disclaimer.

A real Gmail inbox delivery was successfully demonstrated during
integration testing.

## Project Structure

```text
founderreach-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── utils/
│   ├── data/
│   ├── scripts/
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── services/
│   │   └── types/
│   └── package.json
├── docs/
├── .gitignore
└── README.md
```

## Local Setup

### Prerequisites

- Python 3.12
- Node.js 22.12+ or compatible newer version
- npm
- Git
- Internet access for initial dependency and model downloads

### 1. Clone the Repository

```bash
git clone https://github.com/awala-aishwarya/founderreach-ai.git
cd founderreach-ai
```

### 2. Set Up the Backend

Windows PowerShell:

```powershell
cd backend

py -3.12 -m venv venv

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

.\venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

python -m pip install torch --index-url https://download.pytorch.org/whl/cpu

python -m pip install -r requirements.txt
```

### 3. Configure Environment Variables

```powershell
Copy-Item .env.example .env
```

Generate a secure random secret:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Replace SECRET_KEY in the local .env file with the generated value.

Keep EMAIL_TEST_MODE=true.

SMTP credentials are optional for demo mode.

Never commit the actual .env file.

### 4. Download NLP Models

```powershell
python -m spacy download en_core_web_sm

python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2', device='cpu')"
```

After the initial model download, semantic matching can operate
locally without paid API access.

### 5. Initialize the Dataset

```powershell
python -m scripts.validate_dataset

python -m scripts.seed_database

python -m scripts.verify_founder_emails
```

Run email verification after seeding because reseeding can overwrite
previously enriched email verification fields.

### 6. Start the Backend

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

Health endpoint:

http://127.0.0.1:8000/api/v1/health

### 7. Start the Frontend

Open a separate terminal from the project root:

```powershell
cd frontend

npm ci

npm run dev
```

Application:

http://localhost:5173

The Vite development server proxies API requests to the FastAPI backend.

## Demo Workflow

1. Open the application.
2. Select the interactive demo.
3. Review or update the sample candidate profile.
4. Explore ranked founder recommendations.
5. Open a founder dossier.
6. Generate a personalized email.
7. Review, edit and approve the draft.
8. Simulate delivery.
9. Create a manually tracked pipeline record.
10. Explore dashboard analytics.

No paid API keys or SMTP credentials are required for demo mode.

## Optional Real Email Test

For Gmail SMTP testing, configure the local backend .env:

```env
EMAIL_TEST_MODE=true
TEST_RECIPIENT=your_email@gmail.com
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_google_app_password
```

The SMTP account and test recipient must be identical.

Use an App Password where supported, not the regular account password.

Restart the backend, register an account, generate and approve a
draft, and select the test delivery option.

No actual founder receives the message.

## Testing

Run backend tests:

```powershell
cd backend

.\venv\Scripts\Activate.ps1

python -m pytest -q
```

Frontend production build:

```powershell
cd frontend

npm run build
```

### Verified Development Results

- 153 automated backend tests passed.
- Frontend TypeScript compilation passed.
- Frontend production build passed.
- Dataset structural validation passed.
- Repeatable database seeding without duplicate records.
- Semantic matching tested.
- Demo email delivery tested.
- Actual self-addressed Gmail SMTP delivery tested.
- Duplicate-delivery protection tested.
- Unauthorized and cross-user access restrictions tested.

The complete setup has not yet been independently reproduced on
a separate clean machine.

## Cost and Scalability

The core application uses free and open-source technologies.

Estimated direct software and paid API cost for processing
1,000 founder records: INR 0, assuming local execution and publicly
accessible data sources.

Manual sourcing and evidence review are not cost-free.

Assuming 3–5 minutes of research per founder:

- Estimated research effort: 50–83 hours.
- At an assumed INR 200 per hour: INR 10,000–16,600.

These are planning estimates, not measured production costs.

Hosting, electricity, internet, commercial data providers and
production email infrastructure are excluded.

For larger datasets, the system could use PostgreSQL, pgvector,
cached embeddings, background jobs and incremental source refreshes.

## Privacy and Security

- Argon2 password hashing.
- JWT-based authentication.
- User-specific data access restrictions.
- Environment-based secret management.
- Resume file validation and upload limits.
- Account and resume deletion.
- Local NLP processing.
- Explicit email approval.
- Self-addressed test delivery restrictions.

Uploaded resumes are stored locally. Production deployment would
require stronger storage encryption, retention controls, rate
limiting and operational security.

## Limitations and Future Improvements

- Small curated founder dataset.
- Limited professional email coverage.
- Incomplete independent verification of founder profile fields.
- DNS validation does not guarantee mailbox deliverability.
- Heuristic resume extraction; scanned resumes may require OCR.
- Template-based personalization is less flexible than LLM generation.
- Matching weights are not calibrated using real hiring outcomes.
- Failed-delivery frontend status refresh requires improvement.
- Failed drafts currently require a fresh draft for another attempt.
- SQLite is intended for local development.
- Frontend bundle size can be optimized through code splitting.
- Pipeline stages represent manually recorded interactions.
- No automatic reply detection or production email campaigns.
- No public hosted deployment in the current submission.

Future improvements include richer founder datasets, verified
professional contact coverage, meeting scheduling, follow-up
automation, vector indexing and production deployment.

## AI-Assisted Development

AI assistance was used for architecture planning, implementation
guidance, code generation, debugging, test development and
documentation.

The application itself uses local NLP and semantic embedding models,
along with deterministic personalization logic.

## Author

Aishwarya Awala

B.Tech Computer Science and Engineering (AI & ML)

GitHub: https://github.com/awala-aishwarya
