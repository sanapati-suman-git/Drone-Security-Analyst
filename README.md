# Drone Security Analyst Agent

An AI-assisted security monitoring prototype that analyzes video frames, indexes observations, generates rule-based security alerts, and enables natural-language incident investigation through a LangChain agent.

## 1. Project Overview

The Drone Security Analyst helps property security teams investigate video observations and configured security events.

The prototype combines:
- OpenCV for video frame extraction.
- Gemini Vision for frame-level scene analysis.
- SQLite for storing observations, alerts, and telemetry.
- A Python rule engine for restricted-zone alert generation.
- LangChain and Gemini for natural-language security investigation.

## 2. Architecture

See [`docs/architecture.md`](docs/architecture.md) for the system architecture diagram.

## 3. Features

- Extract video frames at configurable intervals.
- Analyze frames using Gemini Vision.
- Store objects, activities, descriptions, and timestamps.
- Search observations by object, activity, and video.
- Retrieve video timelines and simulated drone telemetry.
- Generate alerts for monitored objects in configured restricted zones.
- Investigate alerts using a LangChain-powered AI agent.
- Maintain conversational context within an agent session.
- Generate concise summaries from stored video observations.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.11 |
| Video processing | OpenCV |
| Vision analysis | Gemini Vision |
| Agent framework | LangChain |
| Language model | Google Gemini |
| Database | SQLite |
| Testing | Python test scripts |

## 5. Project Structure

```text
Drone-Security-Analyst/
├── agent/
├── app/
├── docs/
├── tests/
├── video_processing/
├── sample_videos/
├── extracted_frames/
├── processed_observations/
├── requirements.txt
└── README.md
```

## 6. Setup Instructions

### Prerequisites
- Python 3.11
- Google Gemini API key
- Git

### Clone the repository

```bash
git clone YOUR_PRIVATE_REPOSITORY_URL
cd Drone-Security-Analyst
```

### Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
pip install -r requirements.txt
```

### Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Do not commit your `.env` file or expose your API key.

## 7. Running the Prototype

Run commands from the project root.

### Initialize and seed the database

```powershell
python -m app.seed
```

### Extract video frames

```powershell
python -m video_processing.video_ingestion
```

### Analyze extracted frames

```powershell
python -m video_processing.batch_analyzer
```

### Seed simulated drone telemetry

```powershell
python -m app.seed_drone_telemetry
```

### Generate video security alerts

```powershell
python -m app.process_video_alerts
```

### Run the security agent

Run the agent's available test scripts to ask questions about observations, telemetry, timelines, and alerts.

## 8. Testing and Validation

The prototype includes test scripts for:
- Video ingestion and frame analysis.
- Batch observation processing.
- Video observation search and timelines.
- Drone telemetry retrieval.
- Restricted-zone alert generation.
- Alert lifecycle and agent investigation.
- Multi-turn agent memory.

Run individual test scripts using module execution:

```powershell
python -m tests.test_restricted_zone
python -m tests.test_restricted_alert_agent
python -m tests.test_agent_memory
```

See [`docs/scalability_benchmark.md`](docs/scalability_benchmark.md) for the synthetic SQLite query benchmark.

## 9. Demonstration Scenario

The prototype includes a simulated restricted-zone scenario:

- A test observation records a person in the Server Room.
- The rule engine generates a High-severity `RESTRICTED_ZONE_ACTIVITY` alert.
- The AI agent retrieves the alert and explains the evidence and trigger condition.
- The agent distinguishes the simulated test observation from a verified real-world security incident.

## 10. Design Decisions

- **Gemini Vision:** Used for AI-assisted interpretation of sampled video frames.
- **SQLite:** Provides lightweight structured storage for the prototype.
- **Rule-based alerts:** Keeps alert conditions explicit and explainable.
- **LangChain tools:** Give the agent controlled access to stored observations, alerts, and telemetry.
- **In-memory agent checkpointing:** Demonstrates multi-turn context within a running process.

## 11. Assumptions and Limitations

- The included sample is a fixed-view parking-lot video, not actual aerial drone footage.
- Drone telemetry is synthetically generated.
- Frames are sampled at two-second intervals rather than continuously analyzed.
- Restricted-zone testing uses a simulated Server Room observation.
- Agent memory is held in process and is not durable across restarts.
- The prototype is not validated for production security deployment.

## 12. Future Improvements

- Live drone video and telemetry integration.
- Real-time streaming and event processing.
- Persistent agent memory.
- Configurable geofencing and property maps.
- Improved object tracking and event verification.
- Concurrent processing and production-scale storage.

## 13. Security

Store API credentials in `.env`. Never commit secrets, database files, or private credentials to GitHub.