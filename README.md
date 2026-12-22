# Little Steps Studio

*Play, learn and grow together.*

A simple, screen-free activity finder for parents of children aged 0–6. Pick an age, location, time and category, and get an easy play idea using everyday household items. Save your favourites during a session.

## Run it locally

1. Open a terminal in the project folder (the PyCharm terminal works).
2. Install the requirements (first time only):

   ```
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Start the app:

   ```
   streamlit run app.py
   ```

   If `streamlit` isn't recognised, use:

   ```
   .venv\Scripts\python.exe -m streamlit run app.py
   ```

4. Open http://localhost:8501 in your browser. Press `Ctrl+C` in the terminal to stop.

## Deploy free on Streamlit Community Cloud

1. Create a free GitHub account and a new repository (public is simplest).
2. Upload/push `app.py`, `activities.py`, `assets/`, `requirements.txt`, `.streamlit/config.toml` and `README.md` (`.gitignore` keeps `.venv` out).
3. Go to https://share.streamlit.io, sign in with GitHub and click **Create app**.
4. Choose the repository, branch `main`, main file `app.py`, then **Deploy**.
5. Open the app URL on an Android phone in Chrome, tap the ⋮ menu and choose **Add to Home screen** (or **Install app**).

Free apps go to sleep when unused, so the first visit after a quiet spell can take a few seconds to wake.

## Project files

- `app.py` – the website (tabs, filters, favourites and printable sample)
- `assets/` – the storybook cartoon scenes for the website
- `activities.py` – the 195 activities (edit this to change or add activities)
- `.streamlit/config.toml` – the colour theme
- `requirements.txt` – needed packages

Favourites are kept only while the browser session is open; there is no database.
