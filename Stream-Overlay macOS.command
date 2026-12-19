#!/bin/zsh
set -e
cd -- "${0:A:h}"
python3 tools/stream_server.py
