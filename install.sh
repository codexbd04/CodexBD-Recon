#!/usr/bin/env bash
set -euo pipefail

REPO_USER="codexbd04"
REPO_NAME="codexbd"
BRANCH="main"
RAW_URL="https://raw.githubusercontent.com/${REPO_USER}/${REPO_NAME}/${BRANCH}/codexbd.py"
TARGET="${HOME}/codexbd.py"

echo "[*] Installing CodexBD v2.1 (Developer: Khokon Talukdar)..."

if ! command -v python3 >/dev/null 2>&1; then
  echo "[!] python3 not found. Install it first: pkg install -y python"
  exit 1
fi

if command -v curl >/dev/null 2>&1; then
  curl -fsSL "$RAW_URL" -o "$TARGET"
elif command -v wget >/dev/null 2>&1; then
  wget -qO "$TARGET" "$RAW_URL"
else
  echo "[!] curl or wget is required."
  exit 1
fi

chmod +x "$TARGET"
echo "[+] Saved to $TARGET"
echo "[*] Run: python3 $TARGET"

