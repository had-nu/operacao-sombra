from datetime import datetime, timezone
from email import policy
from email.parser import BytesParser
from hashlib import sha256
from pathlib import Path
import platform
import sys

if len(sys.argv) != 3:
    raise SystemExit("Uso: python3 extrair-assinatura.py origem.eml destino.png")

src, dst = map(Path, sys.argv[1:])
raw = src.read_bytes()
msg = BytesParser(policy=policy.default).parsebytes(raw)

matches = [
    (i, part)
    for i, part in enumerate(msg.walk())
    if not part.is_multipart()
    and part.get_filename() == "assinatura_lusitatechs.png"
    and part.get_content_type() == "image/png"
    and part.get_content_disposition() == "inline"
]

if len(matches) != 1:
    raise SystemExit(f"Esperava uma parte MIME; encontrei {len(matches)}.")

i, part = matches[0]
data = part.get_payload(decode=True)

if part.defects:
    raise SystemExit(f"Defeitos na parte MIME: {part.defects}")
if not data or not data.startswith(bytes.fromhex("89504e470d0a1a0a")):
    raise SystemExit("O conteúdo descodificado não tem a assinatura PNG esperada.")

try:
    with dst.open("xb") as out:
        out.write(data)
except FileExistsError:
    raise SystemExit(f"O destino já existe; não foi sobrescrito: {dst}")

encoding = part.get("Content-Transfer-Encoding", "não indicado")
print("UTC:", datetime.now(timezone.utc).isoformat())
print("Python:", platform.python_version())
print(f"Parte MIME: {i} | image/png | inline | {encoding}")
print(f"Origem: {src} | SHA-256: {sha256(raw).hexdigest()}")
print(f"Derivado: {dst} | {len(data)} bytes | SHA-256: {sha256(data).hexdigest()}")