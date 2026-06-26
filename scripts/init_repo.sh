#!/usr/bin/env bash
set -euo pipefail
git init
git add .
git commit -m "feat: initial platform scaffold"
printf 'To push to your new repository:
'
printf 'git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
'
printf 'git branch -M main
'
printf 'git push -u origin main
'
