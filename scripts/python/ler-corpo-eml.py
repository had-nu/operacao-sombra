import sys
from email import policy
from email.parser import BytesParser
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit("Uso: ler-corpo-eml.py <ficheiro.eml>")

with Path(sys.argv[1]).open("rb") as origem:
    mensagem = BytesParser(policy=policy.default).parse(origem)

corpo = mensagem.get_body(preferencelist=("plain",))
if corpo is None:
    raise SystemExit("Não foi encontrada uma parte text/plain.")

sys.stdout.write(corpo.get_content())