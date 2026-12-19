WarmWatch 2.0
Context-Aware Winter Wellness & Caregiver Alert System
WarmWatch is a winter wellness monitoring prototype designed to help caregivers monitor older adults through scheduled check-ins, outdoor weather awareness, and priority-based alerts.
The system combines environmental conditions with check-in status to help caregivers identify situations that may need attention.
1. Problem Statement
During colder weather, older adults may need additional attention and regular check-ins. Caregivers may not always be available to monitor every scheduled interaction.
A missed check-in can indicate that a person needs attention. However, conventional reminder systems may not consider environmental conditions when presenting alerts.
2. Proposed Solution
WarmWatch combines:
•	Scheduled wellness check-ins.
•	Live outdoor weather information.
•	Environmental attention scoring.
•	Priority-based alert generation.
•	Caregiver alert acknowledgement and resolution.
•	A dashboard for monitoring people and their check-in history.
The system calculates an environmental attention score and combines it with the person's check-in status to determine an attention priority.
Important: WarmWatch is a prototype for caregiver awareness. Outdoor weather information does not establish indoor temperature or an individual's medical condition. Its score is not a medical diagnosis or prediction.
3. Key Features
•	Weather integration: Retrieves current outdoor temperature, humidity, and weather conditions using Open-Meteo.
•	Environmental risk assessment: Evaluates low temperatures, fog, and snow/freezing conditions.
•	Scheduled check-ins: Maintains scheduled check-in times for registered people.
•	Missed check-in detection: Identifies overdue check-ins using the scheduler.
•	Priority-based alerts: Generates Normal, Caution, High, Critical, and Urgent attention levels as applicable.
•	SOS support: Allows a person to request help.
•	Caregiver dashboard: Displays people, check-in information, environmental conditions, and alerts.
•	Alert management: Supports Active, Acknowledged, and Resolved alert states.
•	Local data storage: Stores people, check-ins, and alerts in JSON.
4. System Architecture
Current Local Prototype
             Open-Meteo API
                    |
                    v
             Weather Module
                    |
                    v
Frontend Dashboard <-> Local Python API
                           |
              +------------+------------+
              |            |            |
              v            v            v
         Risk Engine   Scheduler    Storage
              |            |            |
              +------------+------------+
                           |
                           v
                    JSON Data Store
Planned AWS Architecture
The following is the proposed cloud deployment architecture, not a claim that these services have already been deployed.
AWS Service	Planned Responsibility
Amazon S3	Host the static caregiver dashboard
Amazon API Gateway	Expose backend API endpoints
AWS Lambda	Execute backend processing
Amazon DynamoDB	Store people, check-ins, and alerts
Amazon EventBridge Scheduler	Trigger scheduled check-in monitoring
Amazon SNS	Deliver caregiver notifications
Amazon CloudWatch	Logs and monitoring
Open-Meteo remains the external weather data provider.
5. Technology Stack
Component	Technology
Backend	Python
Frontend	HTML, CSS, JavaScript
Weather API	Open-Meteo
Local storage	JSON
API communication	HTTP / JSON
Testing	Python assertions and integration scripts
Planned cloud platform	AWS
6. Environmental Attention Logic
The prototype assigns points based on outdoor conditions.
Condition	Points
Temperature ≤ 5°C	+4
Temperature ≤ 10°C	+3
Temperature ≤ 15°C	+2
Temperature ≤ 20°C	+1
Snow or freezing conditions	+2
Fog	+1
Temperature thresholds are applied using the most severe matching threshold.
Score	Environmental Level
0–2	Normal
3–4	Caution
5 or above	High
The environmental level is combined with check-in status to calculate attention priority.
Examples:
•	Completed check-in with normal environmental conditions → Normal.
•	Missed check-in → High.
•	Missed check-in with high environmental risk → Critical.
•	Explicit request for help → Urgent.
These are prototype rules and should not be interpreted as clinical risk classifications.
7. Project Structure
warm-watch/
│
├── backend/
│   ├── handler.py
│   ├── local_server.py
│   ├── risk_engine.py
│   ├── risk_engine_demo.py
│   ├── scheduler.py
│   ├── storage.py
│   ├── weather.py
│   └── warmwatch_data.json
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── assets/
│
├── tests/
│   ├── test_handler.py
│   ├── test_risk_engine.py
│   ├── test_storage.py
│   └── test_weather.py
│
├── .gitignore
└── README.md
8. Run Locally
Requirements
•	Python 3.10 or later
•	Modern web browser
•	Internet connection for live weather API requests
Step 1: Clone the repository
git clone YOUR_GITHUB_REPOSITORY_URL
cd warm-watch
Replace the placeholder with the actual repository URL.
Step 2: Start the backend
python backend/local_server.py
The local API runs at:
http://127.0.0.1:8000
Step 3: Open the dashboard
Open frontend/index.html in a browser.
Step 4: Run the scheduler
In a separate terminal:
python backend/scheduler.py --watch
The scheduler checks for missed scheduled check-ins.
9. API Endpoints
Method	Endpoint	Purpose
GET	/health	Check backend availability
GET	/data	Retrieve stored project data
POST	/analyze	Analyze environmental conditions and priority
POST	/checkin	Submit a check-in
POST	/alert-status	Update alert status
10. Testing
The following local validation activities have been completed:
•	Environmental risk calculation.
•	Weather response parsing using mocked API responses.
•	Backend and storage integration.
•	Person and check-in storage.
•	Missed check-in scheduler execution.
•	Duplicate scheduler processing prevention.
•	Dashboard analysis and priority display.
•	Alert acknowledgement and resolution workflow.
Run the available validation scripts:
python tests/test_risk_engine.py
python tests/test_weather.py
python tests/test_handler.py
python tests/test_storage.py
Note: These current scripts execute assertions at module level; they are not yet formal unittest.TestCase test cases.
11. Future Enhancements
•	Deploy the backend using AWS Lambda and API Gateway.
•	Migrate JSON storage to DynamoDB.
•	Integrate EventBridge Scheduler.
•	Add caregiver notifications using Amazon SNS.
•	Implement secure caregiver authentication.
•	Improve alert history and reporting.
•	Add location-specific weather monitoring.
12. Project Goal
WarmWatch aims to demonstrate how cloud computing, weather information, automated scheduling, and rule-based analysis can be combined to support caregiver awareness and timely responses during winter conditions.
Project: WarmWatch 2.0
Category: Cloud Computing & DevOps
Backend: Python
Cloud Platform: AWS (planned deployment)

