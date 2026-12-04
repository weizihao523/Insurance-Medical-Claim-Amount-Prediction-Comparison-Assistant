# 제출 및 GitHub Copilot 실습 안내

## 1. 제출 전 실제 Copilot 작업

과제 안내의 GitHub Education 계정으로 VS Code에서 로그인하고 Copilot Chat을 사용한다. 준비된 코드도 본인이 수정하고 설명할 수 있어야 한다. 다음 문장은 프롬프트 예시이며 실행 이력은 아니다. 답변을 통째로 붙여 넣지 말고 `git diff`를 살펴보고, 필요한 부분을 선별해서 적용한 뒤 기능별로 실행한다.

| 단계 | Copilot 프롬프트 예시 | 적용 후 수동 확인 |
|---|---|---|
| 모델 | “`train.py`에서 테스트가 튜닝에 섞이는지 확인해 줘. ColumnTransformer와 GridSearchCV의 순서를 설명하고 누수 테스트를 제안해 줘.” | `python train.py` 후 분할 크기·선택 기준·테스트 지표 대조 |
| 기능 1 | “`feature_estimate.py`의 입력 순서를 README와 대조해 줘. 나이 경계와 잘못된 BMI가 제대로 재입력되는지 테스트 사례를 만들어 줘.” | 메뉴 1, 정상 입력과 범위 밖 값 확인 |
| 기능 2 | “`feature_scenario.py`에서 `smoker`를 제외한 다섯 필드가 양쪽 예측에서 같은지 확인해 줘. 차이를 인과효과로 읽지 않도록 출력 안내를 검토해 줘.” | 메뉴 2, 두 입력 사전·부호와 해석 문구 확인 |
| 기능 3 | “`feature_budget.py`를 검토하고 부족·여유·동일의 센트 단위 경계 테스트를 제안해 줘.” | 메뉴 3, 예산 `6000`, `10000`, `8168.89` 확인 |

아래 양식을 복사해 **실제로 수행한 내용만** 작성한다. 개인정보·토큰·계정 자격 증명은 공개 저장소에 올리지 않는다.

```text
일시 / 기능:
내가 보낸 프롬프트:
Copilot 제안 중 채택·미채택한 부분과 이유:
내가 직접 수정·검증한 내용:
실행 명령과 결과:
실제 커밋 해시:
```

## 2. 기능마다 별도로 커밋하고 푸시

ZIP을 해제한 다음 GitHub에서 **Public**, 초기 README·라이선스·`.gitignore` 자동 생성은 끈 빈 저장소를 만든다. VS Code 터미널에서 `insurance-cost-cli` 폴더로 이동한다. 아래 주소의 `<사용자명>`과 `<저장소명>`은 실제 값으로 교체한다. 제공된 파일만으로는 커밋·푸시 및 Copilot 실습이 완료되지 않는다.

```bash
git init -b main
git remote add origin https://github.com/<사용자명>/<저장소명>.git
git add .gitignore .vscode requirements.txt common.py train.py service.py app.py artifacts data/README.md
git commit -m "chore: 의료 청구액 회귀 학습 및 CLI 실행 기반 구성"
git push -u origin main
```

이후 기능별 수정·검증을 마칠 때마다 해당 블록을 각각 실행한다. `app.py`는 해당 모듈이 있을 때만 메뉴에 표시한다. 로컬 폴더에 아직 커밋하지 않은 나머지 기능도 들어 있으므로, 특정 커밋만의 동작을 확인하려면 해당 커밋을 별도 폴더에 체크아웃하거나 원격의 해당 커밋 내용으로 확인한다.

```bash
git add feature_estimate.py
git commit -m "feat: 가입 조건 6개로 예상 의료 청구액 조회 추가"
git push
```

```bash
git add feature_scenario.py
git commit -m "feat: 동일 조건에서 흡연 여부별 예측 청구액과 차이 비교"
git push
```

```bash
git add feature_budget.py
git commit -m "feat: 가상 예산의 부족 여유 동일 여부를 차액과 함께 표시"
git push
```

```bash
git add README.md docs plot_results.py tests
git commit -m "docs: 모델 재현 방법과 검증 사례 및 제출 안내 추가"
git push
git log --oneline -5
git status --short
```

본인이 모델을 수정·재학습했다면 `model.joblib`이 아니라 실제 파일명 `artifacts/insurance_model.joblib`과 `artifacts/metrics.json`을 함께 갱신한다. README·보고서·예제 테스트도 새 모델의 실측 결과에 맞춘다. 저장소 소유자 계정과 업로드 정책에 맞게 Git 인증을 진행한다.

## 3. 제출 직전 점검

- 로그아웃 상태에서도 저장소가 열리고 소스 파일이 보이는지 확인한다.
- GitHub `Commits`에서 세 기능의 변경과 메시지가 각각 보이는지 확인한다. 초기 커밋과 문서 커밋은 세 기능 커밋과 별개다.
- VS Code에서 `python app.py`와 `python -m unittest discover -s tests -v`를 실행한다. 지원 범위 밖 입력과 메뉴 `0`도 확인한다.
- 보고서에 공개 URL·학번·이름·실제 제출일을 입력하고 본인 Copilot 사용 기록을 완성한다. 공개 저장소에 보고서나 원본 CSV를 올릴 필요는 없다. Word 파일을 LMS에 제출한다.
- 과제 안내의 1차 제출일은 12월 4일이며, 연장 여부는 안내문이 아니라 실제 LMS 공지를 확인한다.
