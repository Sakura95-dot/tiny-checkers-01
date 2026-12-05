"""Pack engine.py into main.py (<= 4096 bytes, the submission limit).

The competition allows a compressed payload with its unpacker, both
counted toward the 4096 bytes. This packs the readable source
(engine.py) with zlib+base64 and emits a self-contained main.py.
"""
import base64
import zlib

src = open("engine.py", "rb").read()
blob = base64.b64encode(zlib.compress(src, 9)).decode()
packed = (
    "import zlib,base64\n"
    "exec(zlib.decompress(base64.b64decode('"
    + blob
    + "')))\n"
)
open("main.py", "w").write(packed)
print("source bytes:", len(src))
print("packed bytes:", len(packed))
assert len(packed) <= 4096, "packed file exceeds 4096 bytes"
print("OK: fits in 4096 bytes")
