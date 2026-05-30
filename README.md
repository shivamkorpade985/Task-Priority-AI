# 🧠 Task Priority AI — Project Overview

Task Priority AI is a **production-grade intelligent task management system** that extracts tasks and deadlines from raw user text, automatically scores their priority using an online adaptive machine learning model, tracks completion/history, and displays a responsive, modern React dashboard.

---

## 🗺️ System Architecture

The following diagram illustrates how raw text input flows through the NLP parsing and machine learning engines, gets persisted to SQLite, and updates the React frontend:

```mermaid
graph TD
    A[User Raw Text Input] --> B[spaCy Dependency Parser]
    A --> C[Regex & dateparser Temporal Resolver]
    
    B -->|Extracted Task Names| D[Priority Engine]
    C -->|Extracted Deadlines| D
    
    D -->|1. Urgency Score| E[Adaptive ML Scorer]
    D -->|2. ML Importance Classifier| E
    D -->|3. ML Intent Classifier| E
    D -->|4. History Incompletion Ratio| E
    D -->|5. Keyword Context Boost| E
    
    E -->|Linear Regression / Fallback| F[Priority Score & Level]
    F -->|Insert / Update| G[(SQLite Database)]
    
    G -->|JSON REST API| H[Vite + React Frontend]
    H -->|User Feedback Adjustments| G
    H -->|Trigger Model Retraining| E
```

---

## 🛠️ Technology Stack

### Backend (`/project`)
- **Web Framework:** FastAPI (with Uvicorn standard server)
- **NLP & Parsing:** spaCy (`en_core_web_sm`), `dateparser` for natural language temporal extraction
- **Machine Learning:** `scikit-learn` (Linear Regression, SGD/TF-IDF Vectorization) and `numpy`
- **Database:** SQLite3 with context-managed connection pooling
- **Validation:** Pydantic (`pydantic==2.7.1`)

### Frontend (`/frontend`)
- **Build Tool:** Vite
- **UI Library:** React (v18.3.1)
- **Styling:** Tailwind CSS (v3)
- **Icons:** Lucide React
- **Data Visualization:** Recharts (v2.12.7)

---

## 🔬 Core Components & Pipelines

### 1. NLP Pipeline (`project/nlp/extractor.py`)
When you submit raw text (e.g., *"please schedule meeting tomorrow and send report in 3 days"*):
- **Segmentation:** Split text into separate task clauses (using delimiters like "and", "also", "plus").
- **Task Extraction:** Uses spaCy dependency parsing. It searches for the `ROOT` verb and follows its direct object (`dobj`) subtree to isolate the precise task action, falling back to noun chunks or raw text if necessary.
- **Deadline Resolution:** Employs regex matching for temporal expressions and passes them to `dateparser` to compute exact future `datetime` values relative to the current time.

### 2. Priority Scoring Engine (`project/core/priority_engine.py`)
A task's priority score is calculated using **five distinct features**:
1. **Urgency ($u$):** Deadline-based. Calculates remaining hours and maps them to a step-function threshold (e.g., $\le$ 24 hrs = 1.0, $\le$ 72 hrs = 0.7, etc.).
2. **Importance ($i$):** Text-based. Employs a pre-trained TF-IDF vectorizer and classifier (`importance_model.pkl`) to categorize importance into three tiers.
3. **Intent ($n$):** Action-based. Employs another TF-IDF classifier (`intent_model.pkl`) to classify the verb intent (e.g., `DO` = 1.0, `MEETING` = 0.7, `REPLY` = 0.5, `REVIEW` = 0.4).
4. **Context Score ($c$):** Checks the history of similar task names. Adds a boost for repeated delays and applies a penalty if the task was frequently ignored.
5. **History Score ($h$):** Represents the strict incompletion ratio of the specific task in historical logs.

### 3. Adaptive Learning Loop (`project/core/adaptive_model.py`)
Instead of a purely static formula, the system learns from user behavior:
- If no trained feedback model is present, it uses **Fallback Weights**: `[Urgency: 40%, Importance: 25%, Intent: 20%, Context: 15%, History: 0%]`.
- When a user corrects a priority score in the **Feedback Tab**, the features and target score are logged in the SQLite database.
- **Retraining Trigger:** Once **10 new feedback points** are registered, the server automatically fits a Scikit-Learn `LinearRegression` model and saves the weights to `adaptive_model.pkl`. Subsequent scoring is fully handled by this dynamically calibrated model!

---

## 🗄️ Database Schema (`project/database.py`)

The application is powered by an ACID-compliant SQLite database (`tasks.db`) stored under `project/data/`. The tables are structured as follows:

| Table | Columns | Purpose |
| :--- | :--- | :--- |
| **`tasks`** | `id` (Text PK), `task` (Text), `deadline` (Text), `time_str` (Text), `priority_score` (Real), `priority_level` (Text), `reason` (Text), `features` (JSON Text), `source` (Text), `done` (Boolean), `created_at` (Text), `updated_at` (Text) | Stores parsed and active tasks, custom scores, and status. |
| **`history`** | `id` (Integer PK), `task` (Text), `done` (Boolean), `ignored` (Boolean), `timestamp` (Text) | Tracks historically logged tasks to compute completion/abandon rates. |
| **`feedback`** | `id` (Integer PK), `features` (JSON Text), `score` (Real), `timestamp` (Text) | Logs training data supplied by users when rating task priorities. |
| **`analytics`** | `id` (Integer PK), `timestamp` (Text), `input_text` (Text), `tasks` (JSON Text), `features` (JSON Text), `output` (JSON Text) | Keeps historical records of all NLP requests for analytics charts. |

---

## 🎨 Frontend UI Breakdown

The frontend contains a sleek dark-mode design with 5 specialized tabs:
1. **💬 Chat Tab (`ChatPage.jsx`):** A conversational interface. Type raw command phrases to extract tasks, review parsed deadlines, and immediately queue them.
2. **📋 Dashboard Tab (`DashboardPage.jsx`):** Interactive task manager. Displays active tasks color-coded by priority (🔴 Critical, 🟠 High, 🟡 Medium, 🟢 Low) with filtering, deletion, and quick completion toggles.
3. **📊 Analytics Tab (`AnalyticsPage.jsx`):** Beautiful data dashboard built with Recharts. Visualizes:
   - Priority distribution over time.
   - Frequency of specific task types.
   - Feature influence breakdowns (e.g., showing if Urgency or Importance currently dominates scoring).
4. **🔄 Feedback Tab (`FeedbackPage.jsx`):** Interactive training playground. Rate the priority predictions of recently parsed tasks, allowing you to train the AI locally.
5. **⚙️ Admin Tab (`AdminPage.jsx`):** Server controls. Shows database size and row-counts, lets you clean up database records, and triggers migrations from deprecated JSON file storage to SQLite.

---

## 🔍 Codebase Deep Dive & Insights

During the analysis, I identified a minor codebase anomaly in the API routing layout that is good to be aware of:

> [!WARNING]
> **Duplicate Route Definition in `project/api/routes.py`**
> In lines 242–252 and lines 253–284, the route `@router.post("/admin/migrate")` is defined twice:
> 1. The first definition is standard and calls `migrate_from_json()`.
> 2. The second definition has the same name `migrate_from_json()` but contains unreachable code (after `except`) and is actually meant to be the **database statistics / health stats endpoint**. It imports `from database import get_db` and queries SQLite table counts.
> *Note: While it runs, the second route overrides the first route due to name collision in Python.*
