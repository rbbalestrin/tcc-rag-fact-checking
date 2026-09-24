#!/bin/sh
# Helper de credencial do git para o ForgeURI. Lê FORGE_TOKEN de piloto/.env.
# Configurado por: git config credential."https://https.git.uricer.edu.br".helper "$PWD/scripts/forge-credential.sh"
[ "$1" = "get" ] || exit 0
dir=$(cd "$(dirname "$0")/.." && pwd)
tok=$(grep '^FORGE_TOKEN=' "$dir/piloto/.env" | cut -d= -f2-)
[ -n "$tok" ] || exit 0
printf 'username=103440\npassword=%s\n' "$tok"
