import hashlib
import json
import sys
import zlib
from pathlib import Path

from PIL import Image

png, pasta = map(Path, sys.argv[1:])
with Image.open(png) as origem:
    imagem = origem.convert("RGB")
    largura, altura = imagem.size
    if largura * altura < 1608:
        raise SystemExit("Imagem demasiado pequena para ler 201 bytes.")
    pixels = imagem.load()
    fluxo = bytes(
        sum(
            (pixels[(n + k) % largura, (n + k) // largura][2] & 1)
            << (7 - k)
            for k in range(8)
        )
        for n in range(0, 1608, 8)
    )

cabecalho, bloco = fluxo[:121], fluxo[121:]
campos = json.loads(cabecalho)
crc = zlib.crc32(bloco)
if campos["l"] != len(bloco) or campos["d"] != crc:
    raise SystemExit("O comprimento ou o CRC-32 não coincide. Nada foi gravado.")

for nome, dados in (("cabecalho.json", cabecalho), ("bloco.bin", bloco)):
    with (pasta / nome).open("xb") as ficheiro:
        ficheiro.write(dados)

print(json.dumps(campos, indent=2))
print(f"Bloco: {len(bloco)} bytes | CRC-32: {crc}")
print("SHA-256:", hashlib.sha256(bloco).hexdigest())