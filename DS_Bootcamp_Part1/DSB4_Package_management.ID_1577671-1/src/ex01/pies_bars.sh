#!/bin/bash
# Draw bar chart using termgraph (graph only, no venv activate/deactivate)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_TERMGRAPH="${SCRIPT_DIR}/../ex00/stockcol/bin/termgraph"
"$VENV_TERMGRAPH" "${SCRIPT_DIR}/pies_data.txt" --color magenta --title "Pies and Bars"
