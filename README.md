# CyberSentinel AI: An Agentic AI-Based Framework for Cybersecurity Risk Analysis

> **Academic Context:** Final-Year BTech Computer Science & Engineering (CSE) Major Project  
> **Application Title:** CyberSentinel AI  
> **Project Scope:** Autonomous, safe, evidence-based security auditing agent and risk posture correlation system.

---

## 1. Project Overview

**CyberSentinel AI** implements a controlled agentic framework designed to inspect authorized web applications, gather empirical security telemetry, evaluate defensive configurations, compute a deterministic security posture score, and generate actionable executive and technical reports with downloadable PDFs.

Unlike legacy black-box scanning tools or intrusive vulnerability exploit kits, CyberSentinel AI enforces strict non-destructive testing boundaries. It specifically defends against Server-Side Request Forgery (SSRF) and DNS rebinding attacks while delivering explainable AI-driven risk correlation.

### Key Highlights:
- **Real Security Telemetry:** No synthetic results or fabricated data. Probes actual TLS certificates, HTTP response headers, cookie parameters, and DNS resource records.
- **Controlled Agentic Architecture:** Follows a verifiable pipeline: Scope Validation → Assessment Planning → Concurrent Execution via Approved Check Registry → Evidence Normalization → Deterministic Scoring → AI Correlation → Report Generation.
- **Provider-Independent AI:** Built-in **Deterministic Correlation Engine** runs 100% offline without API keys, with optional Gemini / OpenAI LLM integration for enriched executive summaries.
- **SSRF & Defense Guardrails:** Automatically blocks loopback (`127.0.0.0/8`), private (`RFC 1918`), link-local (`169.254.0.0/16`), and cloud metadata IP ranges (`169.254.169.254`). Re-validates DNS resolution on every redirect hop.
- **Deliverables:** Interactive web console, live Server-Sent Events (SSE) telemetry, downloadable multi-page PDF reports, and structured JSON exports.

---

## 2. Technology Stack

### Frontend
- **Framework:** React 19 + TypeScript + Vite
- **Styling:** Vanilla Tailwind CSS (v4) with dark-mode cybersecurity theme (navy, slate, electric blue, and cyan accents)
- **Visual Analytics:** Recharts for severity breakdown and execution status
- **Iconography:** Lucide React icons
- **State & Stream:** Real-time Server-Sent Events (SSE) stream listener

### Backend
- **Framework:** Python 3.12 + FastAPI + Uvicorn
- **Concurrency:** `asyncio` with bounded semaphore concurrency (`MAX_CONCURRENT_CHECKS=4`)
- **HTTP Client:** Async `httpx` with custom transport and manual redirect validation
- **Domain & Certificate Inspection:** `dnspython` for DNS record analysis (A, AAAA, CAA, MX, TXT) and `cryptography` / Python SSL for X.509 TLS certificate parsing
- **Persistence:** SQLAlchemy with SQLite for scan history and audit logs
- **Reporting Engine:** Pure-Python `reportlab` for multi-page PDF generation

---

## 3. Approved Check Registry (12 Core Security Probes)

| Check ID | Check Name | Category | Scope & Evidence Evaluated |
| :--- | :--- | :--- | :--- |
| `CHK_HTTPS_AVAIL` | **HTTPS Availability** | Transport Security | Port 443 TLS reachability, HTTP response codes, latency |
| `CHK_TLS_CERT` | **TLS Certificate Validity** | Transport Security | Expiration date, days remaining, CA issuer trust, SAN hostname match |
| `CHK_HTTP_REDIRECT` | **HTTP-to-HTTPS Redirection** | Network Transport | Validates port 80 requests automatically upgrade to secure HTTPS |
| `CHK_SEC_HEADERS` | **HTTP Security Headers** | HTTP Configuration | HSTS (`max-age`), CSP presence, `X-Content-Type-Options: nosniff`, `X-Frame-Options` |
| `CHK_COOKIES` | **Cookie Security Flags** | Session Defense | `Secure`, `HttpOnly`, `SameSite` (Lax/Strict) attributes on `Set-Cookie` |
| `CHK_DNS_CONFIG` | **DNS Configuration & Anti-Spoofing** | DNS Security | CAA issuance policies, MX records, SPF (`v=spf1`), DMARC policies |
| `CHK_SERVER_EXPOSURE` | **Server Banner Disclosure** | Information Disclosure | Software release disclosures in `Server` and `X-Powered-By` headers |
| `CHK_INFO_DISCLOSURE` | **Infrastructure Metadata** | Information Disclosure | Leaked internal IP addresses, debug headers, and exposed stack traces |
| `CHK_CSP_DEEP` | **CSP Syntactic Analysis** | Client Defense | Detects `'unsafe-inline'`, `'unsafe-eval'`, wildcard script sources, and missing fallbacks |
| `CHK_WEB_CONFIG` | **Web Configuration & Isolation** | HTTP Configuration | Content-Type charset specification, Cross-Origin-Opener-Policy (COOP) |
| `CHK_SECURITY_TXT` | **RFC 9116 security.txt Policy** | Compliance | Checks `/.well-known/security.txt` vulnerability disclosure contact |
| `CHK_RELIABILITY` | **Scan Coverage & Scope Integrity** | Integrity & Audit | Cross-checks planned vs completed probes and logs explicit audit bounds |

---

## 4. Deterministic Risk Scoring Engine

The overall Security Posture Score ranges from **0 to 100**, calculated using a deterministic penalty model:

$$\text{Posture Score} = \max\left(0, 100 - (25 \times N_{\text{crit}} + 15 \times N_{\text{high}} + 7 \times N_{\text{med}} + 3 \times N_{\text{low}})\right)$$

| Score Range | Posture Rating | System Interpretation |
| :---: | :---: | :--- |
| **90 – 100** | **Exceptional** | Comprehensive transport encryption, modern security headers, and domain protection. |
| **75 – 89** | **Good Posture** | Strong baseline security; minor configuration hardening recommended. |
| **60 – 74** | **Needs Attention** | Multiple missing defensive headers or absent email anti-spoofing records. |
| **40 – 59** | **High Risk** | Insecure plain HTTP traffic, missing transport encryption, or permissive script policies. |
| **0 – 39** | **Critical Risk** | Expired certificates, name mismatches, or public exception disclosures. |

> *Note:* The posture score is an educational heuristic for security awareness and prioritization, not an official CVSS score or a guarantee of complete security.

---

## 5. Getting Started & Local Execution

### Prerequisites
1. **Python 3.12+**
2. **Node.js 20+** and `npm`

### Installation

#### Step 1: Clone or navigate to project directory
```bash
cd "c:\Users\ACER\Downloads\project new"
```

#### Step 2: Set up Backend Virtual Environment
```powershell
# Create virtual environment (if not already created)
python -m venv backend\venv

# Activate and install dependencies
.\backend\venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

#### Step 3: Install Frontend Dependencies
```powershell
cd frontend
npm.cmd install --legacy-peer-deps
cd ..
```

---

## 6. Running the Application

### Option A: One-Click Startup Script (Recommended)
In PowerShell:
```powershell
.\run.ps1
```
Or in Windows Command Prompt:
```cmd
run.bat
```

### Option B: Manual Startup (Two Terminals)

**Terminal 1 — FastAPI Backend:**
```powershell
.\backend\venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Base URL: `http://127.0.0.1:8000`
- Interactive OpenAPI Docs: `http://127.0.0.1:8000/docs`

**Terminal 2 — Vite React Frontend:**
```powershell
cd frontend
npm.cmd run dev
```
- Frontend Web Dashboard: `http://localhost:5173`

---

## 7. Environment Variables (`.env`)

```ini
APP_NAME="CyberSentinel AI"
DATABASE_URL="sqlite:///./cybersentinel.db"

# AI Configuration (Optional - Defaults to deterministic engine if empty)
LLM_PROVIDER="deterministic" # "deterministic", "gemini", or "openai"
GEMINI_API_KEY=""
OPENAI_API_KEY=""

# Execution Controls
MAX_CONCURRENT_CHECKS=4
DEFAULT_TIMEOUT_SECONDS=10.0
MAX_RESPONSE_SIZE_BYTES=2097152
MAX_REDIRECT_HOPS=5

# Safety Guardrails (Keep false for public assessments)
ALLOW_LOCAL_TARGETS=false
```

---

## 8. Ethical & Legal Boundary Notice

CyberSentinel AI is built solely for educational evaluation, self-auditing, and authorized defensive analysis.
- The system **never** attempts SQL injection, XSS payload execution, password spraying, port brute-forcing, or denial of service.
- All assessments require explicit user authorization confirmation.
- Destructive testing and intrusive attacks are strictly prohibited by system design.
