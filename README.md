# Ziptto Night Owl Dashboard

Streamlit dashboard for the India AI Open Round 2 case: **Are late-night orders making or losing money?**

## Run locally
1. Install Python 3.10+.
2. In this folder run:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```
3. Dashboard opens in your browser. Data files are bundled in `data/`.

## Features
- City, date, night/day, post-launch and experiment filters
- Delivered order count, GMV, AOV, on-time rate and night share
- Weekly trend and city GMV
- Night/day contribution margin table and fixed night-store cost
- Experiment descriptive summary
- Filtered order table and CSV download

## Metric definitions
- Night = 00:00–03:59 IST
- Launch date = 28 September 2026
- Net revenue = 22% × (GMV − discount) + delivery fee
- Variable contribution = net revenue − hourly rider cost − ₹7 packaging
- Night store fixed cost = ₹2,300 per enabled store per night; reference window is 56 nights

## Submission checklist
- [ ] Push this project to a **public GitHub repository** created after the brief unlocks
- [ ] Deploy dashboard publicly (Streamlit Community Cloud, or another accepted host)
- [ ] Ensure dashboard opens without login
- [ ] Add final report PDF/Doc with 12 answers, data-quality audit, unit economics, experiment results and CFO recommendation
- [ ] Put repo, dashboard and report links into the submission form


## Publish to GitHub + Streamlit Community Cloud (manual account steps)

### A. Create a public GitHub repository
1. Sign in at https://github.com/new
2. Repository name: `zippto-night-owl`
3. Set visibility to **Public**.
4. Create the repository (do not add a README if uploading this project README).

### B. Upload project files
- Open the new repository, choose **Add file → Upload files**.
- Unzip `zippto_dashboard_project.zip` on your computer.
- Upload `app.py`, `requirements.txt`, `README.md`, and the entire `data/` folder.
- Commit the files to the main branch.
- Confirm `app.py` and `requirements.txt` appear in the repository root.

### C. Deploy on Streamlit Community Cloud
1. Visit https://share.streamlit.io/ and sign in with GitHub.
2. Click **Create app** / **Deploy an app**.
3. Select your repository `zippto-night-owl`, branch `main`, and main file path `app.py`.
4. Deploy. Wait for the build to finish.
5. Open the generated `https://....streamlit.app` link in an incognito/private window to check public access.
6. If deployment errors, open **Manage app → Logs** and fix the reported error.

### D. Final submission
Add these three links to your challenge submission:
- Public GitHub repository URL
- Public Streamlit dashboard URL
- Final CFO report URL/file (upload PDF or DOCX to the repo or an accepted host)

**Important:** I can prepare and troubleshoot files/code here, but I cannot sign in to your GitHub/Streamlit accounts or publish from your account in this chat. You need to perform the account-authorized upload/deploy steps yourself.
