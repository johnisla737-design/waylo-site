"""Builds ../Waylo-marketing-playbook.pdf: the whole README with every mockup embedded.

Usage: python3 build-pdf.py   (needs the `markdown` and `Pillow` packages, Node and Playwright)
"""
import base64, io, os, re, subprocess, tempfile, datetime
import markdown
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # marketing/
REPO = 'https://github.com/johnisla737-design/waylo-site/blob/claude/sweet-lamport-mrwwic/marketing/'
OUT = os.path.join(ROOT, 'Waylo-marketing-playbook.pdf')


def img_data(rel, width=1700):
    im = Image.open(os.path.join(ROOT, rel)).convert('RGB')
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=84, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


md = open(os.path.join(ROOT, 'README.md')).read()
# The "Editing the mockups" section is for whoever maintains the files, not for readers of the PDF.
md = md.split('## Editing the mockups')[0].rstrip().rstrip('-').rstrip()
# Files on disk become links to GitHub; anchors stay internal.
md = re.sub(r'\]\(((?:mockups|source)/[^)]*)\)', lambda m: '](' + REPO + m.group(1) + ')', md)
md = md.replace('`index.html`', 'the homepage')

html = markdown.markdown(md, extensions=['toc', 'tables', 'fenced_code', 'sane_lists'])
html = re.sub(r'<img alt="([^"]*)" src="[^"]*?(mockups/[^"]+\.png)" ?/?>',
              lambda m: f'<figure><img src="{img_data(m.group(2))}" alt="{m.group(1)}"><figcaption>{m.group(1)}</figcaption></figure>', html)
html = re.sub(r'<p>(<figure>.*?</figure>)</p>', r'\1', html, flags=re.S)
html = html.replace('[ ] ', '<span class="box"></span>')
INTRO = ('the-big-idea', 'fix-these')
html = re.sub(r'<h2 id="([^"]+)"', lambda m: m.group(0) if m.group(1).startswith(INTRO) else f'<h2 class="newpage" id="{m.group(1)}"', html)
# The README title becomes the cover.
html = re.sub(r'^<h1[^>]*>.*?</h1>', '', html, count=1)

logo = img_data('../logo.png', 400).replace('image/jpeg', 'image/jpeg')
hero = img_data('mockups/mascot-sheet.png', 1700)
today = datetime.date.today().strftime('%B %Y')

page = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: Letter; margin: 0.75in 0.8in 0.8in; }}
body {{ font: 10.5pt/1.55 Inter, -apple-system, sans-serif; color: #1d2a22; }}
.cover {{ height: 9.35in; box-sizing: border-box; padding: 0.6in 0.55in; border-radius: 16px; background: radial-gradient(ellipse at 50% 30%, #24452f, #0c1012 80%); color: #f4f1e7; page-break-after: always; position: relative; }}
.cover .k {{ font: 700 10pt/1 Inter; letter-spacing: .32em; color: #d9b45a; }}
.cover h1 {{ font: 700 46pt/1.05 Caladea, Georgia, serif; margin: 18px 0 14px; }}
.cover p {{ font-size: 13pt; color: #cfd8cc; max-width: 5.4in; margin: 0; }}
.cover img.hero {{ width: 100%; border-radius: 10px; margin-top: 0.45in; }}
.cover .foot {{ position: absolute; left: 0.55in; bottom: 0.5in; display: flex; align-items: center; gap: 12px; color: #a3b0a6; font-weight: 600; }}
.cover .foot img {{ width: 40px; height: 40px; border-radius: 9px; }}
h2 {{ font: 800 20pt/1.15 "Inter Display", Inter, sans-serif; letter-spacing: -.01em; margin: 0 0 12px; padding-top: 4px; margin-top: 30px; page-break-after: avoid; }}
h2.newpage {{ page-break-before: always; margin-top: 0; }}
h3 {{ font: 700 13pt/1.25 Inter, sans-serif; margin: 22px 0 6px; color: #21603b; page-break-after: avoid; }}
p, li {{ orphans: 3; widows: 3; }}
ul, ol {{ padding-left: 22px; }}
li {{ margin: 3px 0; }}
a {{ color: #2e7d4f; }}
code {{ font: 9.5pt Menlo, monospace; background: #eef3e8; padding: 1px 4px; border-radius: 4px; }}
hr {{ display: none; }}
table {{ border-collapse: collapse; width: 100%; font-size: 9.5pt; margin: 10px 0; page-break-inside: avoid; }}
th, td {{ border: 1px solid #dfe5dc; padding: 6px 8px; text-align: left; vertical-align: top; }}
th {{ background: #eef3e8; }}
figure {{ margin: 12px 0 16px; page-break-inside: avoid; text-align: center; }}
figure img {{ max-width: 100%; max-height: 6.2in; border-radius: 8px; border: 1px solid #dfe5dc; }}
figcaption {{ font-size: 8.5pt; color: #7a8a80; margin-top: 4px; }}
.box {{ display: inline-block; width: 10px; height: 10px; border: 1.5px solid #2e7d4f; border-radius: 2px; margin-right: 7px; vertical-align: -1px; }}
.intro {{ font-size: 11.5pt; }}
</style></head><body>
<section class="cover">
  <div class="k">MARKETING PLAYBOOK</div>
  <h1>Touch grass,<br>taken literally.</h1>
  <p>Every Waylo marketing idea so far: the mockups, the game design, the mascot, the partners, the risks and a 40-step checklist.</p>
  <img class="hero" src="{hero}">
  <div class="foot"><img src="{logo}">Waylo · {today} · Internal draft</div>
</section>
{html}
</body></html>'''

with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False) as f:
    f.write(page)
    tmp = f.name
js = f'''const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://{tmp}'); await p.waitForTimeout(500);
  await p.pdf({{ path: {OUT!r}, format: 'Letter', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="width:100%;font:8px Inter,sans-serif;color:#9aa69d;padding:0 0.8in;display:flex;justify-content:space-between"><span>Waylo marketing playbook</span><span class="pageNumber"></span></div>' }});
  await b.close(); }})();'''
subprocess.run(['node', '-e', js], check=True, cwd=HERE)
os.unlink(tmp)
print('wrote', OUT, f'{os.path.getsize(OUT) / 1e6:.1f} MB')
