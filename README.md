# AI STOCK PRO V3
## 무료 배포 (PC에서 최초 1회)
1. github.com 가입 후 공개 저장소 생성. 압축을 풀고 모든 파일(숨김 .github 포함)을 저장소 루트에 업로드. GitHub 웹에서 숨김 폴더 업로드가 누락되면 Actions 워크플로 파일을 직접 생성하거나 Git으로 push.
2. Settings > Actions > General에서 workflow 쓰기 권한이 허용되는지 확인.
3. Actions > Update stock dashboard > Run workflow 실행. 성공 후 data/quotes.json 확인.
4. Settings > Pages > Deploy from a branch > main / root 선택. 배포 주소 확인.
5. 아이폰 Safari에서 주소 열기 > 공유 > 홈 화면에 추가.
주의: GITHUB_TOKEN으로 생성한 커밋은 Pages 재배포를 자동 유발하지 않을 수 있습니다. 따라서 아래 workflow는 공식 Pages 배포 액션으로 직접 배포합니다. Settings > Pages > Source를 GitHub Actions로 선택하세요(4단계 대신).
## 운영
한국시간 07:25, 16:25 월~토 예약 실행(지연 가능). universe.txt 수정으로 대상 변경. 기본 50개는 임의 선정한 주요 종목이며 전체 시장/시청순위 아님. Yahoo 비공식 일봉, Google 뉴스 RSS 사용. 제공처 정책/제한 확인 필요. 실패 시 이전 데이터 유지; 날짜 확인. 뉴스는 상승 원인 검증이 아님. 점수는 규칙 기반. 공개 저장소에 비밀키나 개인정보를 넣지 마세요. 실제 배포 및 외부 API 검증은 미완료.
