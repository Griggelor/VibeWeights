#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export PYTHONPATH="$PWD/src:$PWD/scripts"
exec python3 -B -X utf8 scripts/studio11ay.py "$@"
