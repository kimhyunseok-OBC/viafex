#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Rebuild dist/viafex.plugin, the file for the Claude app (everything but the library and the tests).
cd "$(dirname "$0")/.." && mkdir -p dist && rm -f dist/viafex.plugin &&
zip -qr dist/viafex.plugin .claude-plugin/plugin.json skills example README.md LICENSE EXCEPTION.md -x "*__pycache__*" "*.DS_Store" &&
echo "built dist/viafex.plugin"
