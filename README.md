# Drone Security Analyst Agent

An AI-powered drone security monitoring prototype that analyzes video frames, processes simulated drone telemetry, generates security alerts, and answers security-related questions using a LangChain AI agent.

---

## 1. Project Overview

Security teams monitoring large properties need a reliable way to identify unusual activities, detect restricted-zone access, and investigate incidents using available surveillance data.

The **Drone Security Analyst Agent** is a Python-based prototype designed to demonstrate how computer vision, AI-powered video understanding, rule-based alert generation, and an intelligent agent can work together to support security monitoring.

The system processes video footage, extracts frames, analyzes visual content using Gemini Vision, stores structured observations, evaluates security rules, and allows users to investigate events through a conversational AI agent.

### Project Objectives

- Analyze video frames and identify objects, people, vehicles, and activities.
- Store timestamp-based observations for later retrieval.
- Process simulated drone telemetry data.
- Generate alerts based on predefined security rules.
- Provide searchable video timelines and incident context.
- Enable natural-language security investigations using an AI agent.

## 2. Key Features

### AI-Powered Video Analysis
- Extracts frames from video using OpenCV.
- Uses Gemini Vision to analyze extracted frames.
- Identifies people, vehicles, animals, and activities.
- Generates structured observations in JSON format.

### Frame-by-Frame Indexing
- Stores observations with timestamps and frame IDs.
- Supports searching observations by video and time.
- Enables object-based event retrieval.
- Maintains video timelines for incident investigation.

### Security Alert Engine
- Evaluates observations against predefined security rules.
- Checks whether a camera location is a restricted zone.
- Detects monitored objects inside configured restricted zones.
- Generates severity-based security alerts.
- Stores alerts for later investigation.

### Drone Telemetry Integration
- Stores simulated drone position and flight information.
- Retrieves telemetry using video timestamps.
- Provides a simulated flight-path view through coordinate records.
- Combines telemetry with video observations during investigations.

### AI Security Analyst Agent
- Built using LangChain and Gemini.
- Uses tools to retrieve observations, alerts, summaries, and telemetry.
- Answers natural-language security queries.
- Maintains conversational context within a session.
- Explains evidence, uncertainty, and limitations.

### Video Summary
- Generates a concise summary from stored frame observations.
- Aggregates detected objects and activities.
- Highlights uncertainties in the analyzed footage.

## 3. System Architecture

The system consists of video ingestion, AI-based frame analysis, telemetry processing, database storage, rule-based alert generation, and an AI security analyst agent.

![System Architecture](docs/architecture.png)

## 4. Video Processing Pipeline

Uploaded videos are sampled once per second across the full clip by default. An N-second video therefore produces about N sampled frames, and each extracted frame is analyzed using Gemini Vision.

The model produces structured observations containing:

- Timestamp
- Detected objects
- People count
- Vehicles
- Animals
- Activities
- Scene description
- Uncertainties

The generated observations are stored in JSON format and SQLite for subsequent retrieval and analysis.

![Video Processing Workflow](docs/workflow.png)

### Example Observation

```json
{
  "source_video": "drone_sample.mp4",
  "source_frame_id": 9,
  "timestamp_seconds": 18.0,
  "objects": ["Person", "Car", "Van", "SUV"],
  "people_count": 1,
  "activities": ["Walking", "Standing"],
  "scene_description": "A parking area with a person and multiple vehicles.",
  "uncertainties": [
    "Some distant vehicle details are unclear."
  ]
}
```

*Illustrative observation structure.*

## 5. Security Alert Generation

The alert engine evaluates stored video observations using predefined security rules.

The current prototype checks:

1. Whether the observation belongs to a configured restricted zone.
2. Whether a monitored object is detected.
3. Whether the conditions for generating an alert are satisfied.

When a monitored object is detected in a restricted location, the system generates a security alert and stores it in the database.

![Security Alert Workflow](docs/security-alert-workflow.png)

### Example Alert

```json
{
  "source_video": "restricted_test.mp4",
  "source_frame_id": 1,
  "timestamp_seconds": 5.0,
  "rule": "RESTRICTED_ZONE_ACTIVITY",
  "severity": "High",
  "message": "Person detected in restricted zone: Server Room"
}
```

This example comes from a simulated restricted-zone test scenario, not a verified real-world security incident.

### Configured Restricted Zones

- Server Room
- Main Gate Restricted Area
- Storage Area

## 6. AI Security Analyst Agent

The AI agent acts as the reasoning layer of the system.

It receives a natural-language question, selects the relevant tools, retrieves information from the database, analyzes the available evidence, and generates a response.

![AI Security Analyst Workflow](docs/ai-agent-workflow.png)

### Agent Tools

| Tool | Purpose |
|---|---|
| `search_frames` | Search legacy video frame records |
| `search_events` | Retrieve recorded security events |
| `get_telemetry` | Retrieve legacy telemetry records |
| `get_alerts` | Retrieve legacy security alerts |
| `summarize_activity` | Summarize recorded activity |
| `get_vehicle_timeline` | Retrieve vehicle-related timeline information |
| `get_security_context` | Retrieve security context |
| `get_incident_report` | Generate incident report information |
| `search_video_observations` | Search processed video observations |
| `get_video_timeline` | Retrieve processed video timeline |
| `get_drone_telemetry` | Retrieve simulated drone telemetry |
| `get_drone_flight_path` | Retrieve simulated flight-path records |
| `get_video_alerts` | Retrieve video-based security alerts |
| `summarize_video` | Generate a summary from stored video observations |

### Example Queries

- What objects were detected in the video?
- What activities occurred around 18 seconds?
- Show the security alerts for the restricted test video.
- Investigate the restricted-zone alert.
- What was the alert ID discussed earlier?
- Explain the relationship between the video observations and drone telemetry.
- Generate a summary of the analyzed video.

### Context Management

The agent uses LangGraph's `InMemorySaver` to maintain conversational context using a thread ID.

This allows follow-up questions to refer to previously investigated incidents within the same running process.

The memory is temporary and is not persisted across application restarts.

## 7. Database Design

SQLite is used as the primary database for storing observations, telemetry, and security alerts.

### Main Tables

| Table | Description |
|---|---|
| `video_frames` | Stores legacy video frame records |
| `telemetry` | Stores legacy telemetry information |
| `security_alerts` | Stores legacy security alerts |
| `video_observations` | Stores AI-generated frame observations |
| `video_alerts` | Stores alerts generated from video observations |
| `drone_telemetry` | Stores simulated drone telemetry records |

### Data Relationships

- Each video observation is associated with a source video and frame ID.
- Video alerts reference the source video and frame that triggered the rule.
- Drone telemetry records are associated with a source video and timestamp.
- Timestamp-based queries allow observations and telemetry to be examined together.

Uniqueness constraints help prevent duplicate video observations and duplicate rule-based alerts for the same source frame.

## 8. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Video Processing | OpenCV |
| Image Processing | Pillow |
| AI Vision Model | Gemini Vision |
| LLM | Google Gemini |
| Agent Framework | LangChain |
| Agent Memory | LangGraph InMemorySaver |
| Database | SQLite |
| Data Format | JSON |
| Testing | Python test scripts, pytest |
| Development Environment | VS Code |

## 9. AI Model and Design Decisions

### Gemini Vision

Gemini Vision is used to analyze extracted video frames and generate structured observations.

It was selected because the prototype requires visual understanding of objects, people, vehicles, and activities rather than only image-level classification.

### LangChain Agent

LangChain provides the agent framework and tool integration.

Instead of relying on a single prompt, the agent can select tools to retrieve relevant information from different data sources.

### Rule-Based Alert Engine

The alert engine uses predefined security rules to generate alerts.

This separates deterministic alert conditions from the language model's reasoning. The LLM explains retrieved evidence but does not independently establish that a security incident occurred.

### SQLite

SQLite provides lightweight persistent storage for the prototype without requiring a separate database server.

## 10. Project Structure

```text
Drone-Security-Analyst/
│
├── agent/
│   ├── __init__.py
│   ├── tools.py
│   ├── prompts.py
│   └── analyst_agent.py
│
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── seed.py
│   ├── check_database.py
│   ├── alert_engine.py
│   ├── process_video_alerts.py
│   ├── security_config.py
│   ├── camera_config.py
│   └── seed_drone_telemetry.py
│
├── video_processing/
│   ├── __init__.py
│   ├── video_ingestion.py
│   ├── frame_analyzer.py
│   └── batch_analyzer.py
│
├── tests/
│   ├── __init__.py
│   ├── test_video_ingestion.py
│   ├── test_frame_analyzer.py
│   ├── test_batch_analyzer.py
│   ├── test_video_observation_search.py
│   ├── test_video_timeline.py
│   ├── test_video_alert_table.py
│   ├── test_alert_engine.py
│   ├── test_alert_summary.py
│   ├── test_restricted_zone.py
│   ├── test_camera_config.py
│   ├── test_saved_video_alerts.py
│   ├── test_drone_telemetry.py
│   ├── test_alert_lifecycle.py
│   ├── test_restricted_alert_agent.py
│   ├── test_agent_memory.py
│   └── test_video_summary.py
│
├── sample_videos/
│   └── drone_sample.mp4
│
├── extracted_frames/
│
├── processed_observations/
│   └── video_observations.json
│
├── docs/
│   ├── architecture.png
│   ├── workflow.png
│   ├── security-alert-workflow.png
│   ├── ai-agent-workflow.png
│   ├── feature_specification.md
│   ├── scalability_benchmark.md
│   └── testing_documentation.md
│
├── demo.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 11. Installation and Setup

### Prerequisites

- Python 3.11 or later
- Git
- VS Code or another Python IDE
- Google Gemini API key

### Step 1: Clone the Repository

```bash
git clone https://github.com/sanapati-suman-git/Drone-Security-Analyst.git
cd Drone-Security-Analyst
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Do not commit the `.env` file or expose your API key.

### Step 5: Start the Full-Stack Application

From the project root, initialize the database and start FastAPI:

```powershell
python -m app.database
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In a second terminal, start the React frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal (normally `http://localhost:5173`). The frontend communicates with FastAPI through `VITE_API_BASE_URL`, or uses `http://127.0.0.1:8000/api` by default.

## 12. Running the Prototype

Run commands from the project root.

### Initialize the Database

```bash
python -m app.database
```

If your database module does not invoke initialization when run directly, initialize it through the project's existing setup or seed scripts.

### Extract Video Frames

```bash
python -m video_processing.video_ingestion
```

### Analyze Extracted Frames

```bash
python -m video_processing.batch_analyzer
```

### Seed Simulated Drone Telemetry

```bash
python -m app.seed_drone_telemetry
```

### Run the Demo

```bash
python demo.py
```

The interactive demo provides these options:

1. Generate video summary.
2. Investigate restricted-zone security alert.
3. Ask a follow-up question to demonstrate agent memory.
4. Ask a custom security question.
5. Exit.

## 13. Testing and Validation

The prototype includes test scripts for video ingestion, frame analysis, database retrieval, alert generation, telemetry, and agent behavior.

### Tested Scenarios

| Test Scenario | Expected Result |
|---|---|
| Video frame extraction | Frames extracted at configured intervals |
| Frame analysis | Structured observations generated |
| Observation storage | Observations saved in SQLite |
| Video timeline | Observations retrieved in timestamp order |
| Restricted-zone detection | Alert generated for monitored objects in configured zones |
| Non-restricted location | No restricted-zone alert generated |
| Drone telemetry retrieval | Simulated telemetry retrieved |
| Video summary | Summary generated from stored observations |
| Agent investigation | Agent retrieves and explains alert evidence |
| Agent memory | Follow-up question recalls previous incident context |

Run individual scripts using module execution, for example:

```bash
python -m tests.test_video_ingestion
python -m tests.test_frame_analyzer
python -m tests.test_restricted_zone
python -m tests.test_drone_telemetry
python -m tests.test_agent_memory
python -m tests.test_video_summary
```

## 14. Scalability Benchmark

A synthetic database benchmark was conducted to evaluate timestamp-based retrieval as the number of records increased.

| Records | Retrieved Rows | Query Time |
|---:|---:|---:|
| 1,000 | 201 | 0.219 ms |
| 10,000 | 2,001 | 1.951 ms |
| 50,000 | 10,001 | 9.422 ms |

These are recorded synthetic benchmark results, not measurements of continuous video-processing throughput or production-scale performance.

Additional benchmark details are available in `docs/scalability_benchmark.md`.

## 15. Demonstration Scenarios

### Scenario 1: Parking Lot Video Analysis

The sample video is processed to extract frames and generate AI-based observations.

The prototype analyzes 13 frames at two-second intervals, covering timestamps from 0 to 24 seconds.

The video contains a fixed-view parking-lot scene with people and vehicles.

### Scenario 2: Restricted-Zone Alert

A simulated observation is created for a person detected in the Server Room.

The rule engine processes the observation and generates a High-severity alert.

The generated alert is then retrieved and investigated by the AI agent.

### Scenario 3: Conversational Memory

After investigating the restricted-zone alert, a follow-up question asks the agent to recall the alert ID and explain why it was generated.

The agent successfully recalls the incident within the same session.

### Scenario 4: Custom Security Query

The user can ask questions about detected objects, activities, video timelines, telemetry, and security alerts.

## 16. Assumptions and Limitations

- The sample video is a fixed-view parking-lot recording, not actual aerial drone footage.
- Drone telemetry is simulated using placeholder coordinates and values.
- Uploaded videos are sampled at one frame per second rather than continuously processing every source frame.
- Visual observations depend on the accuracy of the AI vision model.
- Distant or partially obscured objects may be uncertain.
- The restricted-zone alert scenario uses a manually created simulated observation to validate the alert pipeline.
- The agent's conversational memory is temporary and does not survive process restarts.
- The prototype does not provide production-grade real-time drone control or autonomous emergency response.
- The system does not establish a person's intent or classify someone as a criminal based solely on visual detections.

## 17. Future Enhancements

- Integrate a live drone video stream.
- Add real drone GPS and telemetry integration.
- Introduce persistent agent memory.
- Implement object tracking across consecutive frames.
- Add more advanced activity and anomaly detection.
- Support configurable geofenced restricted zones.
- Implement notification delivery through email or mobile applications.
- Add role-based access control and authentication.
- Evaluate performance with larger and more diverse datasets.

## 18. Security and Responsible AI

The system is designed to support security operators rather than replace human decision-making.

- Alerts are generated using explicit configured rules.
- AI-generated observations may contain uncertainty.
- Simulated data is identified separately from real-world evidence.
- Agent responses should be grounded in retrieved records.
- The system avoids making unsupported claims about a person's identity, intent, or criminal activity.
- API credentials and environment variables must remain private.

## 19. Conclusion

The Drone Security Analyst Agent demonstrates an integrated approach to video understanding and security investigation using computer vision, structured data storage, rule-based alert generation, simulated drone telemetry, and an AI-powered agent.

The prototype demonstrates how extracted video observations and telemetry can be combined to support searchable security timelines, restricted-zone alerts, incident investigation, and conversational follow-up questions.

It provides a foundation for future development toward more advanced drone-assisted security monitoring systems.

---

## 20. Repository

**GitHub Repository:**  
https://github.com/sanapati-suman-git/Drone-Security-Analyst

