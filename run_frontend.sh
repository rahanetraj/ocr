#!/bin/bash
# Shortcut: run frontend in dev mode
set -e
cd "$(dirname "$0")/frontend"
npm install
npm run dev
