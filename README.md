# 🍫 Global Chocolate Revenue Performance Dashboard

A focused, decision-support Streamlit dashboard that helps chocolate brands,
retailers, and sales strategists understand what drives revenue across sales
channels, product types, brand-country combinations, and payment methods.

---

## Dashboard Structure

The dashboard has **6 pages**, each with its own filters:

| Page | Purpose | Filters Available |
|------|---------|-------------------|
| **Executive Overview** | High-level KPIs and top-segment summary | Date, Country, Brand, Product Type, Sales Channel, Payment Method |
| **Sales Channel Performance** | Which channels drive revenue and volume | Date, Country, Brand, Product Type, Payment Method |
| **Product Type Performance** | Which products generate demand and revenue | Date, Country, Brand, Sales Channel, Payment Method |
| **Product-Channel Alignment** | Which product-channel pairs perform best | Date, Country, Brand, Payment Method |
| **Brand & Country Performance** | Geographic brand leadership | Date, Country, Brand, Product Type, Sales Channel |
| **Payment Method Analysis** | Payment behaviour by country | Date, Country, Brand, Product Type, Sales Channel |

> **Note:** Filters are page-specific. Each page only shows filters
> relevant to that analysis. No global sidebar filter is used.

### Removed from the original version
- Recommendations and Business Insights page
- Price vs Units Sold Analysis page
- Time-Based Revenue Trends page
- Global sidebar filter panel

---

## Dataset Requirements

The app expects a CSV file named `chocolate_sales_2025_dataset.csv`
placed in the same folder as `app.py`.

**Required columns (exact names):**

| Column | Type | Description |
|--------|------|-------------|
| `Sale_ID` | integer | Unique transaction ID |
| `Date` | date string | Transaction date (YYYY-MM-DD) |
| `Brand` | string | Chocolate brand |
| `Product_Type` | string | Type of product |
| `Country` | string | Country of sale |
| `Sales_Channel` | string | Distribution channel |
| `Payment_Method` | string | Payment method used |
| `Price_USD` | float | Unit price in USD |
| `Units_Sold` | integer | Number of units sold |
| `Revenue_USD` | float | Total revenue in USD |

If any column is missing, the app will show an error and stop.

---

## Folder Structure

```
choc_dashboard/
├── app.py                        # Main Streamlit application
├── requirements.txt              # Python dependencies
├── chocolate_sales_2025_dataset.csv  # Default dataset
├── .gitignore
├── README.md
└── .streamlit/
    └── config.toml               # Theme and server settings
```

---

## Local Setup

### 1. Clone or download the project

```bash
git clone https://github.com/your-username/choc-dashboard.git
cd choc-dashboard
```

### 2. Create and activate a virtual environment

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Place the dataset

Copy `chocolate_sales_2025_dataset.csv` into the same folder as `app.py`.

### 5. Run the app

```bash
streamlit run app.py
```

The dashboard opens at `http://localhost:8501`.

---

## Uploading or Replacing the Dataset

The sidebar has a **"Upload CSV dataset"** file uploader.
Upload any CSV that has the 10 required columns.
The app validates the columns on upload and falls back to the default
CSV if validation fails.

To permanently replace the data, overwrite `chocolate_sales_2025_dataset.csv`
with your new file and click **"Refresh Data"** in the sidebar.

---

## Deployment: Streamlit Community Cloud (Recommended)

1. Push your project to a **public GitHub repository**.
   The repository must include:
   - `app.py`
   - `requirements.txt`
   - `chocolate_sales_2025_dataset.csv`
   - `.streamlit/config.toml` (optional but recommended)

2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.

3. Click **"New app"** → select your repository → set:
   - **Branch:** `main`
   - **Main file path:** `app.py`

4. Click **Deploy**.

5. After deployment, test all tabs and filters in the live URL.

---

## Alternative Deployment: Render or Railway

### Render

1. Create a new **Web Service** on [render.com](https://render.com).
2. Connect your GitHub repository.
3. Set:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `streamlit run app.py --server.port $PORT --server.headless true`
4. Deploy.

### Railway

1. Create a new project on [railway.app](https://railway.app).
2. Connect your GitHub repository.
3. Add environment variable: `PORT=8501`
4. Set start command: `streamlit run app.py --server.port $PORT --server.headless true`
5. Deploy.

---

## Troubleshooting

### Missing CSV
**Error:** `Default dataset not found`
**Fix:** Place `chocolate_sales_2025_dataset.csv` in the same folder as `app.py`,
or upload it via the sidebar uploader.

### Wrong column names
**Error:** `Dataset is missing required columns: [...]`
**Fix:** Check your CSV column headers match exactly (case-sensitive):
`Sale_ID`, `Date`, `Brand`, `Product_Type`, `Country`, `Sales_Channel`,
`Payment_Method`, `Price_USD`, `Units_Sold`, `Revenue_USD`.

### Date parsing errors
**Warning:** `N rows had unparseable dates and were removed`
**Fix:** Ensure the `Date` column is in `YYYY-MM-DD` format.
The app removes rows it cannot parse rather than crashing.

### Package installation errors
```bash
pip install --upgrade pip
pip install -r requirements.txt
```
If conflicts occur, recreate the virtual environment:
```bash
deactivate
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Streamlit DuplicateElementId errors
Every Plotly chart in this app uses a unique `key=` argument.
If you add new charts, assign a unique string key:
```python
st.plotly_chart(fig, use_container_width=True, key="my_unique_key")
```

### Filters showing no data
If a page shows "No data matches the selected filters", broaden
the date range or clear one or more multiselect filters
(leave them empty to include all values).

---

## Live Data Integration (Future)

The current version uses a static CSV. To connect a live data source:

**Google Sheets:**
```python
import gspread
from oauth2client.service_account import ServiceAccountCredentials
# Authenticate with a service account JSON key, then read the sheet as a DataFrame.
```

**Supabase:**
```python
from supabase import create_client
client = create_client(SUPABASE_URL, SUPABASE_KEY)
data = client.table("chocolate_sales").select("*").execute()
df = pd.DataFrame(data.data)
```

Replace the `load_csv()` call in `sidebar_dataset()` with your live query,
and wrap it in `@st.cache_data(ttl=60)` to refresh every 60 seconds.

---

*University of Southeastern Philippines · College of Information and Computing*
*CSDS 327 — Data Visualization · May 2026*