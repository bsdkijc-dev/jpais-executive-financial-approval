#!/usr/bin/env bash
set -euo pipefail

# Local workstation push helper for JPAIS-GAA04
# Prerequisite: authenticate locally with `gh auth login` and place ~/.kaggle/kaggle.json.
# Update kaggle/dataset-metadata.json "id" to match your Kaggle username/slug before running.

REPO_NAME="${1:-jpais-executive-financial-approval}"

if [ ! -d ".git" ]; then
  git init -b main
fi

git add .
git commit -m "Stage JPAIS-GAA04 v1.0 (PROPOSED provisional governance baseline)" || true

if command -v gh >/dev/null 2>&1; then
  gh repo create "$REPO_NAME" --private --source=. --remote=origin --push
  echo "GitHub repository pushed. Enable GitHub Pages (Source: GitHub Actions) in repository settings."
else
  echo "gh CLI not found; add your remote manually: git remote add origin <URL> && git push -u origin main"
fi

if command -v kaggle >/dev/null 2>&1; then
  kaggle datasets create -p ./kaggle --dir-mode zip
  echo "Private Kaggle dataset created."
else
  echo "kaggle CLI not found; install with 'pip install kaggle' and re-run."
fi
