import os
import json
import sqlite3
import uuid
import streamlit as st
import pandas as pd

# Load cloud secrets into environment variables.
# Locally, existing .env configuration continues to work.
try:
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]

    if "GEMINI_MODEL" in st.secrets:
        os.environ["GEMINI_MODEL"] = st.secrets["GEMINI_MODEL"]
except Exception:
    pass

from src.alert_engine import generate_alerts
from src.security_agent import create_security_agent


# =========================================================
# CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="SkySentinel | Mission Control",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = "data/sky_sentinel.db"


# =========================================================
# CUSTOM DESIGN SYSTEM
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #080F1A;
    --panel: #101B2A;
    --panel2: #142235;
    --border: #22344A;
    --cyan: #42D9E8;
    --text: #EAF2FA;
    --muted: #8FA4BA;
}

.stApp {
    background: var(--bg);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1550px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--text) !important;
}

p, label, span {
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: #0C1624;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] .block-container {
    padding-top: 2rem;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #142438, #101B2A);
    border: 1px solid #263C53;
    border-radius: 15px;
    padding: 20px 20px;
    min-height: 125px;
}

[data-testid="stMetricLabel"] {
    color: #9BB0C5 !important;
    font-size: 13px !important;
}

[data-testid="stMetricValue"] {
    color: #F3F8FC !important;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 32px !important;
}

[data-testid="stMetricDelta"] {
    font-size: 12px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
}

.stTextInput input, .stSelectbox div[data-baseweb="select"] {
    background: #142235 !important;
    border-color: #2B4058 !important;
    color: #EAF2FA !important;
    border-radius: 9px !important;
}

.stButton button {
    background: linear-gradient(100deg, #087F9A, #20B9C9);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton button:hover {
    background: #27C9D8;
    color: #07111D;
    border: none;
}

hr {
    border-color: #26394E;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
}

[data-testid="stAlert"] {
    border-radius: 10px;
}

.small-muted {
    color: #91A7BD;
    font-size: 12px;
}

.hero {
    background:
        radial-gradient(circle at 85% 15%, #16445A 0%, transparent 35%),
        linear-gradient(120deg, #142B40, #0D1929 65%);
    border: 1px solid #29445B;
    border-radius: 18px;
    padding: 27px 30px;
    margin-bottom: 25px;
}

.hero-tag {
    color: #48D7E5;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 700;
}

.hero-title {
    color: #F2F8FD;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 31px;
    font-weight: 700;
    margin-top: 8px;
}

.hero-desc {
    color: #A6B9CC;
    font-size: 14px;
    margin-top: 7px;
}

.status-pill {
    display: inline-block;
    background: #123B37;
    color: #6CE6B2;
    border: 1px solid #246B5B;
    padding: 6px 11px;
    border-radius: 30px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.5px;
}

.section-label {
    color: #91A7BD;
    font-size: 11px;
    letter-spacing: 1.5px;
    font-weight: 700;
    margin-bottom: 12px;
}

.event-card {
    background: #101D2C;
    border: 1px solid #263C52;
    border-radius: 12px;
    padding: 15px 18px;
    margin-bottom: 10px;
}

.event-card strong {
    color: #EDF5FC;
}

.event-card p {
    color: #9BB0C5;
    font-size: 13px;
    margin-bottom: 0;
}

.footer {
    color: #647B91;
    font-size: 11px;
    text-align: center;
    padding: 25px 0 5px;
}
/* SIDEBAR NAVIGATION — HIGH CONTRAST FIX */
[data-testid="stSidebar"] [role="radiogroup"] label {
    color: #EAF2FA !important;
    opacity: 1 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label p {
    color: #EAF2FA !important;
    opacity: 1 !important;
    font-weight: 500 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover p {
    color: #42D9E8 !important;
}

/* Sidebar text visibility */
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #EAF2FA !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# DATABASE FUNCTIONS
# =========================================================

def load_table(table_name):
    if not os.path.exists(DB_PATH):
        return []

    allowed_tables = {"events", "frames"}

    if table_name not in allowed_tables:
        return []

    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            f"SELECT * FROM {table_name}"
        ).fetchall()

    return [dict(row) for row in rows]


def prepare_events(raw_events):
    prepared = []

    for event in raw_events:
        item = dict(event)

        item["objects"] = json.loads(item["objects_json"])
        item["telemetry"] = json.loads(item["telemetry_json"])

        prepared.append(item)

    return prepared


# =========================================================
# LOAD APPLICATION DATA
# =========================================================

raw_events = load_table("events")
frames = load_table("frames")
events = prepare_events(raw_events)

alert_input = [
    {
        "event_id": event["event_id"],
        "timestamp_seconds": event["timestamp_seconds"],
        "objects": event["objects"],
        "telemetry": event["telemetry"]
    }
    for event in events
]

alerts = generate_alerts(alert_input)

all_objects = [
    obj
    for event in events
    for obj in event["objects"]
]


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.markdown("""
    <div style="font-family:Space Grotesk;font-size:23px;
                font-weight:700;color:#EAF5FC;">
        🛡️ SkySentinel
    </div>
    <div style="color:#829AB0;font-size:11px;
                letter-spacing:1px;margin-top:5px;">
        AUTONOMOUS SECURITY INTELLIGENCE
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown(
        '<div class="section-label">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    page = st.radio(
    "Navigation",
    [
        "Mission Control",
        "Video Processing",
        "Threat Intelligence",
        "Vision Explorer",
        "Tracking Visualization",
        "Geofence Monitoring",
        "AI Copilot"
    ],
    label_visibility="collapsed"
)

    st.divider()

    st.markdown(
        '<div class="section-label">MISSION INFORMATION</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div style="background:#142235;padding:13px;
                border-radius:10px;border:1px solid #263C52;">
        <div style="color:#8FA4BA;font-size:11px;">MISSION ID</div>
        <div style="color:#EAF2FA;font-weight:600;">SKY-DEMO-001</div>
        <br>
        <div style="color:#8FA4BA;font-size:11px;">ENVIRONMENT</div>
        <div style="color:#42D9E8;font-weight:600;">SIMULATION MODE</div>
        <br>
        <div style="color:#8FA4BA;font-size:11px;">DATA SOURCE</div>
        <div style="color:#EAF2FA;font-weight:600;">LOCAL SQLITE</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.caption("SkySentinel v1.0")
    st.caption("AI Security Monitoring Platform")


# =========================================================
# COMMON HEADER
# =========================================================

page_headers = {
    "Mission Control": (
        "Mission Control Center",
        "Monitor mission performance, visual observations and drone telemetry."
    ),
    "Video Processing": (
        "Video Intelligence Processing",
        "Upload security footage and run the complete SkySentinel analysis pipeline."
    ),
    "Threat Intelligence": (
        "Threat Intelligence",
        "Investigate detected objects, event history and operational alerts."
    ),
    "Vision Explorer": (
        "Vision Explorer",
        "Inspect extracted video frames and Gemini visual analysis."
    ),
    "Tracking Visualization": (
        "Object Tracking Intelligence",
        "Visualize detected people and vehicles with persistent tracking IDs."
    ),
    "Geofence Monitoring": (
        "Restricted Zone Monitoring",
        "Monitor simulated drone GPS positions against defined security boundaries."
    ),
    "AI Copilot": (
        "SkySentinel AI Copilot",
        "Investigate recorded events using natural-language questions."
    )
}

hero_title, hero_description = page_headers[page]

st.markdown(f"""
<div class="hero">
    <div class="hero-tag">DRONE SECURITY INTELLIGENCE PLATFORM</div>
    <div class="hero-title">{hero_title}</div>
    <div class="hero-desc">{hero_description}</div>
    <br>
    <span class="status-pill">● SIMULATION ENVIRONMENT</span>
</div>
""", unsafe_allow_html=True)


# =========================================================
# PAGE 1 — MISSION CONTROL
# =========================================================

if page == "Mission Control":

    st.markdown("### Operational Overview")
    st.caption("Summary of indexed video frames and detected events.")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Frames Indexed", len(frames))
    c2.metric("Events Detected", len(events))
    c3.metric("Objects Observed", len(all_objects))
    c4.metric("Alerts Generated", len(alerts))

    st.write("")

    left, right = st.columns([1.5, 1])

    with left:
        with st.container(border=True):
            st.markdown("#### Event Activity")

            if events:
                activity_df = pd.DataFrame([
                    {
                        "Timestamp": event["timestamp_seconds"],
                        "Events": 1
                    }
                    for event in events
                ])

                st.bar_chart(
                    activity_df.set_index("Timestamp"),
                    color="#42D9E8",
                    height=240
                )
            else:
                st.info("No event activity is available yet.")

    with right:
        with st.container(border=True):
            st.markdown("#### Object Distribution")

            if all_objects:
                distribution = pd.Series(
                    [obj["category"] for obj in all_objects]
                ).value_counts()

                st.bar_chart(
                    distribution,
                    color="#42D9E8",
                    height=240
                )
            else:
                st.info("No objects have been detected.")

    st.write("")

    left, right = st.columns([1.1, 1])

    with left:
        with st.container(border=True):
            st.markdown("#### Latest Security Events")

            if events:
                for event in reversed(events[-5:]):
                    categories = ", ".join(
                        obj.get("category", "unknown")
                        for obj in event["objects"]
                    )

                    st.markdown(f"""
                    <div class="event-card">
                        <strong>{event['event_id']}</strong>
                        <p>
                            {categories} ·
                            {event['timestamp_seconds']} seconds
                        </p>
                        <p>{event['summary']}</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No security events recorded.")

    with right:
        with st.container(border=True):
            st.markdown("#### Drone Telemetry")

            if events:
                latest = events[-1]["telemetry"]

                st.metric(
                    "Battery Level",
                    f"{latest['battery_percent']}%"
                )

                st.metric(
                    "Altitude",
                    f"{latest['altitude_m']} m"
                )

                st.metric(
                    "Flight Speed",
                    f"{latest['speed_mps']} m/s"
                )

                st.markdown(
                    f"**Drone status:** `{latest['drone_status']}`"
                )

                st.caption("Values from the latest indexed event.")
            else:
                st.info("No telemetry data available.")

    if events:
        with st.container(border=True):
            st.markdown("#### Last Recorded Drone Position")

            latest = events[-1]["telemetry"]

            map_df = pd.DataFrame([{
                "latitude": latest["latitude"],
                "longitude": latest["longitude"]
            }])

            st.map(map_df, zoom=15, use_container_width=True)

            st.caption(
                "Position uses simulated telemetry associated with the event."
            )



# =========================================================
# PAGE 2 — VIDEO PROCESSING
# =========================================================

elif page == "Video Processing":

    st.markdown("### Upload and Analyze Security Footage")
    st.caption(
        "Run frame extraction, Gemini vision analysis, event detection "
        "and database indexing from one workflow."
    )

    with st.container(border=True):
        st.markdown("#### Mission video")

        uploaded_video = st.file_uploader(
            "Choose a security video",
            type=["mp4", "mov", "avi"],
            help="Upload an MP4, MOV or AVI video.",
            key="security_video_uploader"
        )

        col1, col2 = st.columns(2)

        with col1:
            sample_interval = st.number_input(
                "Frame sampling interval (seconds)",
                min_value=0.5,
                max_value=30.0,
                value=1.0,
                step=0.5,
                help="Extract one frame at each selected interval."
            )

        with col2:
            max_frames = st.number_input(
                "Maximum frames for Gemini analysis",
                min_value=1,
                max_value=50,
                value=5,
                step=1,
                help="More analyzed frames provide wider coverage but use more API quota."
            )

        if uploaded_video is not None:
            st.success(f"Video selected: {uploaded_video.name}")
            st.video(uploaded_video)

            if st.button(
                "Start AI Video Analysis",
                type="primary",
                use_container_width=True,
                key="start_video_analysis"
            ):
                try:
                    os.makedirs("data/videos", exist_ok=True)

                    # Use a safe filename and unique suffix to avoid path traversal
                    # and accidental overwriting of an earlier upload.
                    safe_name = os.path.basename(uploaded_video.name)
                    unique_name = f"{uuid.uuid4().hex[:8]}_{safe_name}"
                    video_path = os.path.join("data/videos", unique_name)

                    with open(video_path, "wb") as video_file:
                        video_file.write(uploaded_video.getbuffer())

                    from src.pipeline import process_video

                    with st.status(
                        "SkySentinel is processing your video...",
                        expanded=True
                    ) as processing_status:
                        st.write("Extracting frames and preparing visual evidence...")
                        result = process_video(
                            video_path=video_path,
                            sample_interval=float(sample_interval),
                            max_frames=int(max_frames)
                        )
                        processing_status.update(
                            label="Video analysis completed.",
                            state="complete",
                            expanded=False
                        )

                    st.session_state["last_pipeline_result"] = result
                    st.session_state["last_uploaded_video"] = safe_name
                    st.success("Video processed and indexed successfully.")
                    st.rerun()

                except Exception as error:
                    st.error(f"Video processing failed: {error}")
                    st.exception(error)

    latest_result = st.session_state.get("last_pipeline_result")

    if latest_result:
        st.divider()
        st.markdown("#### Latest processing result")
        st.caption(
            f"Video: {st.session_state.get('last_uploaded_video', 'Uploaded video')}"
        )

        metric1, metric2, metric3, metric4 = st.columns(4)
        metric1.metric("Frames Extracted", latest_result.get("total_frames", 0))
        metric2.metric("Frames Analyzed", latest_result.get("analyzed_frames", 0))
        metric3.metric("Events Detected", latest_result.get("total_events", 0))
        metric4.metric(
            "Video Duration",
            f"{latest_result.get('video_duration_seconds', 0)} s"
        )

        st.info(
            "The results have been indexed in the local database. "
            "Open Mission Control, Threat Intelligence or Vision Explorer "
            "to inspect the latest mission."
        )
    else:
        st.info(
            "No video has been processed in this session yet. "
            "Upload a video above to start a new analysis."
        )


# =========================================================
# PAGE 2 — THREAT INTELLIGENCE
# =========================================================

elif page == "Threat Intelligence":

    st.markdown("### Threat Intelligence")
    st.caption("Investigate detected objects, event history and operational alerts.")

    high = sum(1 for alert in alerts if alert["severity"] == "HIGH")
    medium = sum(1 for alert in alerts if alert["severity"] == "MEDIUM")
    low = sum(1 for alert in alerts if alert["severity"] == "LOW")

    c1, c2, c3 = st.columns(3)

    c1.metric("High Severity", high)
    c2.metric("Medium Severity", medium)
    c3.metric("Low Severity", low)

    st.divider()

    st.markdown("#### Alert Center")

    if alerts:
        for alert in alerts:
            if alert["severity"] == "HIGH":
                st.error(
                    f"🔴 {alert['alert_type']} — {alert['message']}"
                )
            elif alert["severity"] == "MEDIUM":
                st.warning(
                    f"🟠 {alert['alert_type']} — {alert['message']}"
                )
            else:
                st.info(
                    f"🔵 {alert['alert_type']} — {alert['message']}"
                )
    else:
        st.success("No alerts generated.")

    st.divider()

    st.markdown("#### Event Investigation")

    if events:
        event_df = pd.DataFrame([
            {
                "Event ID": event["event_id"],
                "Timestamp": event["timestamp_seconds"],
                "Objects": ", ".join(
                    obj.get("category", "unknown")
                    for obj in event["objects"]
                ),
                "Relevance": event["security_relevance"],
                "Summary": event["summary"]
            }
            for event in events
        ])

        search = st.text_input(
            "Search event records",
            placeholder="Search vehicle, person, EVENT_0001..."
        )

        if search:
            event_df = event_df[
                event_df.astype(str).apply(
                    lambda column: column.str.contains(
                        search, case=False, na=False
                    )
                ).any(axis=1)
            ]

        st.dataframe(
            event_df,
            use_container_width=True,
            hide_index=True
        )

        if not event_df.empty:
            selected_id = st.selectbox(
                "Investigate event",
                event_df["Event ID"].tolist()
            )

            selected = next(
                event for event in events
                if event["event_id"] == selected_id
            )

            with st.container(border=True):
                st.markdown(f"**{selected['event_id']} — Event Details**")
                st.write(selected["summary"])
                st.json(selected["telemetry"])
    else:
        st.info("No events available for investigation.")


# =========================================================
# PAGE 3 — VISION EXPLORER
# =========================================================

elif page == "Vision Explorer":

    st.markdown("### Vision Explorer")
    st.caption("Inspect extracted video frames and Gemini visual analysis.")

    if frames:

        frame_ids = [frame["frame_id"] for frame in frames]

        selected_id = st.selectbox(
            "Select video frame",
            frame_ids
        )

        selected_frame = next(
            frame for frame in frames
            if frame["frame_id"] == selected_id
        )

        left, right = st.columns([1.2, 1])

        with left:
            with st.container(border=True):
                st.markdown("#### Visual Evidence")

                image_path = selected_frame["image_path"]

                if os.path.exists(image_path):
                    st.image(
                        image_path,
                        use_container_width=True
                    )
                else:
                    st.warning("Frame image not found.")

                st.caption(
                    f"{selected_id} · "
                    f"{selected_frame['timestamp_seconds']} seconds"
                )

        with right:
            with st.container(border=True):
                st.markdown("#### Gemini AI Analysis")

                analysis = json.loads(
                    selected_frame["analysis_json"]
                )

                st.markdown(
                    f"**Security relevance:** "
                    f"`{analysis.get('security_relevance', 'unknown')}`"
                )

                st.markdown("**Summary**")
                st.write(analysis.get("summary", "No summary available."))

                st.markdown("**Detected objects**")

                objects = analysis.get("objects", [])

                if objects:
                    for obj in objects:
                        st.markdown(
                            f"- **{obj.get('category', 'unknown')}** — "
                            f"{obj.get('description', '')}"
                        )
                else:
                    st.caption("No objects detected in this frame.")

                st.markdown("**Activities**")
                st.write(
                    ", ".join(analysis.get("activities", []))
                    or "No activities detected."
                )

                with st.expander("View complete AI response"):
                    st.json(analysis)

    else:
        st.info("No frames indexed. Process a video to explore frames.")


# =========================================================
# PAGE 4 — AI COPILOT
# =========================================================

elif page == "AI Copilot":

    st.markdown("### SkySentinel AI Copilot")
    st.caption(
        "Investigate recorded events using natural-language questions."
    )

    st.markdown("""
    <div class="event-card">
        <strong>AI INVESTIGATION ASSISTANT</strong>
        <p>
            Ask questions about detected objects, event timestamps,
            drone telemetry and recorded security observations.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask SkySentinel about your security events..."
    )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Investigating database records..."):

                try:
                    if "security_agent" not in st.session_state:
                        st.session_state.security_agent = (
                            create_security_agent()
                        )

                    response = st.session_state.security_agent.invoke({
                        "messages": [
                            {
                                "role": "user",
                                "content": question
                            }
                        ]
                    })

                    answer = response["messages"][-1].content

                    if isinstance(answer, list):
                        answer = "\n".join(
                            item.get("text", "")
                            for item in answer
                            if isinstance(item, dict)
                            and item.get("type") == "text"
                        )

                    st.markdown(answer)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as error:
                    st.error(f"AI assistant error: {error}")

    if st.button("Clear conversation"):
        st.session_state.chat_history = []
        st.rerun()


# =========================================================
# PAGE 5 — TRACKING VISUALIZATION
# =========================================================

elif page == "Tracking Visualization":

    st.markdown("### Object Tracking Visualization")
    st.caption(
        "Inspect detected objects, bounding boxes and persistent tracking IDs."
    )

    tracking_path = "data/processed/tracking_results.json"

    if not os.path.exists(tracking_path):
        st.warning(
            "No tracking results found. Process a video and generate "
            "the tracking overlay first."
        )
    else:
        try:
            with open(tracking_path, "r", encoding="utf-8") as file:
                tracking_data = json.load(file)

            tracking_frames = tracking_data.get("frames", [])
            summaries = tracking_data.get("active_track_summaries", [])

            metric1, metric2, metric3 = st.columns(3)
            metric1.metric(
                "Unique Objects",
                tracking_data.get("total_unique_tracks", len(summaries))
            )
            metric2.metric(
                "Tracking Observations",
                tracking_data.get("total_tracking_observations", 0)
            )
            metric3.metric("Frames Visualized", len(tracking_frames))

            st.divider()
            st.markdown("#### Detected Object Tracks")

            if summaries:
                summary_columns = st.columns(min(len(summaries), 3))
                for index, obj in enumerate(summaries):
                    with summary_columns[index % len(summary_columns)]:
                        with st.container(border=True):
                            st.markdown(f"**{obj.get('track_id', 'Unknown')}**")
                            st.caption(obj.get("category", "object").title())
                            st.metric("Observations", obj.get("observations", 0))
                            st.write(f"First seen: {obj.get('first_seen', 0)} s")
                            st.write(f"Last seen: {obj.get('last_seen', 0)} s")
            else:
                st.info("No tracked objects are available in this mission.")

            st.divider()
            st.markdown("#### Annotated Video Frames")

            available_frames = [
                frame for frame in tracking_frames
                if frame.get("annotated_image")
                and os.path.exists(frame["annotated_image"])
            ]

            if available_frames:
                frame_options = [
                    f"{frame.get('frame_id', 'Frame')} — "
                    f"{frame.get('timestamp_seconds', 0):.1f} s"
                    for frame in available_frames
                ]

                selected_label = st.selectbox(
                    "Select an annotated frame",
                    frame_options,
                    key="tracking_frame_selector"
                )
                selected_frame = available_frames[frame_options.index(selected_label)]

                left, right = st.columns([1.5, 1])
                with left:
                    st.image(
                        selected_frame["annotated_image"],
                        caption=f"SkySentinel tracking overlay — {selected_frame.get('frame_id', '')}",
                        use_container_width=True
                    )

                with right:
                    st.markdown("##### Frame Information")
                    st.write(f"**Frame:** {selected_frame.get('frame_id', 'Unknown')}")
                    st.write(
                        f"**Timestamp:** "
                        f"{selected_frame.get('timestamp_seconds', 0):.1f} seconds"
                    )
                    objects = selected_frame.get("tracked_objects", [])
                    st.write(f"**Objects detected:** {len(objects)}")
                    if objects:
                        for obj in objects:
                            st.markdown(
                                f"- **{obj.get('track_id', 'Unknown')}** — "
                                f"{obj.get('category', 'object').title()}"
                            )
                            if obj.get("description"):
                                st.caption(obj["description"])
                    else:
                        st.info("No objects detected in this frame.")

                with st.expander("View all annotated frames"):
                    for frame in available_frames:
                        st.image(
                            frame["annotated_image"],
                            caption=(
                                f"{frame.get('frame_id', '')} — "
                                f"{frame.get('timestamp_seconds', 0):.1f} s"
                            ),
                            use_container_width=True
                        )
            elif tracking_frames:
                st.warning(
                    "Tracking data exists, but annotated images were not found. "
                    "Run `python -m scripts.generate_tracking_overlay`."
                )
            else:
                st.info("No frame-level tracking results are available.")

        except (json.JSONDecodeError, OSError, KeyError, TypeError) as error:
            st.error(f"Could not load tracking visualization: {error}")


# =========================================================
# PAGE 6 — GEOFENCE MONITORING
# =========================================================

elif page == "Geofence Monitoring":

    st.markdown("### Restricted Zone Monitoring")
    st.caption(
        "Review simulated drone GPS positions and restricted-zone transitions."
    )

    geofence_path = "data/processed/geofence_results.json"

    if not os.path.exists(geofence_path):
        st.warning(
            "No geofence results found. Run video processing or "
            "`python -m scripts.test_geofence_pipeline` first."
        )
    else:
        try:
            with open(geofence_path, "r", encoding="utf-8") as file:
                geofence_data = json.load(file)

            # Support both pipeline output and standalone test output.
            results = geofence_data.get(
                "results",
                geofence_data.get("observations", [])
            )
            zone = geofence_data.get("zone", {
                "zone_id": "ZONE_001",
                "name": "Restricted Security Perimeter",
                "radius_meters": 20
            })

            transitions = [
                item for item in results
                if item.get("transition")
            ]

            entries = [
                item for item in transitions
                if item.get("transition") == "ZONE_ENTRY"
            ]
            exits = [
                item for item in transitions
                if item.get("transition") == "ZONE_EXIT"
            ]

            latest = results[-1] if results else None

            st.markdown("#### Restricted Zone")
            zone_col1, zone_col2, zone_col3 = st.columns(3)
            zone_col1.metric("Zone ID", zone.get("zone_id", "ZONE_001"))
            zone_col2.metric("Zone Radius", f"{zone.get('radius_meters', 20)} m")
            zone_col3.metric("GPS Observations", len(results))

            st.markdown(
                f"**Zone name:** {zone.get('name', 'Restricted Security Perimeter')}"
            )
            st.caption(
                "This demonstration monitors the simulated drone GPS position. "
                "It does not establish the independent GPS location of detected people or vehicles."
            )

            st.divider()
            st.markdown("#### Current Drone Geofence Status")

            if latest:
                status_col1, status_col2, status_col3 = st.columns(3)

                status = latest.get("status", "UNKNOWN")
                status_col1.metric("Zone Status", status)
                status_col2.metric(
                    "Distance from Center",
                    f"{latest.get('distance_meters', 0):.2f} m"
                )
                status_col3.metric(
                    "Distance Limit",
                    f"{latest.get('radius_meters', zone.get('radius_meters', 20))} m"
                )

                if status == "INSIDE":
                    st.error("Drone position is INSIDE the restricted zone.")
                elif status == "OUTSIDE":
                    st.success("Drone position is OUTSIDE the restricted zone.")
                else:
                    st.info("The latest geofence status is unavailable.")

                gps_col1, gps_col2 = st.columns(2)
                gps_col1.metric("Latitude", latest.get("latitude", "—"))
                gps_col2.metric("Longitude", latest.get("longitude", "—"))
                st.caption(
                    f"Latest telemetry timestamp: "
                    f"{latest.get('timestamp_seconds', '—')} seconds"
                )
            else:
                st.info("No geofence observations are available.")

            st.divider()
            st.markdown("#### Geofence Alert Summary")

            alert_col1, alert_col2, alert_col3 = st.columns(3)
            alert_col1.metric("Total Transitions", len(transitions))
            alert_col2.metric("Zone Entries", len(entries))
            alert_col3.metric("Zone Exits", len(exits))

            if transitions:
                for item in reversed(transitions):
                    transition = item.get("transition")
                    timestamp = item.get("timestamp_seconds", "—")
                    distance = item.get("distance_meters", "—")
                    severity = item.get("severity", "UNKNOWN")

                    message = (
                        f"{transition} at {timestamp} s — "
                        f"distance {distance} m — severity {severity}"
                    )

                    if severity == "HIGH":
                        st.error(message)
                    elif severity == "MEDIUM":
                        st.warning(message)
                    else:
                        st.info(message)
            else:
                st.success("No zone entry or exit transitions recorded.")

            st.divider()
            st.markdown("#### GPS Monitoring History")

            if results:
                history_df = pd.DataFrame([
                    {
                        "Time (s)": item.get("timestamp_seconds"),
                        "Latitude": item.get("latitude"),
                        "Longitude": item.get("longitude"),
                        "Distance (m)": item.get("distance_meters"),
                        "Zone Status": item.get("status"),
                        "Transition": item.get("transition") or "—",
                        "Severity": item.get("severity", "NONE")
                    }
                    for item in results
                ])

                st.dataframe(
                    history_df,
                    use_container_width=True,
                    hide_index=True
                )

                # Render the restricted zone and simulated drone path.
                valid_points = [
                    {
                        "latitude": item.get("latitude"),
                        "longitude": item.get("longitude"),
                        "status": item.get("status", "UNKNOWN"),
                        "timestamp_seconds": item.get("timestamp_seconds")
                    }
                    for item in results
                    if item.get("latitude") is not None
                    and item.get("longitude") is not None
                ]

                if valid_points:
                    import math
                    import pydeck as pdk

                    st.markdown("#### Simulated Drone GPS Path")

                    # Use the configured zone centre when present; otherwise
                    # fall back to the centre used by the simulation.
                    center_lat = float(zone.get("latitude", 16.5062))
                    center_lon = float(zone.get("longitude", 80.6480))
                    radius_m = float(zone.get("radius_meters", 20))

                    # Approximate a geodesic circle in latitude/longitude.
                    # This is suitable for visualizing this small 20 m zone.
                    circle_coordinates = []
                    earth_radius_m = 6371000
                    for angle in range(73):
                        bearing = math.radians(angle * 5)
                        angular_distance = radius_m / earth_radius_m
                        lat1 = math.radians(center_lat)
                        lon1 = math.radians(center_lon)

                        lat2 = math.asin(
                            math.sin(lat1) * math.cos(angular_distance)
                            + math.cos(lat1) * math.sin(angular_distance)
                            * math.cos(bearing)
                        )
                        lon2 = lon1 + math.atan2(
                            math.sin(bearing) * math.sin(angular_distance)
                            * math.cos(lat1),
                            math.cos(angular_distance)
                            - math.sin(lat1) * math.sin(lat2)
                        )
                        circle_coordinates.append(
                            [math.degrees(lon2), math.degrees(lat2)]
                        )

                    path_coordinates = [
                        [point["longitude"], point["latitude"]]
                        for point in valid_points
                    ]
                    inside_points = [
                        point for point in valid_points
                        if point["status"] == "INSIDE"
                    ]
                    outside_points = [
                        point for point in valid_points
                        if point["status"] == "OUTSIDE"
                    ]
                    latest_point = valid_points[-1]

                    layers = [
                        pdk.Layer(
                            "PolygonLayer",
                            data=[{"polygon": circle_coordinates}],
                            get_polygon="polygon",
                            get_fill_color=[220, 53, 69, 45],
                            get_line_color=[255, 90, 105, 230],
                            line_width_min_pixels=3,
                            stroked=True,
                            filled=True,
                            pickable=False
                        ),
                        pdk.Layer(
                            "PathLayer",
                            data=[{"path": path_coordinates}],
                            get_path="path",
                            get_color=[66, 217, 232, 220],
                            width_min_pixels=3,
                            pickable=False
                        ),
                        pdk.Layer(
                            "ScatterplotLayer",
                            data=inside_points,
                            get_position="[longitude, latitude]",
                            get_fill_color=[255, 80, 90, 220],
                            get_radius=3,
                            radius_min_pixels=5,
                            radius_max_pixels=9,
                            pickable=True
                        ),
                        pdk.Layer(
                            "ScatterplotLayer",
                            data=outside_points,
                            get_position="[longitude, latitude]",
                            get_fill_color=[66, 217, 150, 220],
                            get_radius=3,
                            radius_min_pixels=5,
                            radius_max_pixels=9,
                            pickable=True
                        ),
                        pdk.Layer(
                            "ScatterplotLayer",
                            data=[{
                                "latitude": center_lat,
                                "longitude": center_lon
                            }],
                            get_position="[longitude, latitude]",
                            get_fill_color=[255, 190, 70, 255],
                            get_line_color=[255, 255, 255, 255],
                            get_radius=4,
                            radius_min_pixels=7,
                            radius_max_pixels=12,
                            stroked=True,
                            line_width_min_pixels=2,
                            pickable=False
                        ),
                        pdk.Layer(
                            "ScatterplotLayer",
                            data=[latest_point],
                            get_position="[longitude, latitude]",
                            get_fill_color=[66, 217, 232, 255],
                            get_line_color=[255, 255, 255, 255],
                            get_radius=5,
                            radius_min_pixels=9,
                            radius_max_pixels=15,
                            stroked=True,
                            line_width_min_pixels=2,
                            pickable=True
                        )
                    ]

                    view_state = pdk.ViewState(
                        latitude=center_lat,
                        longitude=center_lon,
                        zoom=17,
                        pitch=0,
                        bearing=0
                    )

                    deck = pdk.Deck(
                        layers=layers,
                        initial_view_state=view_state,
                        map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
                        tooltip={
                            "html": "<b>Status:</b> {status}<br/>"
                                    "<b>Time:</b> {timestamp_seconds} s",
                            "style": {
                                "backgroundColor": "#101B2A",
                                "color": "#EAF2FA"
                            }
                        }
                    )

                    st.pydeck_chart(deck, use_container_width=True)

                    legend_col1, legend_col2, legend_col3, legend_col4 = st.columns(4)
                    legend_col1.markdown("🔴 **Restricted boundary / inside**")
                    legend_col2.markdown("🟢 **Outside zone**")
                    legend_col3.markdown("🟡 **Zone centre**")
                    legend_col4.markdown("🔵 **Latest drone position**")
                    st.caption(
                        f"Restricted-zone radius: {radius_m:.0f} m. "
                        "The cyan line connects the simulated GPS observations. "
                        "This map visualizes simulated drone telemetry only."
                    )


        except (json.JSONDecodeError, OSError, TypeError, ValueError) as error:
            st.error(f"Could not load geofence results: {error}")


# =========================================================
# FOOTER
# =========================================================

st.markdown("""
<div class="footer">
    SKY SENTINEL · AUTONOMOUS SECURITY INTELLIGENCE
    <br><br>
    Demonstration environment · Simulated drone telemetry ·
    Gemini AI · SQLite
</div>
""", unsafe_allow_html=True)
