#!/bin/zsh
set -e
cd -- "${0:A:h}"
python3 tools/install.py install
printf '\nEnter drücken zum Schließen.\n'
read -r
