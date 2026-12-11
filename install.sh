#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="${HOME}/.gemini/config/plugins/bardin-analise-conteudo"

echo "Instalando plugin 'Guia de Análise de Conteúdo (Bardin)' em:"
echo "  ${TARGET_DIR}"

mkdir -p "${TARGET_DIR}"
rm -rf "${TARGET_DIR}/assets" "${TARGET_DIR}/skills"

cp "${SCRIPT_DIR}/plugin.json" "${TARGET_DIR}/plugin.json"
cp "${SCRIPT_DIR}/README.md" "${TARGET_DIR}/README.md"
cp -R "${SCRIPT_DIR}/assets" "${TARGET_DIR}/assets"
cp -R "${SCRIPT_DIR}/skills" "${TARGET_DIR}/skills"
chmod +x "${TARGET_DIR}/skills/bardin-analise-conteudo/scripts/gerar_graficos.py"

echo ""
echo "Instalação concluída com sucesso!"
echo "Abra o Antigravity e inicie uma conversa dizendo:"
echo '  "Quero iniciar uma Análise de Conteúdo de Bardin no Modo Aluno."'
