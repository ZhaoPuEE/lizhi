"""Bundle the upstream song index so Linux startup and search don't depend on a CDN script."""
from pathlib import Path
from urllib.request import urlopen
import hashlib

dist = Path("dist")
src = "https://testingcf.jsdelivr.net/gh/nj-lizhi/song@main/audio/list-v2.js"
page = (dist / "index.html").read_text()
with urlopen("https://raw.githubusercontent.com/nj-lizhi/song/df082c18bfd2169bbc5ea52deed0193d67c91eba/audio/list-v2.js", timeout=60) as response:
    data = response.read()
if hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() != "9957175c6e93283a113b1dc3fbd59490ff7f1176":
    raise ValueError("Unexpected upstream index")
if src not in page:
    raise ValueError("Missing catalog script in production HTML")
(dist / "library-index.js").write_bytes(data)
(dist / "index.html").write_text(page.replace(src, "/library-index.js"))
