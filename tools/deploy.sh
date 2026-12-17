#!/usr/bin/env bash
# 태전테크민턴 홈페이지 → GitHub Pages 배포
# 저장소(caran-tech/taejeon-techminton)가 미리 만들어져 있어야 합니다.
set -euo pipefail
cd "$(dirname "$0")"

REPO="caran-tech/taejeon-techminton"
BRANCH="main"

git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/${REPO}.git"
git remote set-url origin "https://github.com/${REPO}.git"

git add -A
git diff --cached --quiet || git commit -m "홈페이지 업데이트 $(date '+%Y-%m-%d %H:%M')"
git branch -M "$BRANCH"
git push -u origin "$BRANCH"

# GitHub Pages 활성화 (이미 켜져 있으면 409/422가 나며 무시해도 됩니다)
gh api -X POST "/repos/${REPO}/pages" \
  -f "source[branch]=${BRANCH}" -f "source[path]=/" >/dev/null 2>&1 || true

echo "배포 요청 완료. 상태 확인:"
gh api "/repos/${REPO}/pages" --jq '.html_url, .status' 2>/dev/null || true
