global SPEED
import argparse
import hashlib
import math
import os
import random
import re
import shutil
import sys
import time
from collections import deque
from urllib.parse import unquote, urldefrag, urljoin, urlparse
import requests
from bs4 import BeautifulSoup
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass
if os.name == 'nt':
    os.system('')
COLOR = sys.stdout.isatty()
SPEED = 1.0
BOX_W = 66
BG = (0, 0, 0)
HI = (245, 245, 245)
MID = (160, 160, 160)
LO = (70, 70, 70)
MUTED = (125, 125, 125)
TEXT = (215, 215, 215)
GOOD = (235, 235, 235)
BAD = (255, 90, 90)
THREAD = (205, 205, 205)
# Characters used by the splash-screen wipe animation.
SCRIBBLE = tuple('\\/|_-+=*.:')
ANSI = re.compile('\\033\\[[0-9;?]*[A-Za-z]')
PAGE_EXT = {'', '.jsp', '.htm', '.php', '.aspx', '.asp', '.html'}
IMG_EXT = {'.ico', '.avif', '.bmp', '.svg', '.webp', '.png', '.jpeg', '.jpg', '.gif'}
FONT_EXT = {'.woff2', '.otf', '.woff', '.eot', '.ttf'}
VIDEO_EXT = {'.m4a', '.ogg', '.webm', '.wav', '.mov', '.mp4', '.mp3'}
SKIP_PREFIX = ('mailto:', 'tel:', 'javascript:', 'data:', 'blob:', '#', 'about:')
SKIP_REL = {'preconnect', 'canonical', 'dns-prefetch', 'alternate', 'prefetch'}
CSS_URL = re.compile('url\\(\\s*([\'\"]?)(.*?)\\1\\s*\\)', re.I)
CSS_IMPORT = re.compile('@import\\s+([\'\"])(.*?)\\1', re.I)
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'}
MODES = {1: ('Images Only', 'fast, image files only'), 2: ('Main Files', 'HTML + CSS + JS + fonts, no images'), 3: ('Everything', 'images, code, fonts, videos')}
TITLE = 'ap0f COPY'
AUTHOR = 'ap0f'
FONT = {
    'A': [' ███ ', '█   █', '█████', '█   █', '█   █'],
    'P': ['████ ', '█   █', '████ ', '█    ', '█    '],
    '0': [' ███ ', '█  ██', '█ █ █', '██  █', ' ███ '],
    'F': ['█████', '█    ', '████ ', '█    ', '█    '],
    'C': [' ███ ', '█   █', '█    ', '█   █', ' ███ '],
    'O': [' ███ ', '█   █', '█   █', '█   █', ' ███ '],
    'Y': ['█   █', ' █ █ ', '  █  ', '  █  ', '  █  '],
    'I': ['█████', '  █  ', '  █  ', '  █  ', '█████'],
    ' ': ['   ', '   ', '   ', '   ', '   '],
}
def script_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))
def default_out_dir():
    return os.path.join(script_dir(), 'Webcopy_Out')
def safe_target_name(url):
    p = urlparse(url)
    host = (p.netloc or 'site').replace(':', '_')
    slug = re.sub(r'[^A-Za-z0-9._-]+', '_', unquote(p.path).strip('/')).strip('_')
    return f'{host}_{slug}' if slug else host
def fg(c):
    return '\033[38;2;%d;%d;%dm' % c if COLOR else ''
def paint(text, c, bold=False):
    if not COLOR:
        return text
    else:
        return ('\033[1m' if bold else '') + fg(c) + text + '\033[22;39m'
def mix(a, b, t):
    return tuple((int(a[i] + (b[i] - a[i]) * t) for i in range(3)))
def gradient(text, a, b, bold=False):
    n = max(len(text) - 1, 1)
    return ''.join((paint(ch, mix(a, b, i / n), bold) for i, ch in enumerate(text)))
def vlen(s):
    return len(ANSI.sub('', s))
def write(s):
    sys.stdout.write(s)
    sys.stdout.flush()
def nap(s):
    if SPEED > 0:
        time.sleep(s * SPEED)
def margin():
    cols = shutil.get_terminal_size((100, 30)).columns
    return ' ' * max(0, (cols - BOX_W) // 2)
def out(s=''):
    write(margin() + s + '\n')
def center(s):
    return ' ' * max((BOX_W - vlen(s)) // 2, 0) + s
def fit(s, n):
    return s if len(s) <= n else '…' + s[-(n - 1):]
def setup():
    if COLOR:
        write('\033[48;2;%d;%d;%dm\033[2J\033[H' % BG)
def restore():
    if COLOR:
        write('\033[0m\033[?25h')
def box(rows, title=''):
    inner = BOX_W - 2
    def edge(s):
        return paint(s, MID)
    if title:
        t = ' ' + title + ' '
        top = edge('╭─') + paint(t, HI, True) + edge('─' * (inner - 1 - len(t)) + '╮')
    else:
        top = edge('╭' + '─' * inner + '╮')
    out(top)
    for r in rows:
        out(edge('│') + ' ' + r + ' ' * max(inner - 2 - vlen(r), 0) + ' ' + edge('│'))
    out(edge('╰' + '─' * inner + '╯'))
def banner_rows(text):
    rows = ['', '', '', '', '']
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[' '])
        if len(glyph) != 5:
            glyph = FONT[' ']
        for i, part in enumerate(glyph):
            rows[i] += part + '  '
    return rows
def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)
def dim(c, b):
    return mix(BG, c, max(0.0, min(1.0, b)))
def at(y, x, text):
    return '\033[%d;%dH%s' % (y, max(x, 1), text)
def line_cells(x1, y1, x2, y2):
    """Bresenham line -> list of (y, x, char) using thin line glyphs."""
    cells = []
    dx, dy = (abs(x2 - x1), abs(y2 - y1))
    sx = 1 if x1 < x2 else (-1)
    sy = 1 if y1 < y2 else (-1)
    err = dx - dy
    x, y = (x1, y1)
    steps = 0
    while steps < 400:
        steps += 1
        if dy == 0:
            ch = '─'
        else:
            if dx == 0:
                ch = '│'
            else:
                if dx > dy * 2:
                    ch = '─'
                else:
                    if dy > dx * 2:
                        ch = '│'
                    else:
                        ch = '╲' if sx * sy > 0 else '╱'
        cells.append((y, x, ch))
        if x == x2 and y == y2:
                break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy
    return cells
class Scene:
    TAG = 'W E B S I T E   F R O N T - E N D   C L O N E R'
    ORN = '──────────  ·  ──────────'
    LABEL = 'C R A F T E D   B Y'
    NAMES = 'ap0f'
    RULE = 46
    BAR = 46
    HEIGHT = 19
    def __init__(self):
        self.cols, self.rows = shutil.get_terminal_size((100, 30))
        self.lines = banner_rows(TITLE)
        self.w = max((len(r) for r in self.lines))
        self.top = max((self.rows - self.HEIGHT) // 2, 1)
        self.bx = max((self.cols - self.w) // 2, 0) + 1
        self.f = 0
        self.state = dict(rule=0.0, ban=0.0, wipe=0.0, sub=0.0, cred=0.0, bar=0.0, prog=0.0, status='', threads=0.0, master=1.0)
        self.segs = []
        self._build_threads()
    def _inside(self, y, x):
        return self.top - 2 <= y <= self.top + self.HEIGHT + 1 and self.bx - 8 <= x <= self.bx + self.w + 8
    def _build_threads(self):
        for _ in range(46):
            x1 = random.randint(1, max(self.cols - 1, 2))
            y1 = random.randint(1, max(self.rows, 2))
            ang = random.uniform(0, math.tau)
            ln = random.randint(14, 60)
            x2 = int(x1 + math.cos(ang) * ln)
            y2 = int(y1 + math.sin(ang) * ln * 0.5)
            x2 = max(1, min(self.cols - 1, x2))
            y2 = max(1, min(self.rows, y2))
            base = random.uniform(0.18, 0.55)
            ph = random.uniform(0, math.tau)
            cells = [(y, x, ch) for y, x, ch in line_cells(x1, y1, x2, y2) if 1 <= y <= self.rows and (not self._inside(y, x))]
            if cells:
                self.segs.append((cells, base, ph))
    def cx(self, n):
        return max((self.cols - n) // 2, 0) + 1
    def draw(self, sweep=None, **kw):
        self.state.update(kw)
        st = self.state
        m = st['master']
        buf = []
        if st['threads'] > 0:
            total = len(self.segs)
            for si, (cells, base, ph) in enumerate(self.segs):
                frac = max(0.0, min(1.0, st['threads'] * total - si))
                if frac <= 0:
                    continue
                else:
                    shown = int(len(cells) * frac)
                    b = base * (0.65 + 0.35 * math.sin(self.f * 0.08 + ph)) * m
                    col = dim(THREAD, b)
                    for y, x, ch in cells[:shown]:
                        buf.append(at(y, x, paint(ch, col)))
        if st['rule'] > 0:
            half = int(self.RULE / 2 * st['rule'])
            seg = ''.join((paint('─', dim(mix(HI, LO, abs(k) / (self.RULE / 2)), m)) for k in range(-half, half + 1)))
            buf.append(at(self.top, self.cols // 2 - half + 1, seg))
        if st['ban'] > 0:
            b = st['ban'] * m
            edge = st['wipe'] * (self.w + 8)
            for i, row in enumerate(self.lines):
                parts = []
                for j, ch in enumerate(row):
                    if ch == ' ':
                        parts.append(' ')
                    else:
                        if j > edge:
                            if j <= edge + 7 and st['wipe'] < 1:
                                sc = random.choice(SCRIBBLE)
                                parts.append(paint(sc, dim(MID, b * random.uniform(0.3, 0.8))))
                            else:
                                parts.append(' ')
                            continue
                        else:
                            c = mix(mix(HI, MID, j / self.w), LO, i / 4 * 0.6)
                            c = mix(c, (255, 255, 255), max(0.0, 1 - (edge - j) / 7) * 0.9)
                            if sweep is not None:
                                k = max(0.0, 1 - abs(j + i * 2 - sweep) / 9)
                                c = mix(c, (255, 255, 255), k * 0.9)
                            parts.append(paint(ch, dim(c, b)))
                buf.append(at(self.top + 2 + i, self.bx, ''.join(parts)))
            for r in [0, 1]:
                row = self.lines[4 - r]
                parts = []
                for j, ch in enumerate(row):
                    c = mix(MID, LO, j / self.w)
                    parts.append(' ' if ch == ' ' or j > edge else paint(ch, dim(c, b * (0.2 - 0.1 * r))))
                buf.append(at(self.top + 7 + r, self.bx, ''.join(parts)))
        if st['sub'] > 0:
            b = st['sub'] * m
            n = len(self.TAG) - 1
            tag = ''.join((paint(ch, dim(mix(MUTED, HI, i / n), b)) for i, ch in enumerate(self.TAG)))
            buf.append(at(self.top + 10, self.cx(len(self.TAG)), tag))
            buf.append(at(self.top + 11, self.cx(len(self.ORN)), paint(self.ORN, dim(MID, b))))
        if st['cred'] > 0:
            c = st['cred']
            lb = min(1.0, c * 3) * m
            buf.append(at(self.top + 13, self.cx(len(self.LABEL)), paint(self.LABEL, dim(MUTED, lb))))
            n = len(self.NAMES)
            vis = int(n * min(1.0, c * 1.25))
            parts = []
            for i, ch in enumerate(self.NAMES):
                if i >= vis:
                    parts.append(' ')
                else:
                    col = mix(HI, (255, 255, 255), 0.35 + 0.65 * i / n)
                    col = mix(col, (255, 255, 255), max(0.0, 1 - (vis - 1 - i) / 3) * 0.8)
                    parts.append(paint(ch, dim(col, m), True))
            buf.append(at(self.top + 14, self.cx(n), ''.join(parts)))
        if st['bar'] > 0:
            b = st['bar'] * m
            filled = int(st['prog'] * self.BAR)
            bar = []
            for k in range(self.BAR):
                if k < filled:
                    c = (255, 255, 255) if k == filled - 1 and st['prog'] < 1 else mix(LO, HI, k / self.BAR)
                    bar.append(paint('━', dim(c, b)))
                else:
                    bar.append(paint('─', dim((40, 40, 40), b)))
            buf.append(at(self.top + 16, self.cx(self.BAR), ''.join(bar)))
            label = (st['status'] + '   ' + f"{int(st['prog'] * 100):>3}%").center(40)
            buf.append(at(self.top + 17, self.cx(40), paint(label, dim(MUTED, b))))
        write(''.join(buf))
        self.f += 1
        nap(0.04)
def splash():
    if not COLOR:
        return
    else:
        write('\033[?25l')
        setup()
        s = Scene()
        sweep_range = s.w + 24
        for f in range(40):
            s.draw(rule=ease(f / 39), threads=ease(f / 39))
        for f in range(44):
            s.draw(ban=1.0, wipe=ease(f / 43))
        for f in range(30):
            s.draw(sweep=(-10) + f * sweep_range / 29)
        for f in range(14):
            s.draw(sub=ease(f / 13))
        for f in range(28):
            s.draw(cred=ease(f / 27))
        words = ('Untangling threads', 'Tuning the engine', 'Almost ready')
        total = 70
        for f in range(total):
            p = ease(f / (total - 1))
            sw = f * 1.4 % (sweep_range + 20) - 10 if f > 30 else None
            s.draw(sweep=sw, bar=min(1.0, f / 8), prog=p, status=words[min(int(p * 3), 2)])
        s.draw(status='Ready', prog=1.0)
        nap(0.6)
        for f in range(16):
            s.draw(sweep=(-10) + f * sweep_range / 15, master=1 - ease(f / 15))
        setup()
        write('\033[?25h')
def header():
    setup()
    out()
    out(center(gradient('»  ap0f   C O P Y  «', HI, MID, True)))
    out(center(paint('website front-end cloner', MUTED)))
    out(center(paint('crafted by ', MUTED) + paint(AUTHOR, HI, True)))
    out(center(gradient('────────────────────────────────────────────', LO, HI)))
    out()
def ask(label, default=None):
    suffix = '  ' + paint(f'[{default}]', MUTED) if default is not None else ''
    out(paint('› ', HI, True) + paint(label, TEXT) + suffix)
    write(margin() + paint('  » ', MID, True) + fg(TEXT))
    try:
        v = input().strip()
    finally:
        write('\033[39m' if COLOR else '')
    return v or default
def ask_int(label, default, lo, hi):
    try:
        v = int(ask(label, default))
    except (TypeError, ValueError):
        v = default
    return max(lo, min(hi, v))
def ask_yes(label, default):
    d = 'y' if default else 'n'
    return str(ask(label + ' (y/n)', d)).lower().startswith('y')
def norm_host(h):
    return h.lower().removeprefix('www.')
def classify(url, hint=None):
    ext = os.path.splitext(unquote(urlparse(url).path))[1].lower()
    if ext in IMG_EXT:
        return 'img'
    else:
        if ext in FONT_EXT:
            return 'font'
        else:
            if ext in VIDEO_EXT:
                return 'video'
            else:
                if ext == '.css':
                    return 'css'
                else:
                    if ext in ['.js', '.mjs']:
                        return 'code'
                    else:
                        return hint or 'other'
class Cloner:
    def __init__(self, root, out_dir, mode, max_pages, delay, js, keep_scripts, show, max_file_mb):
        self.root = root if urlparse(root).path else root + '/'
        self.host = norm_host(urlparse(root).netloc)
        self.out = out_dir
        self.mode = mode
        self.max_pages = max_pages
        self.delay = delay
        self.js = js
        self.keep_scripts = keep_scripts
        self.show = show
        self.max_bytes = max_file_mb * 1024 * 1024
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.queue = deque()
        self.seen = set()
        self.pages = 0
        self.files = 0
        self.captured = []
        self._pw = self._browser = None
    def wanted(self, cls):
        if self.mode == 3:
            return True
        else:
            if self.mode == 2:
                return cls in ['css', 'code', 'font']
            else:
                return cls == 'img'
    def is_same_host(self, url):
        return norm_host(urlparse(url).netloc) == self.host
    def local_path(self, url, kind):
        p = urlparse(url)
        path = unquote(p.path) or '/'
        base = '' if self.is_same_host(url) else '_external/' + p.netloc.replace(':', '_')
        if kind == 'page':
            root, ext = os.path.splitext(path)
            if path.endswith('/'):
                path += 'index.html'
            else:
                if ext.lower() in ['.html', '.htm']:
                    pass
                else:
                    if ext == '':
                        path += '/index.html'
                    else:
                        path = root + '.html'
        else:
            if path.endswith('/'):
                path += 'index'
        if p.query:
            root, ext = os.path.splitext(path)
            path = f'{root}_{hashlib.md5(p.query.encode()).hexdigest()[:6]}{ext}'
        parts = [re.sub('[<>:\"|?*\\\\]', '_', s) for s in path.split('/') if s not in ['', '.', '..']]
        return '/'.join(([base] if base else []) + parts)
    def enqueue(self, url, target, kind):
        if url in self.seen:
            return True
        else:
            if kind == 'page' and self.pages >= self.max_pages:
                    return False
            self.seen.add(url)
            if kind == 'page':
                self.pages += 1
            self.queue.append((url, target, kind))
            return True
    def rel(self, ref, base_url, cur_file, kind, hint=None):
        ref = (ref or '').strip()
        if not ref or ref.lower().startswith(SKIP_PREFIX):
            return ref
        else:
            absu, frag = urldefrag(urljoin(base_url, ref))
            if not absu.startswith(('http://', 'https://')):
                return ref
            else:
                if kind == 'page':
                    target = self.local_path(absu, 'page')
                    if not self.enqueue(absu, target, 'page'):
                        return absu
                else:
                    cls = classify(absu, hint)
                    target = self.local_path(absu, 'asset')
                    if self.wanted(cls):
                        self.enqueue(absu, target, 'asset')
                    else:
                        if self.mode == 1 and cls == 'css':
                            self.enqueue(absu, target, 'discover')
                            return absu
                        else:
                            return absu
                r = os.path.relpath(target, os.path.dirname(cur_file) or '.').replace(os.sep, '/')
                return r + ('#' + frag if frag else '')
    def rewrite_css(self, css, base_url, cur_file):
        # URLs inside @font-face need a font hint: some CDNs use extensionless URLs.
        def rewrite_url(match):
            before = css[:match.start()]
            font_context = before.lower().rfind('@font-face') > before.rfind('}')
            hint = 'font' if font_context else None
            rewritten = self.rel(match.group(2), base_url, cur_file, 'asset', hint)
            return 'url("%s")' % rewritten

        css = CSS_URL.sub(rewrite_url, css)
        css = CSS_IMPORT.sub(
            lambda m: '@import "%s"' % self.rel(m.group(2), base_url, cur_file, 'asset', 'css'),
            css
        )
        return css
    def rewrite_srcset(self, value, base_url, cur_file):
        items = []
        for part in value.split(','):
            bits = part.strip().split()
            if not bits:
                continue
            else:
                bits[0] = self.rel(bits[0], base_url, cur_file, 'asset', 'img')
                items.append(' '.join(bits))
        return ', '.join(items)
    def tag_hint(self, tag, attr):
        n = tag.name
        if n in ['img'] or attr == 'poster':
            return 'img'
        else:
            if n in ['video', 'audio']:
                return 'video'
            else:
                if n == 'source':
                    parent = tag.parent.name if tag.parent else ''
                    return 'video' if parent in ['video', 'audio'] else 'img'
                else:
                    if n == 'script':
                        return 'code'
                    else:
                        if n == 'link':
                            rels = {r.lower() for r in tag.get('rel') or []}
                            if 'stylesheet' in rels:
                                return 'css'
                            else:
                                if rels & {'icon', 'shortcut', 'apple-touch-icon'}:
                                    return 'img'
                                else:
                                    return {'font': 'font', 'style': 'css', 'script': 'code', 'image': 'img'}.get((tag.get('as') or '').lower())
    def process_html(self, html, base_url, cur_file):
        soup = BeautifulSoup(html, 'html.parser')
        base_tag = soup.find('base', href=True)
        base = urljoin(base_url, base_tag['href']) if base_tag else base_url
        if base_tag:
            base_tag.decompose()
        for m in soup.find_all('meta', charset=True):
            m['charset'] = 'utf-8'
        if self.js and (not self.keep_scripts):
                for s in soup.find_all('script'):
                    s.decompose()
        for tag in soup.find_all(True):
            tag.attrs.pop('integrity', None)
            tag.attrs.pop('crossorigin', None)
            if tag.name == 'iframe':
                continue
            else:
                for attr in ['href', 'src', 'poster', 'data-src']:
                    if not tag.has_attr(attr):
                        continue
                    else:
                        ref = tag[attr]
                        if tag.name in ['a', 'area']:
                            absu = urljoin(base, ref)
                            if not absu.startswith('http') or not self.is_same_host(absu):
                                continue
                            else:
                                ext = os.path.splitext(unquote(urlparse(absu).path))[1].lower()
                                kind = 'page' if ext in PAGE_EXT else 'asset'
                                hint = None
                        else:
                            if tag.name == 'link' and {r.lower() for r in tag.get('rel') or []} & SKIP_REL:
                                    continue
                            kind, hint = ('asset', self.tag_hint(tag, attr))
                        tag[attr] = self.rel(ref, base, cur_file, kind, hint)
                for attr in ['srcset', 'data-srcset']:
                    if tag.has_attr(attr):
                        tag[attr] = self.rewrite_srcset(tag[attr], base, cur_file)
                if tag.has_attr('style'):
                    tag['style'] = self.rewrite_css(tag['style'], base, cur_file)
                if tag.name == 'style' and tag.string:
                        tag.string = self.rewrite_css(tag.string, base, cur_file)
        return str(soup)
    def render(self, url):
        if not self._browser:
            from playwright.sync_api import sync_playwright
            self._pw = sync_playwright().start()
            try:
                self._browser = self._pw.chromium.launch(channel='chrome', headless=not self.show)
            except Exception:
                self._browser = self._pw.chromium.launch(headless=not self.show)
        page = self._browser.new_page(viewport={'width': 1366, 'height': 768})
        page.on('response', lambda r: self.captured.append((r.url, r.request.resource_type)))
        try:
            page.goto(url, wait_until='load', timeout=60000)
            try:
                page.wait_for_load_state('networkidle', timeout=8000)
            except Exception:
                pass
            pos, steps = 0, 0
            height = page.evaluate('document.documentElement.scrollHeight')
            while pos < height and steps < 150:
                pos += 600
                steps += 1
                page.evaluate(f'window.scrollTo(0, {pos})')
                page.wait_for_timeout(150)
                height = page.evaluate('document.documentElement.scrollHeight')
                page.wait_for_timeout(500)
            page.evaluate('window.scrollTo(0, 0)')
            html, final = page.content(), page.url
        finally:
            page.close()
        kinds = {'image': 'img', 'font': 'font', 'media': 'video', 'stylesheet': 'css'}
        if self.keep_scripts:
            kinds['script'] = 'code'
        for asset_url, resource_type in self.captured:
            cls = kinds.get(resource_type)
            if cls and asset_url.startswith(('http://', 'https://')) and self.wanted(cls):
                self.enqueue(asset_url, self.local_path(asset_url, 'asset'), 'asset')
        self.captured.clear()
        return html, final
    def save(self, target, data):
        full = os.path.join(self.out, target)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        if isinstance(data, bytes):
            with open(full, 'wb') as f:
                f.write(data)
            size = len(data)
        else:
            with open(full, 'w', encoding='utf-8') as f:
                f.write(data)
            size = len(data.encode('utf-8'))
        self.files += 1
        return size
    def log(self, label, size, target):
        out(paint('+ ', GOOD) + paint(f'{self.files:>4}', MUTED) + '  ' + paint(f'{label:<5}', HI, True) + paint(f'{size / 1024:8.1f} KB  ', TEXT) + paint(fit(target, 34), MUTED))
    def handle(self, url, target, kind):
        if kind == 'page' and self.js:
            html, final = self.render(url)
            result = self.process_html(html, final, target)
            if self.mode != 1:
                self.log('PAGE', self.save(target, result), target)
            return

        response = self.session.get(url, timeout=30, stream=True)
        try:
            response.raise_for_status()
            if int(response.headers.get('content-length') or 0) > self.max_bytes:
                out(paint('- skip (too large) ', MUTED) + paint(fit(url, 40), MUTED))
                return
            content_type = response.headers.get('content-type', '').lower()
            content = response.content

            is_font = (
                classify(url) == 'font'
                or any(token in content_type for token in (
                    'font/woff', 'font/ttf', 'font/otf', 'application/font-woff',
                    'application/vnd.ms-fontobject', 'application/x-font-ttf',
                    'application/x-font-opentype'
                ))
            )
            if is_font:
                if kind != 'discover':
                    self.log('FONT', self.save(target, content), target)
            elif 'text/html' in content_type:
                encoding = response.encoding if 'charset' in content_type else response.apparent_encoding
                result = self.process_html(content.decode(encoding or 'utf-8', errors='replace'), response.url, target)
                if kind == 'page' and self.mode != 1:
                    self.log('PAGE', self.save(target, result), target)
            elif 'text/css' in content_type or target.lower().endswith('.css'):
                css = self.rewrite_css(content.decode(response.encoding or 'utf-8', errors='replace'), response.url, target)
                if kind != 'discover':
                    self.log('CSS', self.save(target, css), target)
            elif kind != 'discover':
                self.log(classify(url).upper(), self.save(target, content), target)
        finally:
            response.close()
    def run(self):
        started = time.time()
        self.enqueue(self.root, self.local_path(self.root, 'page'), 'page')
        while self.queue:
            url, target, kind = self.queue.popleft()
            try:
                self.handle(url, target, kind)
            except Exception as e:
                out(paint('x ', BAD) + paint(fit(f'failed {url}: {e}', 60), MUTED))
            time.sleep(self.delay)
        if self._browser:
            self._browser.close()
            self._pw.stop()
        out()
        rows = [paint('Files saved  ', MUTED) + paint(str(self.files), GOOD, True), paint('Time         ', MUTED) + paint(f'{time.time() - started:.1f}s', TEXT), paint('Folder       ', MUTED) + paint(fit(os.path.abspath(self.out), 44), TEXT), paint('Crafted by   ', MUTED) + paint(AUTHOR, HI, True)]
        if self.mode != 1:
            rows.append(paint('Open         ', MUTED) + paint('index.html inside that folder', TEXT))
        box(rows, 'COMPLETE')
def have_playwright():
    try:
        import playwright
    except ImportError:
        return False
    else:
        return True
def interactive():
    header()
    url = ask('Paste the website URL')
    if not url:
        sys.exit('No URL given.')
    out()
    out(paint('What do you want from the site?', HI, True))
    for key, (name, desc) in MODES.items():
        out(paint(f'  [{key}] ', HI, True) + paint(f'{name:<12}', TEXT) + paint(desc, MUTED))
    out()
    mode = ask_int('Choose 1-3', 3, 1, 3)
    out()
    js = have_playwright()
    if not js:
        out(paint('Tip: pip install playwright  (for JS-heavy sites + Auto Scroll)', MUTED))
        out()
    return (url, mode, 500, js, False)
def main():
    global SPEED
    ap = argparse.ArgumentParser(description='ap0f COPY - website front-end cloner')
    ap.add_argument('url', nargs='?')
    ap.add_argument('-o', '--out', default=None)
    ap.add_argument('--mode', type=int, choices=(1, 2, 3), default=3)
    ap.add_argument('--max-pages', type=int, default=30)
    ap.add_argument('--delay', type=float, default=0.1)
    ap.add_argument('--js', action='store_true')
    ap.add_argument('--keep-scripts', action='store_true')
    ap.add_argument('--show', action='store_true')
    ap.add_argument('--max-file-mb', type=int, default=50)
    a = ap.parse_args()
    interactive_run = a.url is None
    SPEED = 1.0 if interactive_run and COLOR else 0.0
    try:
        if interactive_run:
            splash()
            a.url, a.mode, a.max_pages, a.js, a.keep_scripts = interactive()
        if not a.url.startswith(('http://', 'https://')):
            a.url = 'https://' + a.url
        a.max_pages = max(1, min(500, a.max_pages))
        base_out = a.out if a.out else default_out_dir()
        target_dir = os.path.join(base_out, safe_target_name(a.url))
        os.makedirs(target_dir, exist_ok=True)
        header()
        box([paint('Target  ', MUTED) + paint(fit(a.url, 50), TEXT), paint('Mode    ', MUTED) + paint(MODES[a.mode][0], HI, True), paint('Output  ', MUTED) + paint(fit(os.path.abspath(target_dir), 50), TEXT)], 'STARTING')
        out()
        Cloner(a.url, target_dir, a.mode, a.max_pages, a.delay, a.js, a.keep_scripts, a.show, a.max_file_mb).run()
        if interactive_run:
            if os.name == 'nt':
                try:
                    os.startfile(os.path.abspath(target_dir))
                except Exception:
                    pass
            out()
            write(margin() + paint('Press Enter to exit...', MUTED))
            input()
    except KeyboardInterrupt:
        out()
        out(paint('Stopped.', BAD))
    finally:
        restore()
if __name__ == '__main__':
    main()
