# WebCloner (ap0f COPY)

A beginner-friendly command-line tool that saves a local copy of a website's front end: pages and assets such as images, stylesheets, and scripts. It rewrites many links so saved pages can be opened offline.

It cannot copy server-side code, databases, accounts, or login sessions. Only copy websites you own or have permission to copy, and follow the site's terms and applicable laws.

## 1. Install Python

1. Download Python 3.9 or newer from [python.org/downloads](https://www.python.org/downloads/).
2. Run the installer. Check **Add python.exe to PATH**, then click **Install Now**.
3. Open a new PowerShell window and confirm Python is available:

   ```powershell
   py --version
   ```

   If `py` is unavailable, try `python --version` and use `python` in place of `py` below.

## 2. Download WebCloner

On the GitHub page, click **Code → Download ZIP** and extract the ZIP. Open the extracted `WebCloner` folder in File Explorer. Click its address bar, type `powershell`, and press Enter.

## 3. Install WebCloner's packages

Run these commands in the PowerShell window opened in the project folder:

```powershell
py -m venv .venv
\.venv\Scripts\python.exe -m pip install --upgrade pip
\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The virtual environment keeps WebCloner's packages separate from other Python projects. Calling its Python directly avoids changing PowerShell's script settings.

## 4. Run WebCloner

For the interactive version, run:

```powershell
\.venv\Scripts\python.exe ap0fCloner.py
```

Paste the website address (including `https://`) and choose a download mode:

1. **Images only** — saves images and related image files.
2. **Main files** — saves pages and the code and font assets used by them, without images.
3. **Everything** — saves pages and the assets the tool can find.

The output is saved under `Webcopy_Out` next to the script. Open the saved site's `index.html` in a browser when the run finishes.

## Run with a command

You can also provide the address and options directly:

```powershell
\.venv\Scripts\python.exe ap0fCloner.py https://example.com
\.venv\Scripts\python.exe ap0fCloner.py https://example.com --mode 1
\.venv\Scripts\python.exe ap0fCloner.py https://example.com --mode 3 --max-pages 50 -o .\my_copy
```

The tool follows pages on the same site up to 30 pages by default. To see all options, run:

```powershell
\.venv\Scripts\python.exe ap0fCloner.py --help
```

## Optional: pages that need JavaScript

Some sites build their content in the browser. To enable the optional browser mode, install Playwright and its Chromium browser:

```powershell
\.venv\Scripts\python.exe -m pip install -r requirements-js.txt
\.venv\Scripts\python.exe -m playwright install chromium
```

Then add `--js` to your command:

```powershell
\.venv\Scripts\python.exe ap0fCloner.py https://example.com --js
```

Browser mode may not capture every interactive feature. By default it removes script tags from saved rendered pages; use `--keep-scripts` if you want to retain them.

## Troubleshooting

- **`py` is not recognized:** install Python from python.org, reopen PowerShell, and try `python` instead.
- **`No module named requests` or `bs4`:** install packages with `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` from this folder.
- **JavaScript mode says Chromium is missing:** run `.\.venv\Scripts\python.exe -m playwright install chromium`.
- **A page or file could not be downloaded:** the site may block automated requests, require a login, or be temporarily unavailable. This tool does not sign in to sites.
- **The saved site looks different or has broken features:** offline copies cannot reproduce server behavior, and some scripts or external services need an internet connection.

## Project files

- `ap0fCloner.py` — WebCloner command-line app
- `requirements.txt` — packages needed for standard mode
- `requirements-js.txt` — optional Playwright package for browser mode
- `Screenshot.png` — project screenshot
