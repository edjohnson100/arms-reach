#!/usr/bin/env sh
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ed Johnson
# Arm's Reach: install CadQuery in a private Python environment (.venv in the repo),
# then start the page locally with STEP export. macOS and Linux.
#   sh cad/setup.sh             install, then start
#   sh cad/setup.sh --no-start  install only
set -e
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
if ! command -v "$PY" >/dev/null 2>&1; then
  echo "Python 3.9 or newer is needed. Get it from https://www.python.org/downloads/ and run this again."; exit 1
fi
if ! "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'; then
  echo "This is $("$PY" --version 2>&1). CadQuery needs Python 3.9 or newer."; exit 1
fi
[ -x .venv/bin/python ] || "$PY" -m venv .venv
echo "Installing CadQuery into .venv (a few hundred MB, the first time only)..."
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install --upgrade cadquery
.venv/bin/python -c "import cadquery; print('CadQuery', cadquery.__version__, 'is ready.')"
echo "Next time, start the app with:  .venv/bin/python cad/serve.py"
[ "$1" = "--no-start" ] || exec .venv/bin/python cad/serve.py
