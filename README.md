# WebCloner (ap0f COPY)

WebCloner saves a local copy of a website's front end. It cannot copy server code, accounts, or login sessions. Only copy websites you own or have permission to copy.

## Run it on Windows

1. Install Python from [python.org/downloads](https://www.python.org/downloads/). During setup, check **Add python.exe to PATH**.
2. On GitHub, click **Code → Download ZIP**. Extract the ZIP.
3. Open the `WebCloner` folder and double-click **`run.bat`**. The first launch needs an internet connection to install the required packages.
4. Paste a website address when asked, then choose what to save:
   - `1` — images
   - `2` — pages, styles, scripts, and fonts
   - `3` — everything available
5. When it finishes, open the `Webcopy_Out` folder and open the saved site's `index.html` in your browser.

You do not need to type commands or install packages yourself. If Windows asks which app to use for `.bat` files, choose **Windows Command Processor**.

## Optional: JavaScript-heavy websites

Most sites can be tried with the normal launcher first. For pages that need a browser to render, open PowerShell in this folder and run:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-js.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

Then run this command with the site's address:

```powershell
.\.venv\Scripts\python.exe ap0fCloner.py https://example.com --js
```

Offline copies may look different, and interactive features may not work.

## If it does not start

- Make sure Python is installed and **Add python.exe to PATH** was checked.
- Reopen `run.bat` while connected to the internet so it can install its packages.
- If it still fails, open `run.bat` again and read the message in the black window.
