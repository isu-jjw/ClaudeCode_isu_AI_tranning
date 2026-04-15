#!/bin/bash
# PRD 자동 업데이트 훅 스크립트
# Claude 응답 완료(Stop) 시 PRD_영수증_지출관리앱.md에 구현 내용을 자동 반영
# 무한 루프 방지: 락 파일(/tmp/.claude_prd_update.lock) 사용

LOCK_FILE="/tmp/.claude_prd_update.lock"
PRD_FILENAME="PRD_영수증_지출관리앱.md"

# Stop 훅은 JSON을 stdin으로 전달 — 소모
cat > /dev/null 2>&1

# ── 무한 루프 방지 ─────────────────────────────────────────────
# 이 스크립트 자체가 호출한 sub-claude의 Stop 훅이 다시 이 스크립트를
# 실행하려 할 때, 락 파일을 발견하고 즉시 종료
if [ -f "$LOCK_FILE" ]; then
    exit 0
fi

# ── 프로젝트 범위 확인 ──────────────────────────────────────────
# 현재 디렉토리에 PRD 파일이 없으면 다른 프로젝트 → 스킵
if [ ! -f "$PRD_FILENAME" ]; then
    exit 0
fi

# ── 락 생성 & 자동 해제 설정 ────────────────────────────────────
touch "$LOCK_FILE"
trap "rm -f '$LOCK_FILE'" EXIT INT TERM

# ── Claude CLI로 PRD 비대화형 업데이트 ──────────────────────────
claude --dangerously-skip-permissions -p \
"현재 프로젝트의 코드 상태를 분석하여 ${PRD_FILENAME} 문서를 업데이트하세요.

수행 작업:
1. 이미 구현된 기능의 수락 기준 체크박스 [ ] → [x] 표시
2. requirements.txt 실제 버전으로 기술 스택 테이블 수정
3. 실제 구현된 디렉토리 구조 반영 (변경이 있을 경우만)
4. Phase별 완료 기준 체크박스 업데이트

중요: 변경이 필요한 최소한의 항목만 수정하고, 문서 전체 구조와 내용은 보존하세요." \
2>/dev/null || true
