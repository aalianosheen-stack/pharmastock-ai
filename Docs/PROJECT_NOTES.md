# PharmaStock AI — Project Notes
_Read this first next time instead of repeating the history._

## Status (06 Nov 2026) — Stage 1 complete: app built, tested, ready to go live
- Folder: Desktop\sirhasham sarwar\PharmaStock AI tracker
- Built from scratch (the folder was empty): app, launchers, template, tests, docs, screenshots.
- 8/8 automatic tests and all browser and security checks passed.
- Libraries: Python 3.12, streamlit 1.66.1, pandas 2.3.3.

## Rules for this project
- Near-expiry = fewer than 30 days. Low stock = Stock_Qty ≤ Reorder_Level.
- Never delete; move only. Don't touch app.py, .bat files or .venv while organising.
- No duplicate files or folders. No patient data in this app.

## Next steps
1. Owner: follow Docs/DEPLOY_GUIDE.md to go live (needs her own GitHub + Streamlit sign-in).
2. Owner: free up disk space on the laptop (the first run needs about 500 MB).
3. Owner: delete the unused empty folder `sirhasham sarwar\SaaS_Projects` (made earlier by mistake;
   holds only 4 small notes and is not needed).
4. Ideas for stage 2: save data to a private database, a distributor-wise purchase order, WhatsApp expiry alerts.
