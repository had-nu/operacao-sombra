import sys
from email import policy
from email.parser import BytesParser

with open(sys.argv[1], "rb") as f:
	msg = BytesParser(policy=policy.default).parse(f)

for i, p in enumerate(msg.walk()):
	print(i, p.get_content_type(), p.get_content_disposition(), ascii(p.get_filename()))

texto = msg.get_body(preferencelist=("plain",))
if texto is not None:
    for linha in texto.get_content().splitlines():
        print(repr(linha))