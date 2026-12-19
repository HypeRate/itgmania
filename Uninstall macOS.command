#!/bin/zsh
set -e
cd -- "${0:A:h}"
python3 tools/install.py uninstall
printf '\nEnter drücken zum Schließen.\n'
read -r
