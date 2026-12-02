#!/usr/bin/env bash
# Runs kit_context.py with the first working Python 3.8+. If none is found, exits quietly so a hook never blocks a session.
here="$(cd "$(dirname "$0")" && pwd)"
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
    exec "$py" -I "$here/kit_context.py" "$@"
  fi
done
exit 0
