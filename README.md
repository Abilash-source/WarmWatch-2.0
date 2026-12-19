WarmWatch 2.0
Context-Aware Winter Wellness & Caregiver Alert System
WarmWatch 2.0 is a cloud-enabled winter wellness monitoring prototype designed to help caregivers monitor older adults through check-ins, outdoor weather awareness, environmental attention scoring, and priority-based alerts.
The system combines environmental conditions with check-in status to help caregivers identify situations that may require attention.
1. Problem Statement
During colder weather, older adults may need additional attention and regular check-ins. Caregivers may not always be available to monitor every scheduled interaction.
A missed check-in can indicate that a person needs attention. Conventional reminder systems may not consider environmental conditions when presenting alerts.
2. Proposed Solution
WarmWatch combines:
â€¢	Wellness check-ins.
â€¢	Live outdoor weather information.
â€¢	Environmental attention scoring.
â€¢	Priority-based alert generation.
â€¢	Explicit SOS/help requests.
â€¢	Caregiver alert acknowledgement and resolution.
â€¢	A cloud-hosted dashboard for monitoring people and check-in history.
The system calculates an environmental attention score and combines it with check-in status to determine an attention priority.
Important: WarmWatch is a prototype for caregiver awareness. Outdoor weather information does not establish indoor temperature or an individual's medical condition. Its score is not a medical diagnosis or prediction.
3. Key Features
â€¢	Weather integration: Retrieves outdoor temperature, humidity, and weather conditions using Open-Meteo.
â€¢	Environmental attention assessment: Evaluates low temperatures, fog, and snow/freezing conditions.
â€¢	Check-in management: Records completed, missed, and help check-ins.
â€¢	Priority-based alerts: Generates Normal, Caution, High, Critical, and Urgent priorities as applicable.
â€¢	SOS support: Allows a person to explicitly request assistance.
â€¢	Caregiver dashboard: Displays registered people, check-in information, environmental conditions, and alerts.
â€¢	Alert management: Supports Active, Acknowledged, and Resolved states.
â€¢	Cloud database: Stores project records using Amazon DynamoDB.
â€¢	Serverless backend: Processes requests using AWS Lambda through API Gateway.
4. AWS Deployment Architecture
The cloud deployment is implemented using AWS serverless services.
              Caregiver Browser
                     |
                     v
             Amazon S3 Website
                     |
                     v
             HTML / CSS / JS
                     |
                     v
             Amazon API Gateway
                     |
                     v
               AWS Lambda
                Python 3.12
                     |
          +----------+----------+
          |          |          |
          v          v          v
      Weather    Risk Engine  DynamoDB
      Open-Meteo              Storage
          |          |          |
          +----------+----------+
                     |
                     v
              JSON API Response
                     |
                     v
             Caregiver Dashboard
AWS Services Used
AWS Service	Responsibility
Amazon S3	Hosts the static caregiver dashboard
Amazon API Gateway	Exposes HTTP API endpoints
AWS Lambda	Executes backend processing
Amazon DynamoDB	Stores people, check-ins, and alerts
Amazon CloudWatch	Provides Lambda execution logs
Deployment configuration
â€¢	AWS Lambda function: warmwatch-api
â€¢	Runtime: Python 3.12
â€¢	Region for Lambda, API Gateway and DynamoDB: ap-south-1 (Mumbai)
â€¢	DynamoDB table: WarmWatchData
â€¢	API stage: prod
The S3 website bucket is hosted in ap-southeast-2 (Sydney).
Live Dashboard
Open WarmWatch 2.0 Dashboard
API Base URL
https://3ess3jka91.execute-api.ap-south-1.amazonaws.com/prod
5. Technology Stack
Component	Technology
Backend	Python
Frontend	HTML, CSS, JavaScript
Weather API	Open-Meteo
Cloud platform	Amazon Web Services
Static hosting	Amazon S3
API management	Amazon API Gateway
Serverless compute	AWS Lambda
Database	Amazon DynamoDB
Testing	Python scripts and API integration tests
Version control	Git and GitHub
6. Environmental Attention Logic
The prototype assigns points based on outdoor environmental conditions.
Condition	Points
Temperature â‰¤ 5Â°C	+4
Temperature â‰¤ 10Â°C	+3
Temperature â‰¤ 15Â°C	+2
Temperature â‰¤ 20Â°C	+1
Snow or freezing conditions	+2
Fog	+1
Temperature thresholds use the most severe matching threshold.
Score	Environmental Level
0â€“2	Normal
3â€“4	Caution
5 or above	High
The environmental level is combined with check-in status to calculate attention priority.
Examples:
â€¢	Completed check-in with normal environmental conditions â†’ Normal.
â€¢	Missed check-in â†’ High.
â€¢	Missed check-in with high environmental risk â†’ Critical.
â€¢	Explicit request for help â†’ Urgent.
These are prototype rules and should not be interpreted as clinical risk classifications.
7. API Endpoints
Method	Endpoint	Purpose
GET	/health	Check backend availability
GET	/data	Retrieve stored project data
POST	/analyze	Analyze environmental conditions and priority
POST	/checkin	Submit a check-in
POST	/alert-status	Update alert status
8. Project Structure
warm-watch/
â”‚
â”œâ”€â”€ backend/
â”‚   â”œâ”€â”€ handler.py
â”‚   â”œâ”€â”€ handler_lambda_backup.py
â”‚   â”œâ”€â”€ storage_dynamodb.py
â”‚   â”œâ”€â”€ storage_local_backup.py
â”‚   â”œâ”€â”€ local_server.py
â”‚   â”œâ”€â”€ risk_engine.py
â”‚   â”œâ”€â”€ risk_engine_demo.py
â”‚   â”œâ”€â”€ scheduler.py
â”‚   â”œâ”€â”€ storage.py
â”‚   â”œâ”€â”€ weather.py
â”‚   â””â”€â”€ warmwatch_data.json
â”‚
â”œâ”€â”€ frontend/
â”‚   â”œâ”€â”€ index.html
â”‚   â”œâ”€â”€ style.css
â”‚   â”œâ”€â”€ app.js
â”‚   â””â”€â”€ assets/
â”‚
â”œâ”€â”€ tests/
â”‚   â”œâ”€â”€ test_handler.py
â”‚   â”œâ”€â”€ test_risk_engine.py
â”‚   â”œâ”€â”€ test_storage.py
â”‚   â””â”€â”€ test_weather.py
â”‚
â”œâ”€â”€ .gitignore
â””â”€â”€ README.md
9. Testing and Validation
The following validation activities have been performed:
â€¢	Environmental risk calculation.
â€¢	Weather response parsing.
â€¢	Backend and storage integration.
â€¢	Person and check-in storage.
â€¢	Missed check-in scheduler testing locally.
â€¢	Dashboard data retrieval through API Gateway.
â€¢	AWS Lambda health endpoint testing.
â€¢	DynamoDB persistence verification.
â€¢	SOS alert generation.
â€¢	Missed check-in alert generation.
â€¢	Alert acknowledgement and resolution.
â€¢	Live dashboard integration with the AWS backend.
Example Demonstration Scenarios
Scenario 1: Explicit Help Request
A person requests assistance through the dashboard.
Expected result:
â€¢	Priority: Urgent
â€¢	Alert status: Active
â€¢	Caregiver can acknowledge or resolve the alert.
Scenario 2: Missed Check-in
A scheduled check-in is missed.
Expected result:
â€¢	Priority: High, depending on environmental conditions.
â€¢	Alert status: Active.
â€¢	Caregiver can acknowledge or resolve the alert.
10. Local Prototype
Requirements:
â€¢	Python 3.10 or later
â€¢	Modern web browser
â€¢	Internet connection for weather API requests
Clone the repository:
git clone https://github.com/Abilash-source/WarmWatch-2.0.git
cd WarmWatch-2.0
The project includes local prototype modules and test scripts. The deployed Lambda backend uses DynamoDB storage and requires the appropriate AWS configuration.
11. Current Deployment Scope and Future Enhancements
Implemented
â€¢	Static dashboard hosting on Amazon S3.
â€¢	HTTP API integration using API Gateway.
â€¢	Python serverless backend using Lambda.
â€¢	DynamoDB integration.
â€¢	Live weather integration.
â€¢	Environmental attention scoring.
â€¢	Check-in and SOS workflows.
â€¢	Caregiver alert management.
Future Enhancements
â€¢	EventBridge Scheduler integration for automated cloud-based scheduled monitoring.
â€¢	Amazon SNS notifications for caregivers.
â€¢	Secure caregiver authentication and authorization.
â€¢	Improved database design for concurrent access and larger datasets.
â€¢	Enhanced alert history and reporting.
â€¢	Location-specific weather monitoring.
â€¢	HTTPS delivery for the static website through an appropriate CDN configuration.
12. Project Goal
WarmWatch demonstrates how cloud computing, weather information, automated processing, and rule-based analysis can be combined to support caregiver awareness and timely responses during winter conditions.
Project: WarmWatch 2.0
Category: Cloud Computing & DevOps
Backend: Python
Cloud Platform: AWS
Deployment Model: Serverless Architecture
Disclaimer: This project is an educational prototype and is not a substitute for professional medical monitoring or emergency services.


