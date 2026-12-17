#!/usr/bin/env bash
# 태전테크민턴 홈페이지 → GitHub Pages 배포
# 사용 전제: caran-tech/taejeon-techminton 저장소가 이미 만들어져 있어야 합니다
# (Pickle의 GitHub 연결에는 저장소 생성 권한이 없습니다.)
set -euo pipefail
cd "$(dirname "$0")/.."

REPO="${1:-caran-tech/taejeon-techminton}"
BRANCH="main"

if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "https://github.com/${REPO}.git"
else
  git remote add origin "https://github.com/${REPO}.git"
fi

git add -A
git diff --cached --quiet || git commit -m "홈페이지 업데이트 $(date '+%Y-%m-%d %H:%M')"
git branch -M "$BRANCH"

# 저장소를 README와 함께 만들었다면 히스토리가 달라 pull이 필요합니다
git pull --rebase --allow-unrelated-histories origin "$BRANCH" 2>/dev/null || true
git push -u origin "$BRANCH"

# Pages 활성화는 GitHub App 권한상 403이 날 수 있습니다.
# 그때는 저장소 → Settings → Pages → Source: Deploy from a branch → main / (root) → Save 를 한 번 눌러 주세요.
gh api -X POST "/repos/${REPO}/pages" \
  -f "source[branch]=${BRANCH}" -f "source[path]=/" >/dev/null 2>&1 \
  && echo "Pages 자동 활성화 요청됨" \
  || echo "Pages 자동 활성화는 권한이 없습니다(403). Settings → Pages 에서 직접 켜 주세요."

echo "--- 현재 Pages 상태 ---"
gh api "/repos/${REPO}/pages" --jq '.html_url, .status' 2>/dev/null || echo "(아직 Pages 미설정)"
