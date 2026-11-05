"""
PharmaStock AI - Medicine Stock & Expiry Tracker
================================================
A Streamlit web app for a retail pharmacy / medical store.

What it does
------------
* Loads stock from a CSV file (or built-in sample data).
* Flags EXPIRED, NEAR-EXPIRY (< 30 days) and LOW-STOCK items.
* Shows money figures in PKR (stock value, profit margin, money at risk).
* Lets you search, filter, edit stock and download alert / reorder lists.

How the file is organised
-------------------------
1. Settings          - constants you may want to change.
2. Security          - password check and safe CSV export.
3. Data logic        - pure functions (no Streamlit) that are unit-tested.
4. User interface    - the Streamlit screens.

Security model (see Docs/SECURITY.md)
-------------------------------------
* The app REFUSES to open without a password, unless it is started on your
  own laptop by START_PharmaStock.bat (which sets PHARMASTOCK_LOCAL=1).
* The password is never stored - only a salted PBKDF2 hash in Streamlit secrets.
* Downloaded CSVs are protected against "formula injection" in Excel.
* No data is saved on the server; it lives only in your browser session.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import io
import os
import time
from datetime import date

import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# 1. SETTINGS
# ---------------------------------------------------------------------------
APP_NAME = "PharmaStock AI"
NEAR_EXPIRY_DAYS = 30            # "near expiry" = fewer than 30 days left
MAX_ROWS = 50_000                # protects the app from huge files
MAX_LOGIN_ATTEMPTS = 5           # per browser session
LOCKOUT_SECONDS = 300            # 5-minute lock after too many wrong passwords

REQUIRED_COLUMNS = [
    "Medicine_Name", "Batch_No", "Stock_Qty", "Reorder_Level",
    "Expiry_Date", "Cost_Price", "Retail_Price",
]
OPTIONAL_COLUMNS = ["Category"]
TEXT_COLUMNS = ["Medicine_Name", "Batch_No", "Category"]
NUMBER_COLUMNS = ["Stock_Qty", "Reorder_Level", "Cost_Price", "Retail_Price"]

STATUS_EXPIRED = "Expired"
STATUS_NEAR = "Near Expiry"
STATUS_LOW = "Low Stock"
STATUS_OK = "OK"


# ---------------------------------------------------------------------------
# 2. SECURITY HELPERS
# ---------------------------------------------------------------------------
def hash_password(password: str, salt: bytes | None = None, iterations: int = 310_000) -> str:
    """Return a storable hash string: 'pbkdf2_sha256$iterations$salt$hash'."""
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return "pbkdf2_sha256${}${}${}".format(
        iterations,
        base64.b64encode(salt).decode(),
        base64.b64encode(digest).decode(),
    )


def verify_password(password: str, stored_hash: str) -> bool:
    """Check a typed password against a stored hash (timing-safe)."""
    try:
        algo, iterations, salt_b64, hash_b64 = stored_hash.split("$")
        if algo != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"),
            base64.b64decode(salt_b64), int(iterations),
        )
        return hmac.compare_digest(digest, base64.b64decode(hash_b64))
    except (ValueError, TypeError):
        return False


def make_csv_safe(df: pd.DataFrame) -> pd.DataFrame:
    """Stop Excel from running text that starts with = + - @ as a formula."""
    safe = df.copy()
    for col in safe.columns:
        if safe[col].dtype == object:
            safe[col] = safe[col].map(
                lambda v: "'" + v if isinstance(v, str) and v[:1] in ("=", "+", "-", "@", "\t", "\r") else v
            )
    return safe


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Turn a table into a safe CSV download (UTF-8 with BOM so Excel shows Urdu correctly)."""
    return make_csv_safe(df).to_csv(index=False).encode("utf-8-sig")


# ---------------------------------------------------------------------------
# 3. DATA LOGIC  (pure functions - tested in tests/test_app.py)
# ---------------------------------------------------------------------------
def sample_data(today: date | None = None) -> pd.DataFrame:
    """Realistic demo stock for a Pakistani medical store (dates relative to today)."""
    today = pd.Timestamp(today or date.today())
    rows = [
        ("Panadol 500mg Tab", "PN2401", 240, 100, 400, 2.10, 2.90, "Analgesic"),
        ("Augmentin 625mg Tab", "AG2311", 18, 30, 20, 38.0, 46.0, "Antibiotic"),
        ("Brufen 400mg Tab", "BR2402", 150, 80, 12, 4.20, 5.60, "Analgesic"),
        ("Risek 20mg Cap", "RK2309", 60, 50, 200, 14.5, 18.0, "GI"),
        ("Glucophage 500mg Tab", "GL2405", 25, 60, 300, 3.10, 4.00, "Diabetes"),
        ("Ventolin Inhaler", "VT2310", 9, 10, -5, 380.0, 450.0, "Respiratory"),
        ("Flagyl 400mg Tab", "FL2312", 300, 100, 25, 2.80, 3.70, "Antibiotic"),
        ("Concor 5mg Tab", "CC2404", 45, 40, 150, 16.0, 20.5, "Cardiac"),
        ("ORS Sachet", "OR2401", 500, 200, 90, 12.0, 16.0, "GI"),
        ("Insulin Mixtard 70/30", "IM2408", 6, 10, 45, 1450.0, 1650.0, "Diabetes"),
    ]
    df = pd.DataFrame(rows, columns=[
        "Medicine_Name", "Batch_No", "Stock_Qty", "Reorder_Level",
        "_days", "Cost_Price", "Retail_Price", "Category",
    ])
    df["Expiry_Date"] = (today + pd.to_timedelta(df.pop("_days"), unit="D")).dt.date
    return df[REQUIRED_COLUMNS + OPTIONAL_COLUMNS]


def validate_stock(raw: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """
    Check and clean an uploaded stock table.

    Returns (clean_table, messages). If a required column is missing the
    table is empty and the message explains which column. Rows with bad
    numbers or dates are dropped and reported - never silently changed.
    """
    messages: list[str] = []
    df = raw.copy()
    df.columns = [str(c).strip() for c in df.columns]

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return pd.DataFrame(columns=REQUIRED_COLUMNS + OPTIONAL_COLUMNS), [
            "Missing required column(s): " + ", ".join(missing)
        ]
    if len(df) > MAX_ROWS:
        messages.append(f"File has {len(df):,} rows; only the first {MAX_ROWS:,} were loaded.")
        df = df.head(MAX_ROWS)

    if "Category" not in df.columns:
        df["Category"] = "Uncategorised"
    df = df[REQUIRED_COLUMNS + OPTIONAL_COLUMNS]

    for col in TEXT_COLUMNS:
        df[col] = df[col].fillna("").astype(str).str.strip().str.slice(0, 120)
    df.loc[df["Category"] == "", "Category"] = "Uncategorised"

    for col in NUMBER_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["Expiry_Date"] = pd.to_datetime(df["Expiry_Date"], errors="coerce", dayfirst=False)

    bad = (
        df[NUMBER_COLUMNS].isna().any(axis=1)
        | df["Expiry_Date"].isna()
        | (df["Medicine_Name"] == "")
        | (df[NUMBER_COLUMNS] < 0).any(axis=1)
    )
    if bad.any():
        rows = ", ".join(str(i + 2) for i in df.index[bad][:10])  # +2 = Excel row number
        more = "" if bad.sum() <= 10 else f" (+{bad.sum() - 10} more)"
        messages.append(
            f"{int(bad.sum())} row(s) skipped because of a blank name, negative or "
            f"non-numeric value, or an unreadable date. Excel rows: {rows}{more}."
        )
    df = df[~bad].copy()
    df["Expiry_Date"] = df["Expiry_Date"].dt.date
    df[["Stock_Qty", "Reorder_Level"]] = df[["Stock_Qty", "Reorder_Level"]].round().astype(int)
    return df.reset_index(drop=True), messages


def add_status(df: pd.DataFrame, today: date | None = None) -> pd.DataFrame:
    """Add Days_Left, flags, a single Status label and money columns."""
    today = pd.Timestamp(today or date.today())
    out = df.copy()
    out["Days_Left"] = (pd.to_datetime(out["Expiry_Date"]) - today).dt.days
    out["Is_Expired"] = out["Days_Left"] < 0
    out["Is_Near_Expiry"] = (out["Days_Left"] >= 0) & (out["Days_Left"] < NEAR_EXPIRY_DAYS)
    out["Is_Low_Stock"] = out["Stock_Qty"] <= out["Reorder_Level"]

    def label(r) -> str:
        if r.Is_Expired:
            return STATUS_EXPIRED
        if r.Is_Near_Expiry:
            return STATUS_NEAR
        if r.Is_Low_Stock:
            return STATUS_LOW
        return STATUS_OK

    out["Status"] = out.apply(label, axis=1) if len(out) else pd.Series(dtype=str)
    out["Stock_Value_Cost"] = out["Stock_Qty"] * out["Cost_Price"]
    out["Stock_Value_Retail"] = out["Stock_Qty"] * out["Retail_Price"]
    out["Margin_%"] = ((out["Retail_Price"] - out["Cost_Price"]) / out["Retail_Price"].where(out["Retail_Price"] > 0) * 100).round(1)
    return out


def summary_metrics(df: pd.DataFrame) -> dict:
    """Headline numbers for the metric cards."""
    return {
        "items": int(len(df)),
        "value_cost": float(df["Stock_Value_Cost"].sum()),
        "value_retail": float(df["Stock_Value_Retail"].sum()),
        "expired_count": int(df["Is_Expired"].sum()),
        "expired_loss": float(df.loc[df["Is_Expired"], "Stock_Value_Cost"].sum()),
        "near_count": int(df["Is_Near_Expiry"].sum()),
        "near_value": float(df.loc[df["Is_Near_Expiry"], "Stock_Value_Cost"].sum()),
        "low_count": int(df["Is_Low_Stock"].sum()),
    }


def reorder_list(df: pd.DataFrame) -> pd.DataFrame:
    """Items at/below reorder level (and not expired) with a suggested order quantity.

    Suggested quantity tops stock up to twice the reorder level - a simple,
    explainable rule a pharmacist can override.
    """
    need = df[df["Is_Low_Stock"] & ~df["Is_Expired"]].copy()
    need["Suggested_Order_Qty"] = (2 * need["Reorder_Level"] - need["Stock_Qty"]).clip(lower=1)
    need["Estimated_Cost_PKR"] = need["Suggested_Order_Qty"] * need["Cost_Price"]
    cols = ["Medicine_Name", "Batch_No", "Category", "Stock_Qty", "Reorder_Level",
            "Suggested_Order_Qty", "Cost_Price", "Estimated_Cost_PKR"]
    return need[cols].sort_values("Medicine_Name").reset_index(drop=True)


def filter_stock(df: pd.DataFrame, search: str = "", categories: list[str] | None = None,
                 statuses: list[str] | None = None) -> pd.DataFrame:
    """Search by medicine name or batch, and filter by category / status."""
    out = df
    if search:
        s = search.strip().lower()
        out = out[out["Medicine_Name"].str.lower().str.contains(s, regex=False)
                  | out["Batch_No"].str.lower().str.contains(s, regex=False)]
    if categories:
        out = out[out["Category"].isin(categories)]
    if statuses:
        out = out[out["Status"].isin(statuses)]
    return out


def pkr(x: float) -> str:
    return f"Rs {x:,.0f}"


# ---------------------------------------------------------------------------
# 4. USER INTERFACE
# ---------------------------------------------------------------------------
def require_login() -> bool:
    """Password gate. Returns True when the user may see the app."""
    if os.environ.get("PHARMASTOCK_LOCAL") == "1":
        return True  # started from START_PharmaStock.bat on your own laptop

    try:
        stored = st.secrets.get("APP_PASSWORD_HASH", "")
    except Exception:  # no secrets file at all
        stored = ""
    if not stored:
        st.error("This app is locked: no password has been set. "
                 "Add APP_PASSWORD_HASH in the app's Secrets (see Docs/DEPLOY_GUIDE.md).")
        return False

    ss = st.session_state
    if ss.get("authenticated"):
        return True
    if ss.get("locked_until", 0) > time.time():
        st.error("Too many wrong passwords. Please wait 5 minutes and refresh.")
        return False

    st.title(f"🔒 {APP_NAME}")
    with st.form("login"):
        pwd = st.text_input("Password", type="password")
        ok = st.form_submit_button("Sign in")
    if ok:
        if verify_password(pwd, stored):
            ss.authenticated = True
            ss.failed = 0
            st.rerun()
        else:
            ss.failed = ss.get("failed", 0) + 1
            time.sleep(1)  # slows down guessing
            if ss.failed >= MAX_LOGIN_ATTEMPTS:
                ss.locked_until = time.time() + LOCKOUT_SECONDS
            st.error("Wrong password.")
    return False


def load_into_session(df: pd.DataFrame, source: str) -> None:
    st.session_state.stock = df
    st.session_state.source = source


def sidebar() -> tuple[str, list[str], list[str]]:
    sb = st.sidebar
    sb.header("📂 Your stock file")
    up = sb.file_uploader("Upload stock CSV", type=["csv"],
                          help="Use Data/my_stock_template.csv as the pattern.")
    if up is not None and st.session_state.get("upload_id") != up.file_id:
        try:
            raw = pd.read_csv(up, dtype=str, encoding_errors="replace")
            clean, msgs = validate_stock(raw)
            st.session_state.upload_msgs = msgs
            if len(clean):
                load_into_session(clean, up.name)
        except Exception:
            st.session_state.upload_msgs = ["Could not read this file. Please save it as CSV (Comma delimited) from Excel."]
        st.session_state.upload_id = up.file_id
    for m in st.session_state.get("upload_msgs", []):
        sb.warning(m)
    if sb.button("Use sample data"):
        load_into_session(sample_data(), "Sample data")
        st.session_state.upload_msgs = []
    sb.download_button("⬇️ Download blank template",
                       to_csv_bytes(sample_data().head(3)),
                       "my_stock_template.csv", "text/csv")

    sb.header("🔎 Search & filter")
    stock = add_status(st.session_state.stock)
    search = sb.text_input("Medicine name or batch")
    cats = sb.multiselect("Category", sorted(stock["Category"].unique()))
    stats = sb.multiselect("Status", [STATUS_EXPIRED, STATUS_NEAR, STATUS_LOW, STATUS_OK])
    sb.caption(f"Near-expiry = fewer than {NEAR_EXPIRY_DAYS} days left.")
    if os.environ.get("PHARMASTOCK_LOCAL") != "1" and st.session_state.get("authenticated"):
        if sb.button("Sign out"):
            st.session_state.clear()
            st.rerun()
    return search, cats, stats


def colour_status(val: str) -> str:
    return {
        STATUS_EXPIRED: "background-color:#fde2e1;color:#8a1c14",
        STATUS_NEAR: "background-color:#fff1d6;color:#7a4b00",
        STATUS_LOW: "background-color:#e3edff;color:#1d3f8a",
    }.get(val, "")


def main() -> None:
    st.set_page_config(page_title=APP_NAME, page_icon="💊", layout="wide")
    if not require_login():
        st.stop()

    if "stock" not in st.session_state:
        load_into_session(sample_data(), "Sample data")

    search, cats, stats = sidebar()
    stock = add_status(st.session_state.stock)
    view = filter_stock(stock, search, cats, stats)
    m = summary_metrics(stock)

    st.title(f"💊 {APP_NAME}")
    st.caption(f"Data: **{st.session_state.source}** · Today: {date.today():%d %b %Y} · "
               "Nothing is saved on the server - download your stock before closing.")

    c = st.columns(4)
    c[0].metric("Stock value (cost)", pkr(m["value_cost"]))
    c[0].caption(f"{m['items']} batches in stock")
    c[1].metric("Stock value (retail)", pkr(m["value_retail"]))
    c[1].caption(f"Profit potential {pkr(m['value_retail'] - m['value_cost'])}")
    c[2].metric("Expired - remove from shelf", m["expired_count"])
    c[2].caption(f":red[Loss {pkr(m['expired_loss'])}]" if m["expired_count"] else ":green[Nothing expired]")
    c[3].metric(f"Near expiry (<{NEAR_EXPIRY_DAYS} days)", m["near_count"])
    c[3].caption(f":orange[{pkr(m['near_value'])} at risk]" if m["near_count"] else ":green[Nothing near expiry]")

    show = ["Status", "Medicine_Name", "Batch_No", "Category", "Stock_Qty", "Reorder_Level",
            "Expiry_Date", "Days_Left", "Cost_Price", "Retail_Price", "Margin_%", "Stock_Value_Cost"]
    money = {
        "Cost_Price": st.column_config.NumberColumn("Cost (Rs)", format="%.2f"),
        "Retail_Price": st.column_config.NumberColumn("Retail (Rs)", format="%.2f"),
        "Margin_%": st.column_config.NumberColumn("Margin %", format="%.1f"),
        "Stock_Value_Cost": st.column_config.NumberColumn("Value at cost (Rs)", format="%.0f"),
        "Estimated_Cost_PKR": st.column_config.NumberColumn("Est. cost (Rs)", format="%.0f"),
        "Expiry_Date": st.column_config.DateColumn("Expiry", format="DD-MM-YYYY"),
    }
    t1, t2, t3, t4 = st.tabs(["🚨 Alerts", "📦 All stock (edit)", "🛒 Reorder list", "❓ Help"])

    with t1:
        alerts = view[view["Status"] != STATUS_OK].sort_values("Days_Left")
        if alerts.empty:
            st.success("No alerts. All stock is in date and above reorder level.")
        else:
            st.dataframe(alerts[show].style.map(colour_status, subset=["Status"]),
                         hide_index=True, use_container_width=True, column_config=money)
            st.download_button("⬇️ Download alerts (CSV)", to_csv_bytes(alerts[show]),
                               f"alerts_{date.today():%Y%m%d}.csv", "text/csv")

    with t2:
        st.write("Double-click a cell to edit. Add rows at the bottom. Click **Save changes** when done.")
        edited = st.data_editor(
            st.session_state.stock, num_rows="dynamic", hide_index=True, use_container_width=True,
            column_config={
                "Expiry_Date": st.column_config.DateColumn("Expiry_Date", format="DD-MM-YYYY"),
                "Stock_Qty": st.column_config.NumberColumn(min_value=0, step=1),
                "Reorder_Level": st.column_config.NumberColumn(min_value=0, step=1),
                "Cost_Price": st.column_config.NumberColumn(min_value=0.0, format="%.2f"),
                "Retail_Price": st.column_config.NumberColumn(min_value=0.0, format="%.2f"),
            }, key="editor",
        )
        col_a, col_b = st.columns(2)
        if col_a.button("💾 Save changes"):
            clean, msgs = validate_stock(edited.astype({"Expiry_Date": str}))
            for msg in msgs:
                st.warning(msg)
            load_into_session(clean, st.session_state.source + " (edited)")
            st.rerun()
        col_b.download_button("⬇️ Download full stock (CSV)", to_csv_bytes(st.session_state.stock),
                              f"stock_{date.today():%Y%m%d}.csv", "text/csv")

    with t3:
        ro = reorder_list(view)
        if ro.empty:
            st.success("Nothing to reorder right now.")
        else:
            st.metric("Estimated order cost", pkr(ro["Estimated_Cost_PKR"].sum()))
            st.dataframe(ro, hide_index=True, use_container_width=True, column_config=money)
            st.download_button("⬇️ Download purchase order (CSV)", to_csv_bytes(ro),
                               f"reorder_{date.today():%Y%m%d}.csv", "text/csv")

    with t4:
        st.markdown(f"""
**Status rules**
- **Expired** – expiry date has passed. Remove from shelf, return or destroy as per DRAP rules.
- **Near Expiry** – fewer than {NEAR_EXPIRY_DAYS} days left. Sell first (FEFO) or return to distributor.
- **Low Stock** – quantity is at or below the reorder level. See the Reorder list.

**CSV columns** – required: {", ".join(REQUIRED_COLUMNS)}. Optional: Category.
Dates as YYYY-MM-DD (e.g. 2027-03-31). Prices in PKR.

**Privacy** – do not upload patient names or prescriptions. This app is for stock only.
""")


if __name__ == "__main__":
    main()
