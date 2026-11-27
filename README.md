# CivicFix 🛡️### Off Campus 2026

Participating in AWS Off Campus Bengaluru.

My Off Campus Code: **B4VD9T**
> **Turn real-world problems into trackable action.**

[![AWS Technology](https://img.shields.io/badge/AWS_Tech-Strands_Agents_SDK-orange?logo=amazon-aws)](https://github.com/strands-agents/harness-sdk)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![Model](https://img.shields.io/badge/AI_Model-Google_Gemini-4285F4?logo=google)](https://ai.google.dev/)
[![Storage](https://img.shields.io/badge/Storage-Dual--Mode_(Local_+_AWS)-blue)]()
[![Tests](https://img.shields.io/badge/Tests-10%2F10_Passed-brightgreen)](tests/)

**GitHub:** https://github.com/shashankr335-wq/civicfixx

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/shashankr335-wq/civicfixx)

---

## 1. Project Title
**CivicFix: Autonomous Agentic Civic-Problem Reporting & Triage Platform**  
*Submitted to the "First Commit" Hackathon by WeMakeDevs & AWS.*

---

## 2. One-Line Pitch
CivicFix is an autonomous AI agent platform orchestrated by the **AWS Strands Agents SDK** that ingests citizen photos of broken infrastructure, performs real-world tool actions to analyze hazards and assign urgency, and generates trackable municipal cases in seconds.

---

## 3. The Problem
In modern municipalities and university campuses, reporting civic hazards (potholes, open high-voltage wires, burst pipes, overflowing garbage dumpsters, collapsed railings) is broken:
- **Passive Chatbots & Slow Forms**: Citizens fill out tedious multi-page forms or talk to generic chatbots that only generate text and do nothing.
- **Triage Bottleneck**: City dispatchers are overwhelmed with hundreds of unclassified, subjective complaints with no standardized priority.
- **Accountability Vacuum**: Reports disappear into black holes with no trackable audit trail or transparent timeline.

---

## 4. The Solution
CivicFix turns citizen reports into immediate, autonomous action:
1. Citizen snaps a single photo of a problem.
2. An **AWS Strands Agent** executes an autonomous tool pipeline:
   - Evaluates visual damage and extracts safety hazards.
   - Categorizes the municipal sector (`Infrastructure`, `Electrical`, `Waste Management`, `Water`, `Road Safety`, `Public Safety`, `Other`).
   - Assigns rigorous urgency (`LOW`, `MEDIUM`, `HIGH`) with public safety justification and SLA timeframes.
3. Automatically formalizes an official complaint with a standardized Case ID (`CF-YYYYMMDD-XXXX`).
4. Persists the case to active storage (**Local SQLite** or **AWS S3 + DynamoDB**).
5. Citizens track real-time resolution on an interactive audit timeline.

---

## 5. Why It Matters
- **Saves Lives & Prevents Injury**: High-risk hazards (e.g. exposed live wires near school gates or craters on high-speed expressways) are immediately flagged as `HIGH` priority with sub-24h SLAs.
- **Removes Human Triage Latency**: Eliminates the manual inspection bottleneck.
- **Full Transparency**: Citizens and public works departments share a single source of truth with immutable case IDs and status steppers.

---

## 6. How the Agent Works
Unlike traditional chatbots that simply predict conversational text, the CivicFix agent uses the **AWS Strands Agents SDK** to reason and execute **concrete tools**:

```
Citizen Report ──▶ AWS Strands Agent
                         │
                         ├─▶ Tool 1: analyze_issue()
                         ├─▶ Tool 2: classify_issue()
                         ├─▶ Tool 3: determine_priority()
                         ├─▶ Tool 4: create_case()
                         ├─▶ Tool 5: save_case()
                         └─▶ Tool 6: get_case_status()
```

Every action is captured live and streamed to the user interface in the **"AI Agent Activity"** panel.

---

## 7. Architecture

```
                      +-----------------------------+
                      |       Citizen User          |
                      +--------------+--------------+
                                     |
                                     v
                      +-----------------------------+
                      |     CivicFix Web Client     |
                      |  - Drag & Drop Dropzone     |
                      |  - Live Strands Activity    |
                      |  - Stepper Tracking View    |
                      +--------------+--------------+
                                     |  REST API / multipart
                                     v
                      +-----------------------------+
                      |       FastAPI Backend       |
                      |  - Security & File Ingest   |
                      |  - Storage Abstraction Hub  |
                      |  - Health & Diagnostics     |
                      +--------------+--------------+
                                     |
                                     v
                      +-----------------------------+
                      |   AWS Strands Agents SDK    |
                      |     (Agent Orchestrator)    |
                      +--------------+--------------+
                                     |
                       +-------------+-------------+
                       |                           |
                       v                           v
             +-------------------+       +-------------------+
             |   Gemini Model    |       |  CivicFix Tools   |
             | (Multimodal Vision|       | - analyze_issue   |
             |  & Reasoning)     |       | - classify_issue  |
             +-------------------+       | - determine_prio  |
                                         | - create_case     |
                                         | - save_case       |
                                         | - get_case_status |
                                         +---------+---------+
                                                   |
                                                   v
                                         +-------------------+
                                         | Storage Interface |
                                         +----+---------+----+
                                              |         |
                      [Local Mode]            |         | [AWS Cloud Mode]
                      +-----------------------+         +-----------------------+
                      |                                                         |
                      v                                                         v
          +-----------------------+                                 +-----------------------+
          |     LocalStorage      |                                 |      AWSStorage       |
          | - SQLite Database     |                                 | - Amazon DynamoDB     |
          | - Local /uploads dir  |                                 | - Amazon S3 Bucket    |
          +-----------------------+                                 +-----------------------+
```

---

## 8. AWS Technology Used & Accuracy Disclosure

### Core AWS Technology (Always Active in All Modes):
1. **AWS Strands Agents SDK (`strands-agents`)**:
   - The central agent orchestrator running inside the Python application.
   - Handles the entire agent decision loop, tool bindings (`@tool`), and structured execution.
   - Built and open-sourced by AWS: [github.com/strands-agents/harness-sdk](https://github.com/strands-agents/harness-sdk).

### Optional AWS Cloud Services (Active ONLY if configured):
2. **Amazon Simple Storage Service (S3)**:
   - High-durability object storage for citizen problem images.
3. **Amazon DynamoDB**:
   - High-performance NoSQL database for structured case persistence.

> ⚠️ **Important Hackathon Attribution Note**:  
> In default **Local Development Mode**, CivicFix runs on **AWS Strands Agents SDK** combined with **Local Storage (SQLite + local directory)**.  
> We do **NOT** claim active S3 or DynamoDB usage unless valid AWS cloud credentials are provided in `.env`. The UI displays an honest status badge: `Storage: Local Mode (SQLite)` vs. `AWS Mode: S3 + DynamoDB`.

---

## 9. Strands Agents SDK Explanation
[AWS Strands Agents SDK](https://github.com/strands-agents/harness-sdk) is AWS's modern, lightweight, model-first framework for building production-ready AI agents.
In CivicFix:
- Tools are declared using `@tool` with strict type annotations, docstrings, and error handling.
- The `Agent` class orchestrates the agent loop, calling each tool sequentially based on report requirements.
- The Strands runtime guarantees typed outputs, enabling deterministic verification and UI streaming.

---

## 10. Gemini Model Integration
CivicFix uses **Google Gemini** (`gemini-2.5-flash`) through the Strands SDK provider:
- Supports multimodal vision inspection to evaluate physical damage directly from citizen photographs.
- Provides reasoning for safety hazard identification and sector classification.
- In `DEMO_MODE=true` or when offline, an integrated deterministic fallback ensures hackathon judges can experience the full agent pipeline without API quota interruptions.

---

## 11. Local Development Mode
Designed for developers with an AWS Builder ID or local machines without active cloud billing:
- **No AWS Access Keys Required**: Does not prompt for or fail on missing AWS keys.
- **Images**: Stored securely in `uploads/` directory on local disk.
- **Database**: Stored in a zero-configuration SQLite database (`backend/database/civicfix.db`).
- **Badge**: Explicitly labeled in the UI header as `Storage: Local Mode (SQLite)`.
- **Honesty Principle**: Never falsely claims to use AWS cloud services when running locally.

---

## 12. AWS Cloud Mode
Activated automatically when AWS credentials and resources are configured in `.env`:
- **Image Uploads**: Uploaded directly to your Amazon S3 bucket.
- **Case Storage**: Stored in your Amazon DynamoDB table (`CivicFixCases`).
- **Badge**: The UI header automatically updates to `AWS Mode: S3 + DynamoDB (<region>)`.

---

## 13. Installation

### Prerequisites
- Python 3.10+ (tested on Python 3.13)
- Windows, macOS, or Linux

### Step 1: Clone or Navigate to Project
```bash
cd "c:\Users\DELL\amd\sci antigravity"
```

### Step 2: Create and Activate Virtual Environment
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 14. Environment Variables

Create a `.env` file from the provided `.env.example`:

```bash
# Windows
copy .env.example .env

# Linux/macOS
cp .env.example .env
```

Configuration reference:
```ini
# Gemini API Key (Optional for DEMO_MODE; Required for live model inference)
GEMINI_API_KEY=

# AWS Credentials (Optional: leave blank for Local Development Mode)
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_SESSION_TOKEN=
AWS_REGION=ap-south-1
S3_BUCKET_NAME=
DYNAMODB_TABLE_NAME=CivicFixCases

# CivicFix Execution Mode
DEMO_MODE=true

# Server Port
HOST=127.0.0.1
PORT=8000
```

---

## 15. Running Locally

Launch the application with the single runner command:

```powershell
python run.py
```

Then open your browser at:
```
http://127.0.0.1:8000
```

The interactive dashboard will load immediately in **Local Development Mode**.

---

## 16. AWS Cloud Setup (Optional)

To run in full AWS Cloud Mode:

1. **Create an S3 Bucket**:
   ```bash
   aws s3 mb s3://my-civicfix-bucket --region ap-south-1
   ```
2. **Create a DynamoDB Table**:
   ```bash
   aws dynamodb create-table \
       --table-name CivicFixCases \
       --attribute-definitions AttributeName=case_id,AttributeType=S \
       --key-schema AttributeName=case_id,KeyType=HASH \
       --billing-mode PAY_PER_REQUEST \
       --region ap-south-1
   ```
3. **Populate `.env`**:
   ```ini
   AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
   AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
   AWS_REGION=ap-south-1
   S3_BUCKET_NAME=my-civicfix-bucket
   DYNAMODB_TABLE_NAME=CivicFixCases
   ```
4. Restart CivicFix:
   ```powershell
   python run.py
   ```
   The header badge will immediately illuminate with **AWS Mode: S3 + DynamoDB**.

---

## 17. Screenshots & UI Walkthrough

```
+-------------------------------------------------------------------------+
| [LOGO] CivicFix                     [● Powered by AWS Strands Agents]   |
| Turn real-world problems into...    [💾 Storage: Local Mode (SQLite)]   |
+-------------------------------------------------------------------------+
| [Report Problem]  [Track Case]  [Community Feed]  [Architecture]        |
+------------------------------------+------------------------------------+
|  REPORT A CIVIC ISSUE              |  AI AGENT ACTIVITY (Strands)       |
|                                    |  ✓ Image received & validated      |
|  [📷 Drop photo / Streetlight]     |  ✓ Issue analyzed (Electrical)     |
|                                    |  ✓ Category determined: Electrical |
|  Description:                      |  ✓ Priority: HIGH (12-24h SLA)     |
|  Broken streetlight sparking...    |                                    |
|                                    |  --------------------------------  |
|  Location:                         |  AI ANALYSIS                       |
|  College Gate                      |  Category: Electrical              |
|                                    |  Priority: [ HIGH ]                |
|  [ ANALYZE & REPORT ]              |  Reason: Electrocution risk...     |
|                                    |  [ CREATE OFFICIAL REPORT ]        |
+------------------------------------+------------------------------------+
```

---

## 18. Testing & Validation

CivicFix features an automated test suite with **10 comprehensive tests** validating the entire architecture:

```powershell
.\.venv\Scripts\pytest tests/ -v
```

### Test Suite Summary
| # | Test Name | Validates |
|---|-----------|-----------|
| 1 | `test_issue_classification` | Correct municipal category mapping |
| 2 | `test_priority_assignment` | Safety priority heuristics (HIGH, MEDIUM, LOW) |
| 3 | `test_case_id_generation` | Standard format `CF-YYYYMMDD-XXXX` and uniqueness |
| 4 | `test_case_creation` | Pydantic schema validation & status initialization |
| 5 | `test_case_retrieval` | Case querying and timeline reconstruction |
| 6 | `test_invalid_image` | Rejection of non-images, corrupt files, and empty uploads |
| 7 | `test_missing_case` | Graceful 404 response for non-existent IDs |
| 8 | `test_local_storage` | Isolated SQLite persistence and image writing |
| 9 | `test_aws_storage_abstraction` | `StorageInterface` compliance & safe fallback |
| 10| `test_agent_tool_execution` | Full end-to-end Strands agent tool execution pipeline |

---

## 19. 3-Minute Hackathon Demo Script

Follow this script for an impactful hackathon demonstration:

| Timestamp | Screen | What to Show & Say |
|-----------|--------|---------------------|
| **0:00 - 0:15** | Landing Page | Introduce CivicFix: *"Civic problems like broken streetlights and potholes take weeks to report. CivicFix uses an autonomous AWS Strands Agent to turn photos into trackable action."* |
| **0:15 - 0:30** | Upload Form | Click the **"💡 Streetlight"** demo preset. Show the photo and prefilled report (*"Broken streetlight unlit with sparking exposed electrical wire near the gate"*). |
| **0:30 - 0:50** | Analysis Trigger | Click **"Analyze & Report with AWS Strands Agent"**. Point out the **AI Agent Activity** panel as Strands executes the tools. |
| **0:50 - 1:10** | Classification & Priority | Show the **AI Analysis Result Card**: Category classified as `Electrical`, Priority assigned as `HIGH` due to electrocution risk and dark night hazards. |
| **1:10 - 1:30** | Tool Execution | Explain: *"The agent didn't merely generate chatbot text; it executed the `analyze_issue`, `classify_issue`, and `determine_priority` Strands tools."* |
| **1:30 - 1:45** | Case Creation | Click **"CREATE OFFICIAL REPORT"**. Watch the agent execute `create_case` and `save_case`. |
| **1:45 - 2:00** | Case ID & Storage | Show the generated Case ID (e.g. `CF-20260919-XXXX`). Point to the storage engine indicator (SQLite Local / DynamoDB). Click **"📋 Copy"**. |
| **2:00 - 2:15** | Track Case | Click **"Track Case Progress"**. View the 4-step progress stepper (`SUBMITTED` -> `UNDER_REVIEW` -> `IN_PROGRESS` -> `RESOLVED`), incident photo, and metadata. |
| **2:15 - 2:35** | Community Feed | Click **"Community Feed"** tab to show municipal visibility across multiple reports. |
| **2:35 - 2:50** | Architecture Tab | Click **"Architecture"** tab. Explain the AWS Strands Agent orchestration layer, Gemini vision provider, and clean storage abstraction. |
| **2:50 - 3:00** | Conclusion | Summarize: *"CivicFix bridges citizen vigilance and public works action using modern AWS open-source technology."* |

---

## 20. Future Improvements
- **Geographic Information Systems (GIS)**: Automatic GPS extraction from EXIF metadata and interactive MapLibre map view.
- **Automated Duplicate Detection**: Vector similarity search (e.g. Amazon OpenSearch) to merge duplicate citizen reports for the same incident.
- **Municipal Work Order Webhooks**: Integration with city public works ERPs (SAP, Cityworks) to trigger real-world dispatch.
- **SMS & WhatsApp Alerts**: Twilio or Amazon SNS notifications when a case advances through the resolution timeline.

---

## 21. Team & Acknowledgments
- **Project**: CivicFix
- **Hackathon**: "First Commit" by WeMakeDevs & AWS
- **Orchestration**: AWS Strands Agents SDK Team
