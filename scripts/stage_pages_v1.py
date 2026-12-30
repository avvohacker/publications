"""Stage the standalone catalogue without changing generated source files."""
from pathlib import Path
import shutil
import sys
import re

out = Path(sys.argv[1])
out.mkdir()
for folder in ('figures', 'corpus', 'sources', 'software'):
    shutil.copytree(folder, out / folder)
for pattern in ('*.bib', '*.csl.json', 'sitemap.xml', 'robots.txt'):
    for path in Path().glob(pattern):
        shutil.copy2(path, out / path.name)
(out / 'css').mkdir()
style = Path('css/style.css').read_text()
style = re.sub(r'@import url\("/assets/theme\.css[^"]*"\);', '', style)
style += '\n' + Path('css/catalogue_v1.css').read_text()
(out / 'css/catalogue_v1.css').write_text(style)
for page in Path().glob('*.html'):
    html = page.read_text()
    html = re.sub(r'css/style\.css[^"]*', 'css/catalogue_v1.css', html)
    html = re.sub(r' *<(?:link|script) [^>]*"/assets/navigation[^>]*>(?:</script>)?', '', html)
    html = re.sub(r'<img src="/assets/alis-avatar[^>]*>', '', html)
    html = re.sub(r'<button [^>]*class="alis-menu-toggle".*?</button>', '', html)
    html = html.replace('href="/" aria-label="ALIS homepage"', 'href="index.html" aria-label="ALIS Publications"')
    html = html.replace('href="/publications/" aria-current="page"', 'href="index.html"')
    html = html.replace('href="/research/"', 'href="index.html#research-title"')
    html = html.replace('href="/#projects">Projects', 'href="bibliography.html">Bibliography')
    html = html.replace('href="https://github.com/ALI-Society"', 'href="https://github.com/avvohacker/publications"').replace('>ALIS on GitHub<', '>Catalogue on GitHub<')
    target = 'index.html' if page.name == 'index.html' else 'bibliography.html'
    if page.name == target:
        html = html.replace(f'<a href="{target}">', f'<a href="{target}" aria-current="page">', 1)
    if '/assets/' in html:
        raise ValueError(page)
    (out / page.name).write_text(html)
