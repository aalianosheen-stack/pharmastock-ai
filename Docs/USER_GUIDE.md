# PharmaStock AI — Daily User Guide

## Every morning (2 minutes)
1. Open the app (double-click `START_PharmaStock.bat`, or open your online link).
2. Click **Upload** in the left panel and choose your stock CSV from the `Data` folder.
3. Read the 4 cards at the top:
   - **Stock value (cost / retail)**: how much your shelf stock is worth.
   - **Expired**: take these off the shelf today.
   - **Near expiry**: sell these first (FEFO) or return them to the distributor.
4. Open the **🚨 Alerts** tab and act on each red, orange or blue row.
5. Open the **🛒 Reorder list** tab → **Download purchase order** → send it to your distributor.

## Updating stock
- **All stock (edit)** tab → double-click a cell → type → **💾 Save changes**.
- Then click **Download full stock** and save it in `Data` (replacing the old file).
  The app does **not** keep your data after you close it. This is deliberate, for privacy.

## Filling the template in Excel
1. Open `Data/my_stock_template.csv` in Excel and replace the sample rows with your medicines.
2. Dates: type them as `2027-03-31` (year-month-day).
3. **File → Save As → CSV (Comma delimited)**.

## Colours
| Colour | Meaning | Action |
|---|---|---|
| Red – Expired | Past expiry date | Remove; return or destroy as per DRAP rules |
| Orange – Near Expiry | Fewer than 30 days left | Sell first or return |
| Blue – Low Stock | Qty at or below reorder level | Order (see Reorder list) |

**Suggested order quantity** = (2 × reorder level) − current stock. Change it as needed.

## Don't
- Don't upload patient names, CNICs or prescriptions. This app is for stock only.
- Don't share your password on WhatsApp or by email.
