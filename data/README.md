# 데이터 준비

재학습 또는 그림 재생성에만 필요하다. CLI는 저장 모델만으로 실행된다.

1. 과제 작업에 사용한 `insurance.csv` 원본을 이 폴더에 `insurance.csv`라는 이름으로 놓는다.
2. 새로 받는 경우 [Medical Cost Personal Datasets](https://www.kaggle.com/datasets/mirichoi0218/insurance) 또는 [공개 CSV 참고본](https://raw.githubusercontent.com/stedy/Machine-Learning-with-R-datasets/master/insurance.csv)을 확인한다. 보고서 수치는 제출자가 제공한 파일에 근거하며, 공개본의 완전 일치 여부 및 배포 조건은 사용자가 확인한다. 파일 작성 방식(줄바꿈 등)이 달라지면 내용이 같더라도 바이트 해시가 다를 수 있다.
3. 원본 대조가 필요하면 프로젝트 최상위에서 다음을 실행한다.

```bash
python -c "from pathlib import Path; import hashlib; print(hashlib.sha256(Path('data/insurance.csv').read_bytes()).hexdigest())"
```

학습에 사용한 파일 SHA-256: `388eff679557d08ac19f463d025de5e0b4adc482537c8456d19934d78621fd47`. 원본 1,338행, 결측 0, 완전 중복 1행이다. 헤더는 `age,sex,bmi,children,smoker,region,charges`다. 원본 파일은 재배포 조건을 단정하지 않기 위해 공개 저장소에서 제외한다(`.gitignore`).

열 정의: [CRAN `insurance` 문서](https://search.r-project.org/CRAN/refmans/PPtreeregViz/html/insurance.html). `charges`는 건강보험에 청구된 의료비로, 보험 가입에 내는 보험료가 아니다. 
