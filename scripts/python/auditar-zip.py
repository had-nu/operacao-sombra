from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from sys import argv
from zipfile import ZipFile

src = Path(argv[1])
raw = src.read_bytes()
print(f"ZIP: {len(raw)} bytes | SHA-256: {sha256(raw).hexdigest()}")

with ZipFile(src) as z:
    entries = sorted(z.infolist(), key=lambda entry: entry.header_offset)
    print(f"Entradas: {len(entries)} | Diretório central: {z.start_dir}")

    for i, entry in enumerate(entries):
        start = entry.header_offset
        if raw[start:start + 4] != b"PK\x03\x04":
            raise ValueError(f"Cabeçalho local inválido no offset {start}")

        flags = unpack_from("<H", raw, start + 6)[0]
        name_len, extra_len = unpack_from("<HH", raw, start + 26)
        data_end = start + 30 + name_len + extra_len + entry.compress_size
        next_start = (
            entries[i + 1].header_offset if i + 1 < len(entries) else z.start_dir
        )
        gap = next_start - data_end
        print(f"{entry.filename!r} | fim={data_end} | próximo={next_start} | intervalo={gap:+d}")

        if gap > 0:
            print(f"  Bit de descritor: {bool(flags & 8)}")
            print(f"  Primeiros bytes: {raw[data_end:min(next_start, data_end + 64)].hex(' ')}")
        elif gap < 0:
            print("  Sobreposição aparente: rever os campos antes de interpretar.")