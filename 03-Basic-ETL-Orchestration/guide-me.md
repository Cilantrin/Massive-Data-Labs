# Laboratory 3 — Basic ETL Orchestration

> **USGS Earthquake Data + MongoDB + Docker Compose**

---

## What You Will Learn

| Topic | Description |
|-------|-------------|
| **Docker Compose** | How to deploy multiple services (MongoDB + Mongo Express) with a single file |
| **MongoDB** | What NoSQL databases are and why they matter for massive data |
| **Mongo Express** | How to visualize and explore your data through a web interface |
| **ETL Modules** | How to structure an ETL pipeline as separate, reusable Python modules |
| **Streaming ETL** | How data can be processed in micro-batches (day by day) instead of all at once |
| **Data Transformations** | Cleaning, classifying, enriching, and adding metadata to raw data |

---

## Architecture Overview

### High-Level ETL Flow

This diagram shows the overall pipeline from data source to visualization:

```mermaid
flowchart LR
  subgraph extract [Extract]
    API["USGS Earthquake API"]
  end
  subgraph transform [Transform]
    Clean["Clean + Enrich"]
  end
  subgraph load [Load]
    Mongo["MongoDB via Docker"]
  end
  subgraph view [Visualize]
    Express["Mongo Express UI"]
  end
  API -->|"Day-by-day batches"| Clean -->|"Cleaned docs"| Mongo --> Express
```

### Streaming Batch Processing

Each day of earthquake data goes through the complete ETL cycle before the next day starts. This is called **micro-batch streaming**:

```mermaid
sequenceDiagram
    participant Main as main.py
    participant E as extract.py
    participant T as transform.py
    participant L as load.py
    participant DB as MongoDB

    loop For each day in the date range
        Main->>E: extract_earthquakes(day_start, day_end)
        E->>E: Call USGS API
        E-->>Main: Raw GeoJSON data

        Main->>T: transform_earthquakes(raw_data)
        T->>T: Clean, classify, enrich
        T-->>Main: List of clean documents

        Main->>L: load_earthquakes(transformed_data)
        L->>DB: Upsert each document
        DB-->>L: Confirmation
        L-->>Main: Count of loaded docs
    end

    Main->>Main: Print summary
```

### Module Structure

```mermaid
flowchart TD
    MainPy["main.py<br/>Orchestrator"] --> ExtractPy["extract.py"]
    MainPy --> TransformPy["transform.py"]
    MainPy --> LoadPy["load.py"]

    ExtractPy -->|HTTP GET| USGS["USGS Earthquake API"]
    TransformPy -->|Classifies| Data["Magnitude, Depth, Significance"]
    LoadPy -->|pymongo| MongoDB["MongoDB Container"]
    MongoDB --> MongoExpress["Mongo Express Container"]
```

---

## Prerequisites

Before starting, make sure you have installed:

- [ ] **Python 3.10+** — [python.org](https://www.python.org/downloads/)
- [ ] **Docker Desktop** — [docker.com](https://www.docker.com/products/docker-desktop/)
- [ ] **A code editor** (VS Code recommended)
- [ ] **A terminal** (Command Prompt, PowerShell, or your OS terminal)

> **Important:** Docker Desktop must be **running** before you start the lab.

---

## Project Structure

```
3-Basic-ETL-Orchestration/
├── Scripts/
│   ├── docker-compose.yml   ← Deploys MongoDB + Mongo Express in Docker
│   ├── extract.py           ← Module: fetches earthquake data from USGS API
│   ├── transform.py         ← Module: cleans, classifies, and enriches data
│   ├── load.py              ← Module: stores data in MongoDB
│   ├── main.py              ← Orchestrator: runs the full pipeline
│   └── requirements.txt     ← Python dependencies
└── docs/
    ├── guide-me.md          ← You are here!
    └── homework.md          ← Your homework assignment
```

---

## Step 1 — Start MongoDB with Docker Compose

Open a terminal, navigate to the `Scripts/` folder, and run:

```bash
cd laboratories/3-Basic-ETL-Orchestration/Scripts
docker compose up -d
```

**What happens:**
- Docker downloads the MongoDB and Mongo Express images (first time only, ~700MB).
- Two containers start: one for the database, one for the web interface.
- The `-d` flag runs them in the background (detached mode).

**Verify the containers are running:**

```bash
docker compose ps
```

You should see both `mongodb_etl_lab` and `mongo_express_etl_lab` with status **"Up"**.

**Open Mongo Express in your browser:**

```
http://localhost:8081
```

| Field | Value |
|-------|-------|
| Username | `admin` |
| Password | `admin123` |

You should see an empty MongoDB instance. We'll fill it with earthquake data next!

---

## Step 2 — Set Up the Python Environment

Create a virtual environment and install dependencies:

```bash
# Create the virtual environment
python -m venv etl-venv

# Activate it
# On macOS/Linux:
source etl-venv/bin/activate
# On Windows:
etl-venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

This installs:
- **requests** — for making HTTP calls to the USGS API
- **pymongo** — the official MongoDB driver for Python

---

## Step 3 — Understand the ETL Modules

Before running the pipeline, let's understand what each file does. **Read the code comments carefully** — they explain not just *what* the code does, but *why*.

### `extract.py` — The **E** in ETL

- Connects to the [USGS Earthquake API](https://earthquake.usgs.gov/fdsnws/event/1/)
- Fetches earthquake data **one day at a time** (streaming simulation)
- Filters for earthquakes magnitude 2.0+ (ignores micro-tremors)
- Returns raw GeoJSON data

**Key concept:** The USGS API uses GeoJSON format — a standard for geographic data where each earthquake is a "Feature" with `properties` (metadata) and `geometry` (coordinates).

### `transform.py` — The **T** in ETL

Applies **7 transformations** to turn raw data into clean, useful documents:

| # | Transformation | Why It Matters |
|---|----------------|----------------|
| 1 | Epoch → datetime | Machines use epoch time; humans need readable dates |
| 2 | Magnitude classification | Categories (minor, moderate, major...) enable filtering and alerts |
| 3 | Coordinate extraction | Flattens nested GeoJSON into separate lat/lon/depth fields |
| 4 | Depth classification | Shallow quakes cause more damage — important for emergency response |
| 5 | Tsunami flag | Converts integer (0/1) to boolean — triggers coastal alerts |
| 6 | Significance category | USGS composite score → priority levels (low/medium/high/critical) |
| 7 | Metadata | Adds processing timestamp + data source for lineage tracking |

### `load.py` — The **L** in ETL

- Connects to MongoDB using the **pymongo** driver
- Uses **upsert** logic: insert new earthquakes, update existing ones
- This makes the pipeline **idempotent** — safe to run multiple times without duplicates

**Key concept:** Read the header comments in `load.py` carefully. They contain a mini-lesson on MongoDB's ecosystem (Express vs Atlas vs Compass) and why NoSQL databases matter for massive data management.

### `main.py` — The Orchestrator

- Imports the three modules and calls them in sequence
- Processes data **day by day** over the last 7 days
- Prints batch-by-batch progress and a final summary

---

## Step 4 — Run the ETL Pipeline

With Docker running and your virtual environment active:

```bash
python main.py
```

You will see output like this:

```
============================================================
   USGS EARTHQUAKE — Streaming ETL Pipeline
============================================================
   Date range : 2026-02-03 → 2026-02-10
   Batches    : 7 (one per day)
============================================================

──────────────────────────────────────────────────────────
   BATCH 1/7  |  2026-02-03
──────────────────────────────────────────────────────────
  [EXTRACT] Fetching earthquakes from 2026-02-03 to 2026-02-04...
  [EXTRACT] Successfully extracted 38 earthquakes
  [TRANSFORM] Transformed 38 earthquakes
  [LOAD] Connecting to MongoDB at localhost:27017...
  [LOAD] Connected to MongoDB successfully!
  [LOAD] Loaded 38 earthquakes into MongoDB
  [LOAD] Database: 'usgs_earthquakes_db' | Collection: 'earthquakes'
  [LOAD] Total documents in collection: 38

  [PIPELINE] Batch 1 done in 2.34s

  ... (more batches) ...

============================================================
   PIPELINE COMPLETE
============================================================
   Earthquakes extracted : 245
   Earthquakes loaded    : 245
   Batches processed     : 7
   Total time            : 18.52s
============================================================

   View your data in Mongo Express:
   http://localhost:8081
   User: admin  |  Password: admin123
============================================================
```

---

## Step 5 — Explore Your Data in Mongo Express

1. Open **http://localhost:8081** in your browser
2. Log in with: **admin** / **admin123**
3. Click on the database: **`usgs_earthquakes_db`**
4. Click on the collection: **`earthquakes`**
5. Browse the documents — each one is an earthquake you just loaded!

**Things to notice:**

- Each document has the clean, flat structure we defined in `transform.py`
- The `magnitude_class` field was **calculated** by our transformation — it doesn't come from the API
- The `depth_class` field categorizes depth into geological terms
- The `processed_at` field shows exactly when our pipeline processed each record
- The `source` field provides **data lineage** — we know where this data came from

**Try this:** Click on a document and compare it to what the raw API returns. You'll see how much cleaner and more useful our transformed data is.

---

## Step 6 — Clean Up

When you're done with the lab, stop the Docker containers:

```bash
docker compose down
```

To also **delete all data** (the MongoDB volume):

```bash
docker compose down -v
```

---

## Key Concepts Recap

### What is ETL?

| Phase | Purpose | Our Implementation |
|-------|---------|-------------------|
| **Extract** | Get raw data from a source | USGS Earthquake API (HTTP GET) |
| **Transform** | Clean, enrich, and structure the data | 7 transformations (classification, flattening, metadata) |
| **Load** | Store the data in a destination | MongoDB via pymongo (upsert) |

### Streaming vs Batch ETL

| | Batch ETL | Streaming ETL |
|---|-----------|---------------|
| **When** | Scheduled (daily, hourly) | Continuous / near real-time |
| **Data size** | Large chunks all at once | Small records or micro-batches |
| **Example** | Process all of yesterday's earthquakes at midnight | Process each earthquake as it's detected |
| **Our lab** | — | Simulated with day-by-day processing |

### MongoDB Ecosystem

| Tool | Type | Best For |
|------|------|----------|
| **Mongo Express** | Web app (in Docker) | Local development, learning |
| **MongoDB Compass** | Desktop app (installed) | Complex queries, schema analysis |
| **MongoDB Atlas** | Cloud service (managed) | Production, scaling, team collaboration |

### SQL vs MongoDB Terminology

| SQL (MySQL) | MongoDB | Example |
|-------------|---------|---------|
| Database | Database | `usgs_earthquakes_db` |
| Table | Collection | `earthquakes` |
| Row | Document | `{ "event_id": "us7000n7m0", ... }` |
| Column | Field | `magnitude`, `place`, `depth_km` |
| `CREATE TABLE` | Not needed | MongoDB creates collections automatically |
| `INSERT INTO` | `insert_one()` / `update_one()` | Our load module uses `update_one` with upsert |

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `Cannot connect to MongoDB` | Make sure Docker Desktop is running and containers are up: `docker compose ps` |
| `Mongo Express shows blank page` | Wait 30 seconds and refresh — it sometimes needs time to connect to MongoDB |
| `ModuleNotFoundError: pymongo` | Make sure your virtual environment is active and you ran `pip install -r requirements.txt` |
| `Port 27017 already in use` | Another MongoDB instance is running. Stop it, or change the port in `docker-compose.yml` |
| `USGS API returns 0 earthquakes` | The API filters by magnitude 2.0+. Some days may have fewer events. Try increasing `days_back` in `main.py` |
| `docker compose command not found` | Make sure Docker Desktop is installed and running. Try `docker-compose` (with hyphen) for older versions |
