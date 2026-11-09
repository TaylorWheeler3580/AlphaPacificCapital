#!/bin/bash
# Double-click this file to rebuild the dashboard.
cd "$(dirname "$0")" || exit 1
if command -v python3 >/dev/null 2>&1; then
  python3 update.py
else
  echo "Python 3 is not installed. Get it from python.org, then try again."
fi
echo
read -n 1 -s -r -p "Press any key to close this window."
echo
