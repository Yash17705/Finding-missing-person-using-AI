import streamlit as st

st.set_page_config(page_title="Help & User Guide", page_icon="📖", layout="wide")

st.title("📖 System Manual & Operations Guide")
st.markdown("#### Missing Person Identification System — Powered by MediaPipe & KNN")

st.write("---")

# ── Navigation Tabs ───────────────────────────────────────────────────────────
tab_flow, tab_roles, tab_ai, tab_faq, tab_contacts = st.tabs(
    [
        "🔄 Workflow & Process",
        "👥 Roles & Permissions",
        "🧠 AI & Facial Pipeline",
        "❓ FAQ & Troubleshooting",
        "🚨 Emergency Contacts",
    ]
)

# ── Tab 1: Workflow ───────────────────────────────────────────────────────────
with tab_flow:
    st.subheader("End-to-End Case Lifecycle")

    st.markdown(
        """
        The system connects law enforcement with crowdsourced citizen sightings through an automated, privacy-first AI matching pipeline:
        """
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            ### 1️⃣ Report & Register
            - **Officer/Admin** registers a missing person report in `1_Register New Case`.
            - Uploads a clear front-facing photograph.
            - AI detects the face and extracts a **468-point 3D landmark mesh**.
            - Case is assigned status **`NF` (Not Found)**.
            """
        )

    with col2:
        st.markdown(
            """
            ### 2️⃣ Public Sightings
            - **Citizens** submit sightings via the public mobile portal (`mobile_app.py`) without requiring login.
            - Sighting can be submitted via:
              - Photo upload
              - Live camera snap
              - Video clip (auto-extracts unique faces per frame)
            - Location and reporter contact are recorded.
            """
        )

    with col3:
        st.markdown(
            """
            ### 3️⃣ AI Match & Alert
            - **Admin** navigates to `3_Match Cases` and clicks **Match Cases**.
            - KNN model compares sighting vectors against open missing person cases.
            - Matches within threshold are flagged as **`F` (Found)**.
            - Complainant receives an automated email notification.
            """
        )

    st.write("---")
    st.info(
        "💡 **Geospatial Insights:** All active and resolved cases are dynamically mapped in `5_Map` and on the Home dashboard, showing high-concentration search zones across Indian cities."
    )

# ── Tab 2: Roles & Permissions ────────────────────────────────────────────────
with tab_roles:
    st.subheader("Role-Based Access Control (RBAC)")

    st.markdown(
        """
        The platform enforces role-based boundaries configured in `login_config.yml`:
        """
    )

    st.markdown(
        """
        | Capability | Admin Role | Officer Role | Public (Unauthenticated) |
        | :--- | :---: | :---: | :---: |
        | **Register New Cases** | ✅ Yes | ✅ Yes | ❌ No |
        | **View Own Registered Cases** | ✅ Yes | ✅ Yes | ❌ No |
        | **View All Department Cases** | ✅ Yes | ❌ No | ❌ No |
        | **Edit / Delete Cases** | ✅ Yes | ❌ No | ❌ No |
        | **Trigger AI KNN Match Engine** | ✅ Yes | ❌ No | ❌ No |
        | **Submit Sighting (Photo / Live Camera / Video)** | ✅ Yes | ✅ Yes | ✅ Yes |
        | **Export Case Data to CSV** | ✅ Yes | ❌ No | ❌ No |
        | **Geographic Density Map** | ✅ Yes | ✅ Yes | ❌ No |
        """
    )

    st.write("")
    st.markdown(
        """
        > **Note:** To create a new officer or admin account, generate a bcrypt password hash and add the user credentials to `login_config.yml`.
        """
    )

# ── Tab 3: AI Pipeline ────────────────────────────────────────────────────────
with tab_ai:
    st.subheader("Facial Recognition & Feature Engineering")

    st.markdown(
        """
        Unlike conventional facial recognition systems that store vulnerable biometric images, this platform utilizes **geometric landmark vectorization**:
        """
    )

    ai_col1, ai_col2 = st.columns(2)

    with ai_col1:
        st.markdown("#### Google MediaPipe Face Landmarker")
        st.write(
            "- Scans the photo to localize facial boundaries.\n"
            "- Extracts **468 three-dimensional landmarks** $(X, Y, Z)$ covering contours of the eyes, nose bridge, jawline, and lips.\n"
            "- Flattens the coordinates into a **1,404-dimensional normalized vector**.\n"
            "- Fast CPU inference (~50ms per frame) without requiring heavy GPUs."
        )

    with ai_col2:
        st.markdown("#### K-Nearest Neighbors (KNN) Matching")
        st.write(
            "- Represents all open cases in a 1,404-dimensional metric space.\n"
            "- Uses a **Ball Tree** algorithm for sub-linear nearest-neighbor queries.\n"
            "- Computes **Euclidean Distance** between sightings and open cases.\n"
            "- Converts distance to a **Match Confidence Percentage**.\n"
            "- Sensitivity can be tuned dynamically via the Admin Threshold Slider."
        )

# ── Tab 4: FAQ ────────────────────────────────────────────────────────────────
with tab_faq:
    st.subheader("Frequently Asked Questions")

    with st.expander("Q: What happens if a photo contains multiple people?"):
        st.write(
            "The system uses MediaPipe's multi-face detection (up to 5 faces simultaneously). During case registration, if multiple people are in frame, the system identifies and presents the detected face for confirmation."
        )

    with st.expander("Q: How does video sighting analysis work?"):
        st.write(
            "When a video is uploaded on `mobile_app.py`, OpenCV samples frames at regular intervals. MediaPipe extracts faces per frame, filters out redundant/duplicate faces, and creates separate sighting records for each unique face spotted."
        )

    with st.expander("Q: Does this app send data to external third-party cloud servers?"):
        st.write(
            "No. All biometric extraction, database lookups, and machine learning matching occur 100% locally on this machine. No personal biometric data or photos are transmitted to outside servers."
        )

    with st.expander("Q: How can I reset the database to start fresh?"):
        st.code("rm sqlite_database.db", language="bash")
        st.write("The database and tables will automatically re-create on the next application launch.")

# ── Tab 5: Contacts ───────────────────────────────────────────────────────────
with tab_contacts:
    st.subheader("Emergency Helplines & Authorities")

    st.markdown(
        """
        In case of an urgent missing person sighting or child emergency in India:

        - 🚨 **National Emergency Number:** `112`
        - 👮 **Police Control Room:** `100`
        - 👶 **Childline India (Missing Children):** `1098`
        - 👩 **Women Helpline:** `1091` / `181`
        - 🌐 **TrackChild National Portal:** [trackchild.gov.in](https://trackchild.gov.in)
        """
    )

