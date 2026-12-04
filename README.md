# Insurance-Medical-Claim-Amount-Prediction-Comparison-Assistant
# 보험 의료 청구액 예측·비교 도우미

나이·성별·BMI·보험 적용 자녀 수·흡연 여부·미국 거주 권역을 입력하면 건강보험에 청구된 개인 의료비(`charges`, USD)를 추정하는 파이썬 CLI다. 하나의 저장 모델로 청구액 조회, 흡연 조건 비교, 가상 예산 점검을 제공한다. 실제 보험료, 자기부담금, 의료비 견적 또는 의료 조언이 아니다.

## 1. VS Code에서 실행

1. 이 폴더를 VS Code에서 열고 Python 확장과 Python Debugger 확장을 설치한다. Python 3.13 계열을 권장한다(검증: 3.13.14).
2. 통합 터미널에서 다음 명령을 실행한다. Windows에서 `python`이 인식되지 않으면 첫 명령을 `py -3.13 -m venv .venv`로 실행한다.

```bash
python -m venv .venv
```

- Windows PowerShell: `.\.venv\Scripts\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`
- PowerShell에서 활성화가 차단되면 활성화 대신 `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` 및 `.\.venv\Scripts\python.exe app.py`를 실행할 수 있다.

```bash
python -m pip install -r requirements.txt
python app.py
```

VS Code에서 `Python: Select Interpreter`로 `.venv`를 지정한다. 실행 및 디버그의 `보험 청구액: CLI 실행` 구성도 사용할 수 있다. 번들에 저장 모델이 있어 **CLI 실행에는 CSV나 재학습이 필요 없다.** `--model`에는 이 프로젝트에서 직접 만든 신뢰할 수 있는 파일만 지정한다. joblib 파일은 신뢰할 수 없는 출처에서 불러오면 안 된다.

## 2. 메뉴와 실행 예제

| 번호 | 기능 | 입력 → 결과 |
|---|---|---|
| 1 | 예상 의료 청구액 조회 | 6개 특성 → 청구액 1건 예측 |
| 2 | 흡연 여부별 가정 비교 | 흡연 여부를 제외한 5개 특성 → `no`/`yes` 각각 예측 및 `yes − no` 차이 |
| 3 | 예산 대비 차액 확인 | 6개 특성 및 가상 예산 → `예산 − 예측액` 기준 여유·부족·동일 표시 |
| 0 | 종료 | 메뉴를 닫음 |

입력 예: `40`세, `female`, BMI `29.5`, 자녀 `2`명, `no`, `southeast`. 1번은 **8,168.89 USD**다. 같은 특성으로 2번을 선택하면 비흡연 **8,168.89 USD**, 흡연 **21,734.58 USD**, 차이 **+13,565.69 USD**가 출력된다. 3번에 예산 `6000`을 입력하면 **2,168.89 USD 부족**이라고 표시한다. 흡연 비교에는 인과 해석을 적용할 수 없다. 가상 예산은 예측액과 동일한 청구 단위의 금액이며, 앱은 연간·월간 비용을 가정하지 않는다.

입력 범위: 나이 18–64세, BMI 15.96–53.13, 자녀 0–5명. 성별은 `female`/`male`, 흡연은 `no`/`yes`, 권역은 `northeast`, `northwest`, `southeast`, `southwest` 가운데 고른다. 범주 번호도 사용할 수 있다. 나이와 자녀 수는 정수, 예산은 0–1,000,000,000 USD의 수치다. 입력 내용은 파일로 저장하거나 전송하지 않는다.

## 3. 학습 재현 및 검증

첨부 원본 `insurance.csv`를 `data/insurance.csv`로 복사한다. 원본을 공개 저장소에 커밋하지 않도록 설정했다. 공개 배포본 링크와 원본 해시는 [데이터 안내](data/README.md)에 있다.

```bash
python train.py
python -m unittest discover -s tests -v
```

별도 경로를 쓰려면 `python train.py --data "경로/insurance.csv" --out artifacts`를 실행한다. 학습은 `artifacts/insurance_model.joblib`과 `artifacts/metrics.json`을 덮어쓴다. 아래 수치와 단위 테스트의 예제 금액은 제공된 원본과 기본 설정 기준이다. 다른 파일로 학습한 경우 같지 않을 수 있다.

- 원본 1,338행에서 완전 중복 1행을 제거해 1,337행을 사용했다. `smoker`로 층화해 학습 1,069행과 테스트 268행으로 나눴다(시드 42).
- 수치형 표준화와 범주형 원-핫 인코딩을 모델과 함께 파이프라인에 담았다. 학습 데이터에서만 5겹 교차검증과 그리드 탐색을 수행했다.

| 후보 모델 | 학습 5겹 평균 R² | 폴드 간 표준편차 |
|---|---:|---:|
| 평균 예측 기준선 | -0.0154 | 0.0141 |
| Ridge | 0.7225 | 0.0359 |
| Random Forest | 0.8408 | 0.0394 |
| Gradient Boosting | **0.8430** | 0.0363 |

최종 **Gradient Boosting**의 독립 테스트 결과: **R² 0.9207**, **MAE 2,118.53 USD**, **RMSE 3,380.65 USD**. 목표 `테스트 R² ≥ 0.85`를 충족했다. R²는 회귀 결정계수이지 맞힌 사람의 비율이 아니다. 교차검증 평균은 0.85를 밑돌았으므로 새로운 표본에서도 같은 성능을 보장하지 않는다. 비흡연 하위 집단의 테스트 R²가 0.5733인 점도 개인별 결과 해석에 주의해야 하는 이유다.

그림을 재생성하려면 CSV를 놓은 뒤 선택 의존성을 설치하고 실행한다.

```bash
python -m pip install matplotlib koreanize-matplotlib
python plot_results.py
```

## 4. 저장소 구조

```text
insurance-cost-cli/
├── .gitignore
├── .vscode/launch.json
├── README.md
├── requirements.txt
├── common.py, train.py, service.py, app.py
├── feature_estimate.py, feature_scenario.py, feature_budget.py
├── plot_results.py
├── artifacts/insurance_model.joblib, metrics.json
├── data/README.md
├── docs/SUBMISSION_GUIDE.md, docs/figures/*.png
└── tests/test_app.py
```

- `train.py`: 데이터 검증·분할·후보 모델 비교·최종 저장.
- `app.py`, `service.py`: 저장 모델을 한 번 불러와 입력 검증과 예측을 처리. 기능별 파일은 각자의 입력·출력을 담당한다.
- `artifacts/metrics.json`: CV 점수, 최적 파라미터, 테스트 오차, 하위 집단 점수, 원본 해시 및 학습 버전 정보.
- `tests/test_app.py`: 저장 모델, 메뉴 3개, 입력 오류·재입력, 누락 모델, EOF 등 7개 자동 검증.

## 5. 공개 저장소와 제출

[제출·Copilot 실습 안내](docs/SUBMISSION_GUIDE.md)에 기능별 커밋·푸시 절차, 확인 명령, Copilot 프롬프트와 작업 기록 예시가 있다. 세 기능을 하나의 커밋으로 올리지 않는다. 실제 공개 GitHub 주소가 생기면 Word 표지의 URL·학번·이름·제출일을 채우고, 본인이 수행한 Copilot 작업만 기록한 뒤 LMS에 제출한다. 개인정보가 들어간 Word 보고서는 공개 저장소가 아니라 LMS에 제출한다.

데이터 출처: [Medical Cost Personal Datasets (Kaggle)](https://www.kaggle.com/datasets/mirichoi0218/insurance), [CRAN 데이터 설명](https://search.r-project.org/CRAN/refmans/PPtreeregViz/html/insurance.html), [공개 CSV 참고본](https://raw.githubusercontent.com/stedy/Machine-Learning-with-R-datasets/master/insurance.csv).
