#!/usr/bin/env bash
# Publish the current state of `main` to the branch GitHub Pages serves.
#
# Why this exists: this repository's Pages site was first enabled from the `gh-pages`
# branch, and the connection used by the automation account can read but not change
# that setting. So `main` stays the source of truth and `gh-pages` mirrors it.
#
#   ./deploy.sh          # after committing on main
#
# To remove this extra step later: GitHub → Settings → Pages → Source → "Deploy from a
# branch" → `main` / `/`, then delete the `gh-pages` branch and this script.
set -euo pipefail

branch="$(git rev-parse --abbrev-ref HEAD)"
if [ "$branch" != "main" ]; then
  echo "Switch to main first (currently on '$branch')." >&2
  exit 1
fi

if [ -n "$(git status --porcelain)" ]; then
  echo "Uncommitted changes on main. Commit them first." >&2
  exit 1
fi

git push origin main:gh-pages --force
echo "Published main → gh-pages."
echo "https://janus1209-luke.github.io/gear-pick-store/"
