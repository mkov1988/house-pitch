"""Builds slides/index.html (the slideshow) from deck.src.html, the photos and the font.
Run: python3 src/deck/build.py"""
import base64, os

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, '..', '..', 'slides', 'index.html')


def uri(path, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(os.path.join(D, path), 'rb').read()).decode()


h = open(os.path.join(D, 'deck.src.html'), encoding='utf-8').read()
h = h.replace('%%font%%', uri('font/anton.woff2', 'font/woff2'))
for k in ['cave', 'hut', 'farm', 'castle', 'hero', 'k', 'f', 'b', 'd']:
    assert '%%' + k + '%%' in h, k
    h = h.replace('%%' + k + '%%', uri(f'img/{k}.jpg', 'image/jpeg'))
assert '%%' not in h
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(h)
print(os.path.normpath(OUT), os.path.getsize(OUT) // 1024, 'KB')
