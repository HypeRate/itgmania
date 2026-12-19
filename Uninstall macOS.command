#!/bin/zsh
cd -- "$(dirname -- "$0")" || exit 1
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
    echo 'Python 3.9+ is required. Install Python from https://www.python.org/downloads/macos/.'
    exit 1
fi
python3 tools/install.py uninstall --interactive "$@"
result=$?
if [ -t 0 ]; then
    printf '\nPress Enter to close. '
    read -r answer
fi
exit "$result"
