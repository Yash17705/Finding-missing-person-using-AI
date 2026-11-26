# AI-Powered Missing Person Identification System (MPIS)

A privacy-preserving facial recognition and crowdsourced sighting platform designed to accelerate missing person investigations. The system connects law enforcement with the public through two interconnected portals powered by 3D facial landmark vectorization and K-Nearest Neighbors (KNN) classification.

---

## System Overview

The platform operates on a dual-portal architecture sharing a local database:

1. **Law Enforcement & Admin Portal (`Home.py`):**
   - Secure login with role-based permissions (Admin & Officer).
   - Real-time case tracking dashboard and OpenStreetMap geospatial distribution map.
   - Case registration with automated face detection and landmark extraction.
   - Case directory with search, filtering, CSV export, and printable official missing flyers.
   - Automated AI matching engine with side-by-side visual comparison and sensitivity controls.
   - Interactive operations manual and emergency helpline directory.

2. **Public Citizen Sighting Portal (`mobile_app.py`):**
   - Mobile-responsive reporting interface with zero login requirements.
   - Multiple submission modes: **Photo Upload**, **Live Camera Snapshot**, or **CCTV Video Clip**.
   - Automatic frame-by-frame face isolation for video uploads using OpenCV.
   - Sighting location, timestamp, and reporter contact collection.

---

## Architecture Flow

```mermaid
flowchart LR
    subgraph Officer_Portal ["👮 Law Enforcement Portal (:8501)"]
        A[Register Missing Person] -->|Extract 468 3D Landmarks| C[(SQLite Database)]
        D[All Cases Manager] --> C
        E[Printable Notice Generator] --> D
        F[Geospatial City Map] --> C
    end

    subgraph Citizen_Portal ["📱 Public Citizen Portal (:8502)"]
        G[Citizen Sighting] -->|Photo / Live Camera / Video| H[Face Detection & Mesh Extraction]
        H -->|Store Sighting Vector| C
    end

    subgraph AI_Engine ["🧠 AI Matching Engine"]
        C --> I[KNN Vector Comparison]
        I -->|Distance < Threshold| J[Confirmed Match Found]
        J -->|Side-by-Side Review Card| Officer_Portal
        J -->|Status: Found| C
        J -->|SMTP Alert| K[Complainant Email Notification]
    end
```

---

## Key Features

- **Geometric Face Mesh Vectorization:** Uses Google MediaPipe Face Landmarker to extract 468 three-dimensional points ($X, Y, Z$) normalized across facial contours, creating a 1,404-dimensional landmark vector. No raw biometric embeddings are stored or transmitted.
- **Fast KNN Matching:** Employs Scikit-learn's K-Nearest Neighbors algorithm with Ball Tree indexing for instant nearest-neighbor queries across open cases.
- **Side-by-Side Visual Verification:** Displays the registered missing person photo alongside the citizen sighting photo with match confidence percentage, KNN Euclidean distance, and sighting location.
- **Dynamic Sensitivity Slider:** Allows administrators to adjust matching thresholds ($0.5$ to $5.0$) between **Strict** ($<2.0$), **Balanced** ($2.0–3.5$), and **Exploratory** ($>3.5$) modes.
- **Live Camera / Mobile Capture:** Citizens can snap a live photo directly from their smartphone or webcam using `st.camera_input`.
- **CCTV Video Analysis:** Upload video footage to isolate and index unique faces across video frames using OpenCV.
- **Printable Missing Person Notices:** Generate official police-style notices with embedded base64 photos, vital details, and emergency numbers, complete with print styling and HTML download.
- **Interactive OpenStreetMap Geospatial Mapping:** Visualizes case density and status across Indian cities using Folium and OpenStreetMap with zero proprietary API keys required.
- **Role-Based Access Control (RBAC):** Admins can manage all cases, edit/delete records, and run the matching engine; Officers track assigned cases.
- **100% Local Execution:** Runs completely on-device with SQLite and cached MediaPipe weights; no external cloud dependencies or API keys needed.

---

## Tech Stack

- **Frontend & Web Framework:** Streamlit, Streamlit-Authenticator, Streamlit-Folium
- **AI & Computer Vision:** Google MediaPipe (Face Landmarker), OpenCV (Video processing)
- **Machine Learning:** Scikit-learn (K-Nearest Neighbors, Ball Tree)
- **Data & Database:** SQLModel, SQLite, Pandas, NumPy
- **Mapping:** Folium, OpenStreetMap

---

## Project Structure

```
Finding-missing-person-using-AI/
├── Home.py                      # Officer & Admin portal entry point and KPI dashboard
├── mobile_app.py                # Public citizen sighting submission portal
├── login_config.yml             # Hashed user credentials, roles, and cookie configuration
├── requirements.txt             # Project dependencies
├── face_landmarker.task         # Google MediaPipe 3D face landmarker model weights
├── sqlite_database.db           # SQLite database for cases and public submissions
├── resources/                   # Local storage for case and sighting photos (<uuid>.jpg)
├── pages/                       # Multi-page application structure
│   ├── 1_Register New Case.py   # Officer case registration with MediaPipe detection
│   ├── 2_All Cases.py           # Case directory, filters, CSV export & Flyer generator
│   ├── 3_Match Cases.py         # AI KNN matching, side-by-side verification & threshold controls
│   ├── 4_Help.py                # System operations guide, RBAC table & emergency hotlines
│   ├── 5_Map.py                 # Interactive OpenStreetMap case density visualization
│   └── helper/                  # Core utility modules
│       ├── data_models.py       # SQLModel ORM schemas with timezone-aware datetimes
│       ├── db_queries.py        # Database operations and query helpers
│       ├── match_algo.py        # KNN nearest-neighbor matching implementation
│       ├── train_model.py       # Ball Tree model fitting and caching logic
│       ├── emailer.py           # Automated SMTP match notification dispatcher
│       └── utils.py             # MediaPipe landmark extraction & video frame parser
└── scripts/                     # Data seeding utilities
    ├── download_celebrity_images.py  # Sample image fetcher (DuckDuckGo + Wikimedia API)
    ├── bulk_upload.py           # Feature extraction and database seeding script
    └── bulk_data/               # Storage for raw demo images
```

---

## Getting Started

### 1. Prerequisites
- **Operating System:** macOS, Linux, or Windows
- **Python:** **Python 3.10 or 3.11** *(Recommended for pre-compiled MediaPipe and OpenCV binary wheel compatibility)*
- **Git**

### 2. Installation

Clone the repository and set up a virtual environment:

```bash
# Clone repository
git clone https://github.com/gaganmanku96/Finding-missing-person-using-AI.git
cd Finding-missing-person-using-AI

# Create virtual environment
python3.10 -m venv venv

# Activate virtual environment
# On macOS / Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Running the System

Open two separate terminal windows to run both portals in parallel:

### Terminal 1: Officer & Admin Portal
```bash
source venv/bin/activate
streamlit run Home.py
```
- **URL:** [http://localhost:8501](http://localhost:8501)
- **Default Username:** `Yash` *(or `yash`)*
- **Default Password:** `qwerty@123`

### Terminal 2: Public Citizen Sighting Portal
```bash
source venv/bin/activate
streamlit run mobile_app.py --server.port 8502
```
- **URL:** [http://localhost:8502](http://localhost:8502)
- Accessible to the public for reporting sightings with no credentials needed.

---

## Credentials & Role-Based Access Control

User accounts are stored with bcrypt password hashing in [`login_config.yml`](login_config.yml):

```yaml
credentials:
  usernames:
    Yash:
      name: Yash
      email: yash64236@gmail.com
      city: Faridabad
      area: Sector 10
      role: Admin
      password: '$2b$12$vvxYxjlAf55uox.AFy0vDe8qhBcrR4MiI2G2olEs2UI6YjaEGnXKG' # qwerty@123
```

| Role | Permissions |
|---|---|
| **Admin** | Register cases, view all department cases, trigger AI matching, edit/delete cases, export CSV data |
| **Officer** | Register cases, view and track own cases, generate missing person flyers |
| **Public** | Submit sightings via photo upload, live camera snapshot, or video clip |

To generate a new bcrypt hash for additional users:
```bash
python -c "import bcrypt; print(bcrypt.hashpw(b'your_password', bcrypt.gensalt()).decode())"
```

---

## Seeding Demo Data

The repository includes scripts to seed the database with sample missing cases and public sightings for testing:

### 1. Download Sample Images
```bash
# Downloads sample images into scripts/bulk_data/reported/ and publicly_seen/
# Uses DuckDuckGo with automatic fallback to Wikipedia / Wikimedia Commons API
python scripts/download_celebrity_images.py --dest both
```
*(You can also place your own images directly into `scripts/bulk_data/reported/` and `scripts/bulk_data/publicly_seen/`)*.

### 2. Extract Landmarks & Seed SQLite Database
```bash
python scripts/bulk_upload.py --officer Yash
```
This processes each image through MediaPipe, computes the 1,404-dimensional landmark vectors, generates demographic metadata, and stores records in `sqlite_database.db` and `resources/`.

---

## How AI Matching Works

1. **Facial Mesh Extraction:** MediaPipe extracts 468 three-dimensional points ($x_i, y_i, z_i$) per face, represented as a 1,404-dimensional vector:
   $$V = [x_1, y_1, z_1, \; x_2, y_2, z_2, \; \dots, \; x_{468}, y_{468}, z_{468}] \in \mathbb{R}^{1404}$$

2. **KNN Ball Tree Distance:** When matching is triggered, the model computes Euclidean distance between sighting vectors and open cases:
   $$D(Q, R) = \sqrt{\sum_{k=1}^{1404} (Q_k - R_k)^2}$$

3. **Confidence Scoring:** Distances are converted to a confidence percentage relative to the selected sensitivity threshold ($\tau$):
   $$\text{Confidence} = \max\left(0, \; \min\left(100, \; \left(1 - \frac{D(Q, R)}{\tau \times 1.15}\right) \times 100\right)\right)$$

Sightings meeting the threshold criteria are flagged as confirmed matches, updating case status to **Found** and displaying the side-by-side comparison.

---

## Optional: Email Alert Configuration

To automatically notify complainants via email when a case is resolved, export SMTP credentials before starting the application:

```bash
export SMTP_HOST="smtp.gmail.com"
export SMTP_PORT="587"
export SMTP_USER="your_email@gmail.com"
export SMTP_PASSWORD="your_app_password"
```

---

## Frequently Asked Questions

**Q: Can this system run fully offline?**  
Yes. Once the MediaPipe model weights (`face_landmarker.task`, ~3.6 MB) are downloaded on initial setup, all facial detection, feature extraction, database queries, and AI matching run 100% offline.

**Q: How do I re-run matching if cases are already marked as Found?**  
Navigate to `3_Match Cases` in the Admin portal. Expand **Demo Reset: Reset Cases to 'Not Found'** at the bottom and click the reset button. All records will reset to active search status.

**Q: How do I completely reset the database?**  
```bash
rm sqlite_database.db
python scripts/bulk_upload.py --officer Yash
```

---

## License

This project is licensed under the [MIT License](LICENSE).
