#!/usr/bin/env sh
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ed Johnson
# Arm's Reach: install CadQuery in a private Python environment (venv in the repo),
# then start the page locally with STEP export. macOS and Linux.
# If Python 3.9+ is missing, it offers to install it (Homebrew on macOS, apt/dnf/pacman on Linux).
#   sh cad/setup.sh             install, then start
#   sh cad/setup.sh --no-start  install only
set -e
cd "$(dirname "$0")/.."

ok_py() { command -v "$1" >/dev/null 2>&1 && "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; }
ask() { [ -t 0 ] || return 1; printf '%s [y/N] ' "$1"; read -r a; case "$a" in [yY]*) return 0;; *) return 1;; esac; }

find_py() {
  PY=""
  for c in "${PYTHON:-}" python3 python3.13 python3.12 python3.11 python3.10 python3.9 /opt/homebrew/bin/python3 /usr/local/bin/python3; do
    [ -n "$c" ] && ok_py "$c" && { PY="$c"; return 0; }
  done
  return 1
}

if ! find_py; then
  echo "Arm's Reach needs Python 3.9 or newer for CadQuery, and this computer doesn't have it yet."
  CMD=""
  if [ "$(uname)" = "Darwin" ]; then
    if command -v brew >/dev/null 2>&1; then CMD="brew install python"
    else echo "Install it from https://www.python.org/downloads/ (or install Homebrew from https://brew.sh), then run this again."; exit 1; fi
  elif command -v apt-get >/dev/null 2>&1; then CMD="sudo apt-get update && sudo apt-get install -y python3 python3-venv python3-pip"
  elif command -v dnf >/dev/null 2>&1; then CMD="sudo dnf install -y python3 python3-pip"
  elif command -v pacman >/dev/null 2>&1; then CMD="sudo pacman -S --needed python python-pip"
  else echo "Install it with your package manager or from https://www.python.org/downloads/, then run this again."; exit 1; fi
  if ask "Install Python now with: $CMD ?"; then
    sh -c "$CMD"
    find_py || { echo "Python still isn't showing up. Open a new terminal and run this again."; exit 1; }
  else
    echo "OK. Install Python 3.9 or newer, then run this again."; exit 1
  fi
fi
echo "Using $("$PY" --version 2>&1) ($PY)"

if [ ! -x venv/bin/python ]; then
  if ! "$PY" -m venv venv; then
    rm -rf venv
    echo "Python couldn't make a virtual environment."
    command -v apt-get >/dev/null 2>&1 && echo "On Debian or Ubuntu: sudo apt-get install python3-venv, then run this again."
    exit 1
  fi
fi
echo "Installing CadQuery into venv (a few hundred MB, the first time only)..."
venv/bin/python -m pip install --upgrade pip
venv/bin/python -m pip install --upgrade cadquery
venv/bin/python -c "import cadquery; print('CadQuery', cadquery.__version__, 'is ready.')"
echo "Next time, start the app with:  venv/bin/python cad/serve.py"
echo "Or activate it first:  source venv/bin/activate  then  python cad/serve.py"
[ ! -d .venv ] || echo "The old hidden .venv folder isn't used any more. To delete it:  rm -rf .venv"
[ "$1" = "--no-start" ] || exec venv/bin/python cad/serve.py
