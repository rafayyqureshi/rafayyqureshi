"""Generate the dependency-free single-file preview."""
from pathlib import Path
p=Path(__file__).resolve().parent
html=(p/'index.html').read_text(encoding='utf-8')
for name in ('core.js','app.js','avatar3d.js','native-ai.js'):
    marker=f'<script src="{name}"></script>'
    if html.count(marker)!=1:
        raise ValueError(f'Expected one script reference: {name}')
    source=(p/name).read_text(encoding='utf-8')
    if '</script' in source.lower():
        raise ValueError('Inline script contains a closing script tag')
    html=html.replace(marker,'<script>\n'+source+'\n</script>')
(p/'awaaz-avatar.html').write_text(html,encoding='utf-8')
