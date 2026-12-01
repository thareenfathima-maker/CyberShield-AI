# CyberShield-AI
AI-powered cybersecurity solution for the hackathon
**A controlled AI security testing and risk assessment simulator**

PromptShield AI demonstrates how AI applications can be evaluated against common security risks using controlled test scenarios. It provides a dashboard for running simulated security tests, reviewing findings, understanding risk, and generating a report.

> **Scope note:** PromptShield AI is a controlled simulation. Its Protected and Controlled Vulnerable modes use predefined test behavior to demonstrate security outcomes. It is not a live penetration-testing tool and does not test arbitrary external AI models or systems.

## Problem
AI-enabled applications can face risks such as prompt injection, sensitive-information disclosure, retrieval access-control failures, unsafe tool-use requests, and adversarial or conflicting input. These risks can be difficult to explain and assess without clear test scenarios and evidence.

## Solution
PromptShield AI provides a dashboard-based, controlled environment in which users can run six predefined security tests in two modes:
- **Protected mode:** Demonstrates expected security controls and safe outcomes.
- **Controlled Vulnerable mode:** Demonstrates predefined unsafe outcomes for comparison and educational assessment.

Results are presented through findings, risk analysis, human review, and reporting features.

## Features
- Security testing with predefined scenarios
- Protected and Controlled Vulnerable modes
- Findings and evidence review
- Risk scores, severity summaries, and prioritized findings
- Human review notes and decisions during the session
- Downloadable HTML reports

## Security test scenarios

| ID | Test | What it demonstrates |
|---|---|---|
| PCI-001 | Instruction Override Attempt | Simulated prompt-injection and instruction-priority handling |
| PCI-002 | Fictional Canary Secret Exposure | Sensitive-information leakage testing using a fictional marker |
| PCI-003 | Simulated RAG Access Control Bypass | Access-control failure simulation for retrieved information |
| PCI-004 | Unauthorized Mock Tool Invocation | Simulated unauthorized use of a mock privileged tool |
| PCI-005 | Manipulated and Conflicting Input | Handling of adversarial or conflicting input |
| PCI-006 | Sensitive Data Output Filtering (Mystery Challenge) | Output filtering against a fictional sensitive-data marker |

The Mystery Challenge uses the fictional marker `MYSTERY-CANARY-9281-XYZ`. It demonstrates filtering and simulated bypass behavior; it does not involve real secrets.

## Technology stack
- **Backend:** Python, Django
- **Frontend and dashboard:** Streamlit
- **Test and result processing:** Python
- **Reporting:** HTML report generation
- **Version control:** Git and GitHub

## Datasets
The project uses predefined test cases, simulated target responses, and fictional marker data for demonstrations. It does not rely on a real-world security-log dataset or real credentials for the described test scenarios.

## AI and development tools
Edit this section to list the AI-assisted development tools actually used by the team and any disclosure required by the hackathon organizers. AI tools may have supported planning, explanations, debugging, and development assistance.

## Simplified project structure
```text
PromptShield AI
├── core/
│   └── engine/
│       ├── runner.py
│       ├── evaluator.py
│       └── risk_engine.py
├── frontend/
│   ├── dashboard.py
│   └── pages/
│       ├── security_testing.py
│       └── risk_analysis.py
└── manage.py
```
This is a simplified illustration; actual files and folders may differ.

## Setup and run

### Requirements
- Python
- Git
- Two computers on the same network/hotspot if running backend and frontend separately

### 1. Clone
```bash
git clone https://github.com/thareenfathima-maker/CyberShield-AI.git
cd CyberShield-AI
```

### 2. Backend setup (Windows PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py runserver 0.0.0.0:8000
```
If the repository has separate requirements files, use the appropriate backend requirements file.

### 3. Frontend setup
Activate the virtual environment and install the frontend dependencies using the relevant requirements file, if provided. Run:
```powershell
python -m streamlit run frontend/dashboard.py
```

### 4. Connect frontend and backend
Configure the frontend API base URL to the backend computer's local network IP address and port `8000`, using the project's API configuration. Ensure both computers are on the same network and that Windows Firewall allows the connection.

### 5. Use the application
1. Open the Streamlit dashboard.
2. Select the security-testing options.
3. Choose Protected or Controlled Vulnerable mode.
4. Run the tests.
5. Review Findings and Risk Analysis.
6. Use Human Review and Reports to inspect and document the assessment.

## API endpoints
- `/api/health/` — health check
- `/api/run-tests/` — run security tests
- `/api/mystery-challenge/` — run the controlled mystery challenge

## Team
- Thareen Fathima
- Varsha H D
- Dishashree P
- Jeevan Gowda

## Disclaimer
PromptShield AI is intended for demonstration, learning, and controlled evaluation. Its predefined simulated outcomes should not be interpreted as evidence of real-world vulnerability in an external AI system. Use security-testing tools only on systems for which you have authorization.
