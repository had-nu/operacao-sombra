#!/usr/bin/env fish

set -l base caso-lusitatechs
set -l ficheiros \
    "$base/trabalho/documentos.zip" \
    "$base/trabalho/propostas_revistas_lusitatechs.eml"

if not type -q srch_strings
    echo 'srch_strings não está disponível nesta sessão de Fish.' >&2
    exit 127
end

for f in $ficheiros
    if not test -r "$f"
        printf 'Não consigo ler: %s\n' "$f" >&2
        exit 1
    end
end

mkdir -p "$base/registo"; or exit 1
set -l stamp (date -u +%Y%m%dT%H%M%SZ)
set -l relatorio (mktemp "$base/registo/srch-strings-$stamp-XXXXXX.txt"); or exit 1
set -l falhou 0

begin
    printf 'UTC: %s\n' (date -u +%FT%TZ)
    printf 'Ferramenta: %s\n' (type -p srch_strings)

    for f in $ficheiros
        printf '\n===== %s =====\n' "$f"
        sha256sum -- "$f"
        printf '\n--- Saída integral ---\n'
        srch_strings "$f"
        set -l codigo $status
        printf '\n--- Código de saída: %s ---\n' "$codigo"
        if test "$codigo" -ne 0
            set falhou 1
        end
    end
end > "$relatorio" 2>&1

printf 'Registo: %s\n' "$relatorio"
exit $falhou