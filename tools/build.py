"""Makes the three uploads: python tools/build.py  ->  dist/nh48-itch.zip, dist/nh48-crazygames.zip, dist/nh48-poki.zip
Each holds one index.html at the top. Only the portal name inside differs."""
import pathlib, zipfile
root = pathlib.Path(__file__).resolve().parent.parent
page = (root / 'index.html').read_text(encoding='utf-8')
mark = '<meta name="portal" content="own">'
assert page.count(mark) == 1, 'portal tag not found'
(root / 'dist').mkdir(exist_ok=True)
for site in ('itch', 'crazygames', 'poki'):
    text = page.replace(mark, mark.replace('own', site))
    if site != 'itch':                       # these sites block other servers: the decoder for extra models is only needed with exports/
        text = text.replace('https://www.gstatic.com/draco/versioned/decoders/1.4.1/', 'draco/')
    out = root / 'dist' / f'nh48-{site}.zip'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr('index.html', text)
    print(out.name, round(out.stat().st_size / 1e6, 2), 'MB')
