# ap0f COPY

![ap0f COPY splash screen]([screenshot.png](https://github.com/ap0ff/WebCloner/blob/6740fa86cb26938849802727d4db96cce4e26ce5/Screenshot.png))

A terminal tool that clones a website's front-end. It downloads pages, CSS, JS, images, fonts and videos, then rewrites the links so the copy works offline.

> Front-end only. Backends, databases and logins can't be copied.

## Install

Requires Python 3.9+.

```bash
pip install -r requirements.txt
playwright install chromium   # optional, only needed for --js
```

## Usage

**Interactive** - paste the URL, then choose what you want (1-3):

```bash
python ap0f_copy.py
```

**Command line:**

```bash
python ap0f_copy.py https://example.com
python ap0f_copy.py https://example.com --mode 1
python ap0f_copy.py https://example.com --mode 3 --js --max-pages 50 -o ./my_copy
```

## Modes

| Mode | Name | Saves |
|------|------|-------|
| 1 | Images Only | Image files only (no HTML saved) |
| 2 | Main Files | HTML, CSS, JS and fonts (no images) |
| 3 | Everything | Images, code, fonts, videos and pages |

## Options

| Option | Description | Default |
|--------|-------------|---------|
| `url` | Site to copy (omit for interactive mode) | - |
| `-o`, `--out` | Output folder | `Webcopy_Out` next to the script |
| `--mode` | `1`, `2` or `3` | `3` |
| `--max-pages` | Page limit (1-500) | `30` |
| `--delay` | Seconds between requests | `0.1` |
| `--js` | Render pages with Chromium (Playwright) and auto-scroll | off |
| `--keep-scripts` | Keep `<script>` tags when using `--js` | off |
| `--show` | Show the browser window (with `--js`) | off |
| `--max-file-mb` | Skip files larger than this | `50` |

## Output

```text
Webcopy_Out/
└── example.com/
    ├── index.html
    ├── css/ js/ images/ ...
    └── _external/        # assets hosted on other domains (CDNs)
```

Open `index.html` in your browser.

## Notes

- Only pages on the same domain are crawled; external links stay as they are.
- With `--js`, scripts are removed from the saved pages unless you add `--keep-scripts`.
- Only copy sites you own or have permission to copy.

Made by **ap0f**
