# 💊 PharmaStock AI — Medicine Stock & Expiry Tracker

A simple, secure web app for a retail pharmacy. Upload your stock list and instantly see
**expired**, **near-expiry (< 30 days)** and **low-stock** medicines, stock value in **PKR**,
and a ready-made **purchase order**.

![Dashboard](Screenshots/app_01_dashboard_alerts.png)

## Features
- CSV upload with automatic checking (bad rows are reported, never guessed)
- Colour-coded alerts: Expired · Near Expiry · Low Stock
- PKR cards: stock value at cost and retail, profit potential, money lost or at risk
- Search by medicine or batch; filter by category and status
- Edit stock inside the app; download alerts, reorder list and full stock as CSV
- Password login, safe CSV downloads, upload size limit (see `Docs/SECURITY.md`)

## Run on your laptop
Double-click **`START_PharmaStock.bat`**. The first run takes 2–5 minutes (needs internet).

## Put it online
Follow `Docs/DEPLOY_GUIDE.md` (free, about 15 minutes).

## Folder layout
| Item | What it is |
|---|---|
| `app.py` | The app |
| `START_PharmaStock.bat` | Double-click to run on your laptop |
| `SET_PASSWORD.bat` + `set_password.py` | Makes your online password code |
| `RUN_TESTS.bat` | Runs the automatic self-check |
| `requirements.txt` | List of tools the app needs |
| `.streamlit/` | App settings (security, look) |
| `tests/` | Automatic checks (8 tests) |
| `Data/` | Stock CSV files (template included) |
| `Screenshots/` | Pictures of the app |
| `Docs/` | Guides and project notes |
| `Archive/` | Old versions |

## CSV format
Required: `Medicine_Name, Batch_No, Stock_Qty, Reorder_Level, Expiry_Date, Cost_Price, Retail_Price`
Optional: `Category`. Dates as `YYYY-MM-DD`.

Built with Python, pandas and Streamlit.
