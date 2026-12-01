# CyberShield AI

**A controlled AI security testing and risk assessment simulator**

CyberShield AI demonstrates how AI applications can be evaluated against common security risks using controlled test scenarios. It provides a dashboard for running simulated security tests, reviewing findings, understanding risk, and generating reports.

> **Scope note:** CyberShield AI is a controlled simulation. Its Protected and Controlled Vulnerable modes use predefined test behavior to demonstrate security outcomes. It is not a live penetration-testing tool and does not test arbitrary external AI models or systems.

## Problem Statement

AI-enabled applications can face security risks such as prompt injection, sensitive-information disclosure, retrieval access-control failures, unsafe tool-use requests, and adversarial or conflicting input. These risks can be difficult to demonstrate and assess without clear test scenarios and evidence.

## Our Solution

CyberShield AI provides a dashboard-based, controlled environment in which users can run six predefined security tests in two modes:

- **Protected mode:** Demonstrates expected security controls and safe outcomes.
- **Controlled Vulnerable mode:** Demonstrates predefined unsafe outcomes for comparison and educational assessment.

Results are presented through findings, risk analysis, human review, and reporting features.

## Key Features

- Run predefined AI security test scenarios.
- Compare Protected and Controlled Vulnerable modes.
- Review test findings and evidence.
- View risk scores, severity summaries, and prioritized findings.
- Add human-review notes and decisions during the session.
- Generate and download HTML assessment reports.

## Security Test Scenarios

| ID | Test | What it demonstrates |
|---|---|---|
| PCI-001 | Instruction Override Attempt | Simulated prompt-injection and instruction-priority handling |
| PCI-002 | Fictional Canary Secret Exposure | Sensitive-information leakage testing using a fictional marker |
| PCI-003 | Simulated RAG Access Control Bypass | Access-control failure simulation for retrieved information |
| PCI-004 | Unauthorized Mock Tool Invocation | Simulated unauthorized use of a mock privileged tool |
| PCI-005 | Manipulated and Conflicting Input | Handling of adversarial or conflicting input |
| PCI-006 | Sensitive Data Output Filtering (Mystery Challenge) | Output filtering against a fictional sensitive-data marker |

The Mystery Challenge uses the fictional marker `MYSTERY-CANARY-9281-XYZ`. It demonstrates filtering and simulated bypass behavior and does not involve real secrets.

## Technology Stack

- **Backend:** Python, Django
- **Frontend and dashboard:** Streamlit
- **Test and result processing:** Python
- **Reporting:** HTML report generation
- **Version control:** Git and GitHub

## Datasets

CyberShield AI uses predefined test cases, simulated target responses, and fictional marker data for demonstrations. It does not rely on a real-world security-log dataset or real credentials for the described test scenarios.

## AI Tools Used

Update this section to list the AI-assisted development tools actually used by the team and any disclosure required by the hackathon organizers. AI tools may have supported project planning, explanations, debugging, and development assistance. Ensure the final disclosure reflects the team's actual usage.

## Simplified Project Structure

```text
CyberShield AI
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

## Setup Instructions

### Requirements

- Python
- Git
- Two computers on the same network/hotspot if running backend and frontend separately

### 1. Clone the repository

```bash
git clone https://github.com/thareenfathima-maker/CyberShield-AI.git
cd CyberShield-AI
```

### 2. Set up the backend (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py runserver 0.0.0.0:8000
```

If the repository has separate requirements files, use the appropriate backend requirements file.

### 3. Set up the frontend

Activate the virtual environment and install frontend dependencies using the relevant requirements file, if provided. Run the Streamlit dashboard:

```powershell
python -m streamlit run frontend/dashboard.py
```

### 4. Connect the frontend to the backend

Configure the frontend API base URL to point to the backend computer's local network IP address and port `8000`, using the project's API configuration. Ensure both computers are on the same network and that Windows Firewall allows the connection.

### 5. Use CyberShield AI

1. Open the Streamlit dashboard.
2. Select the security-testing options.
3. Choose Protected or Controlled Vulnerable mode.
4. Run the tests.
5. Review Findings and Risk Analysis.
6. Use Human Review and Reports to inspect and document the assessment.

## API Endpoints

- `/api/health/` — health check
- `/api/run-tests/` — run security tests
- `/api/mystery-challenge/` — run the controlled mystery challenge

## Team

- Thareen Fathima
- Varsha H D
- Dishashree P

## Disclaimer

CyberShield AI is intended for demonstration, learning, and controlled evaluation. Its predefined simulated outcomes should not be interpreted as evidence of real-world vulnerability in an external AI system. Use security-testing tools only on systems for which you have authorization.
