# Security — What Protects PharmaStock AI

No website can promise "un-hackable". These are the standard protections a professional
developer adds, and they were **tested** before handover (see Testing below).

| Risk | Protection in this app |
|---|---|
| A stranger opens your online link | Password login is required. The app **refuses to open online** if no password is set. |
| Someone guesses your password | 5 wrong tries = 5-minute lock, plus a 1-second delay on every wrong try. |
| Your password leaks from the code | The password is never written anywhere. Only a scrambled code (salted PBKDF2-SHA256 hash, 310,000 rounds) is stored, in Streamlit's private "Secrets", not in GitHub. |
| A harmful file is uploaded | Only `.csv`, max 5 MB, max 50,000 rows. Every value is checked; text is cut to 120 characters. |
| "Excel formula" attack in a downloaded CSV | Cells starting with `= + - @` are made harmless before download. |
| Shop data stolen from the server | Nothing is saved on the server. Data lives only in your open browser tab. |
| Real data uploaded to GitHub by mistake | `.gitignore` blocks `Data/`, `Archive/`, `.venv` and secrets files. Use a **Private** GitHub repo. |
| Others on your Wi-Fi open your laptop copy | The local version listens only on `127.0.0.1` (your own laptop). |
| Technical error details shown to visitors | Turned off (`showErrorDetails = false`); developer menus hidden. |
| Outdated or unsafe libraries | Exact versions pinned in `requirements.txt`. Update them every 3 months (ask Claude). |

## Your 5 security habits
1. Password: 12+ characters, used **only** for this app.
2. Turn on 2-step verification on GitHub and on your email.
3. Keep the GitHub repo **Private**.
4. Never upload patient data.
5. If you think the password leaked: run `SET_PASSWORD.bat`, paste the new line into Secrets. The old password stops working immediately.

## Testing done (06 Nov 2026)
- 8 automatic tests passed (`RUN_TESTS.bat`): status rules, the 30-day edge case, bad-row handling,
  PKR totals, reorder quantities, search safety, password hashing, CSV formula blocking.
- Browser tests passed: data hidden before login; wrong password rejected; correct password accepted;
  app locked when no password is configured; bad upload rows reported; 0 page errors.
