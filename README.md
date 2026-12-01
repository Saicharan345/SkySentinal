\# SkySentinel – AI-Powered Drone Security Analyst



SkySentinel is an AI-powered drone security analysis platform that analyzes video footage, detects objects, tracks objects across sampled frames, monitors simulated drone telemetry, and identifies geofence events.



\## Key Features



\- AI-powered video frame analysis using Google Gemini.

\- Object detection and tracking across analyzed frames.

\- Security event detection and alert generation.

\- Drone GPS telemetry monitoring.

\- Restricted-zone geofencing with entry and exit alerts.

\- SQLite database for storing mission events.

\- Gemini-powered AI Copilot using LangChain.

\- Interactive Streamlit dashboard.



\## Technology Stack



Python, Streamlit, Google Gemini API, LangChain, OpenCV, SQLite, Pandas.



\## Installation



1\. Clone the repository:



&#x20;  `git clone https://github.com/Saicharan345/SkySentinal.git`



2\. Open the project directory:



&#x20;  `cd SkySentinal`



3\. Install dependencies:



&#x20;  `pip install -r requirements.txt`



4\. Create a `.env` file using `.env.example` and configure:



&#x20;  - `GEMINI\_API\_KEY`

&#x20;  - `GEMINI\_MODEL`



5\. Run the application:



&#x20;  `streamlit run app.py`



\## Testing



Run:



`python -m pytest -v`



\## Important Notes



Drone GPS telemetry is simulated for demonstration purposes. Object tracking associates detections across sampled frames and is not continuous real-time tracking.



\## Project



SkySentinel – Autonomous Security Intelligence for Drone Operations.

