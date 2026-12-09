#!/usr/bin/env bash
# Roda todos os testes. Requer: python3 + playwright (pip install playwright && playwright install chromium) e node.
set -e
cd "$(dirname "$0")/.."
(python3 -m http.server 8765 >/dev/null 2>&1 &) ; SRV=$!; sleep 1
trap 'pkill -f "http.server 8765" || true' EXIT
echo "== script do Google (node, planilha simulada)"; node tests/test_gs_script.js | tail -1
echo "== importador (7 bancos + OFX)";   python3 tests/test_imp.py | tail -3
echo "== importador (duplicidade, exclusão, merge)"; python3 tests/test_imp2.py | tail -4
echo "== envio para Google Planilhas (fila, offline, erros)"; python3 tests/test_gs_app.py | tail -3
echo "== link de conexão"; python3 tests/test_gs3.py | tail -3
echo "== geral (sincronização entre aparelhos, offline)"; python3 tests/test_pwa.py | tail -4
echo "== importação de vários arquivos"; python3 tests/test_multi.py | tail -6
echo "== exportar Excel"; python3 tests/test_xlsx.py | tail -4
