# Student Expense Analyzer

A simple, interactive expense tracker built for students with Python and Streamlit. Log your day-to-day spending in rupees (₹), spot unusually high expenses automatically using statistics, and get a quick 30-day spending estimate—all in a clean dark-themed dashboard.

I built this to go beyond a plain expense table. Once you add a handful of entries, it turns raw spending data into clear charts and highlights outliers so it is easier to see where your money actually goes each month.

---

## What It Does

- **Quick expense logging:** Add expenses from the sidebar with a date, amount (₹), category, and short description.
- **8 student-friendly categories:** `Food`, `Rent`, `Tuition/Fees`, `Books`, `Transport`, `Entertainment`, `Utilities`, and `Other`.
- **Automatic outlier detection (IQR):** Flags unusually expensive entries using the Interquartile Range method (`Q3 + 1.5 × IQR`).
- **30-day spend forecast:** Calculates your average daily spend across the logged date range and projects the next 30 days.
- **Four visual tabs:**
  - **Bar Chart** — Total spending per category
  - **Trend Line** — Daily spending over time
  - **Pie Chart** — Category share alongside a numeric breakdown table
  - **Box Plot** — Distribution spread with the upper anomaly threshold marked
- **Expense history & cleanup:** View all logged items (latest first) and delete individual entries anytime.

---

## How It Works

Everything runs inside a single Streamlit app (`sea.py`). Entries are stored in memory inside `st.session_state` as a pandas DataFrame (synced as CSV text via `io.StringIO`). Once at least **5 expenses** are logged, the analytics engine calculates insights and unlocks the charts.

```mermaid
flowchart LR
    A["Sidebar Form (Date, Amount, Category, Description)"] --> B["Session State (DataFrame + CSV Buffer)"]
    B --> C{"5 or more entries?"}
    C -- "No" --> D["Show Expense History Table"]
    C -- "Yes" --> E["calculate_ds_insights()"]
    E --> F["KPI Metrics (Count, Avg Daily, 30-Day Forecast, Anomalies)"]
    E --> G["Matplotlib Dark Charts (Bar, Trend, Pie, Box Plot)"]
    B --> D
    D --> H["Delete Entry Action"]
    H --> B
```

### Behind the Numbers

The analytics step keeps the math transparent and easy to follow:

```mermaid
flowchart TD
    S["Logged Expenses (amounts & dates)"] --> Q["Compute Q1 (25th) and Q3 (75th) Percentiles"]
    Q --> IQR["IQR = Q3 - Q1"]
    IQR --> UB["Upper Bound = Q3 + 1.5 * IQR"]
    UB --> ANOM["Flag entries where amount > Upper Bound"]

    S --> DAYS["Date Span = max(1, max_date - min_date in days)"]
    DAYS --> AVG["Avg Daily Spend = Total / Date Span"]
    AVG --> FCST["30-Day Forecast = Avg Daily Spend * 30"]

    S --> CAT["Group by Category & Sum Amounts"]
```

### User Flow

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit UI
    participant State as Session State
    participant Engine as Pandas & NumPy
    participant Charts as Matplotlib

    User->>UI: Enter expense & click Submit
    UI->>State: Append row with UUID & sync CSV buffer
    UI->>UI: Trigger app rerun
    State->>Engine: Pass expenses DataFrame
    Engine-->>UI: Metrics, outliers & category totals (if 5+ rows)
    Engine->>Charts: Render dark-theme figures
    Charts-->>User: Display Bar, Trend, Pie & Box Plot tabs
```

---

## Project Structure

```text
Student-Expense-Analyser/
├── sea.py              # Main Streamlit app, analytics logic, and charts
├── requirements.txt    # Python dependencies
├── .gitignore          # Files ignored by Git
├── LICENSE             # MIT License
└── README.md           # Project overview and diagrams
```

---

## Getting Started

### Prerequisites

- Python 3.9 or higher (tested with Python 3.13)
- `pip`

### Installation & Run

1. **Clone the repository**

   ```bash
   git clone https://github.com/saisohandasi17-sys/Student-Expense-Analyser.git
   cd Student-Expense-Analyser
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app**

   ```bash
   python -m streamlit run sea.py
   ```

4. Open the local URL shown in your terminal (usually `http://localhost:8501`).

> **Tip:** Add at least **5 expenses** in the sidebar to unlock the Data Science Insights metrics and the four chart tabs.

---

## Tech Stack

- **[Streamlit](https://streamlit.io/)** — Web UI, sidebar forms, session state, and layout
- **[Pandas](https://pandas.pydata.org/)** — DataFrame storage, grouping, sorting, and CSV serialization
- **[NumPy](https://numpy.org/)** — Percentile and IQR calculations
- **[Matplotlib](https://matplotlib.org/)** — Custom dark-themed bar, line, pie, and box plot visuals

---

## Current Limitations & Ideas for Next Steps

- **Session-only storage:** Expenses are kept in Streamlit's `st.session_state`, so refreshing or closing the browser session resets the data. Saving to a local CSV file or SQLite database would make data persist across sessions.
- **CSV import/export:** Adding upload and download buttons would make it easy to back up or analyze existing statements.
- **Budget limits & alerts:** Setting a monthly budget per category could warn you before overspending.
- **Time-series smoothing:** Using a rolling average or simple regression model would sharpen the 30-day forecast once more historical data is available.
- **Filters & editing:** Filtering the history table by date range/category and editing existing entries inline.

---

## Note on Screenshot / Demo

Once you run the app locally and log 5+ sample expenses (for example across `Food`, `Rent`, `Books`, and `Transport`), you will see the metric summary cards at the top, the interactive chart tabs in the middle, and the full expense history with delete controls below.

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
