# Put PharmaStock AI Online (Free) — about 15 minutes

You will use two free services: **GitHub** (stores the code) and **Streamlit Community Cloud**
(runs the app and gives you a web link). Claude cannot sign in or create accounts for you,
so the sign-in steps below are yours; everything else is already prepared.

## Step 1 — Run it once on your laptop (5 min)
Double-click `START_PharmaStock.bat`. When the app opens in your browser it works. Close the black window.

## Step 2 — Make your password code (1 min)
Double-click `SET_PASSWORD.bat`, type a strong password twice, and copy the line it prints:
`APP_PASSWORD_HASH = "pbkdf2_sha256$..."`. Keep this window open.

## Step 3 — GitHub (5 min)
1. Go to github.com and sign up or sign in. Turn on 2-step verification.
2. Click **+ → New repository**. Name: `pharmastock-ai`. Choose **Private**. Click **Create**.
3. Click **uploading an existing file**. From your `PharmaStock AI tracker` folder, drag in **only these**:
   `app.py`, `requirements.txt`, `README.md`, `.gitignore`, the `.streamlit` folder, the `tests` folder,
   `Screenshots` folder, `Docs` folder, and `Data/my_stock_template.csv`.
   **Do NOT drag** `.venv`, the `.bat` files, `Archive`, or any real stock file.
   (If `.streamlit` is hidden: File Explorer → View → tick "Hidden items".)
4. Click **Commit changes**.

## Step 4 — Streamlit Community Cloud (4 min)
1. Go to share.streamlit.io → **Continue with GitHub** → allow access.
2. **Create app → Deploy a public app from GitHub**: repository `pharmastock-ai`, branch `main`, file `app.py`.
3. **Advanced settings**: Python version **3.12**. In **Secrets**, paste the line from Step 2. Save.
4. Choose your web address (e.g. `pharmastock-yourname`) → **Deploy**.
5. Open the link, enter your password, and you're live. 🎉

Optional extra lock: in the app's **Settings → Sharing**, set "Who can view" to only the email
addresses you invite.

## Updating later
Edit or replace a file on GitHub (pencil icon or **Add file → Upload**). The app updates itself in about a minute.

## If something goes wrong
| You see | Fix |
|---|---|
| "This app is locked: no password has been set" | Secrets is missing the `APP_PASSWORD_HASH` line (Step 4.3). |
| "Wrong password" | Check Caps Lock, or repeat Step 2 and replace the Secrets line. |
| App sleeps after some days unused | Open the link and click "Wake up". This is normal on the free plan. |
