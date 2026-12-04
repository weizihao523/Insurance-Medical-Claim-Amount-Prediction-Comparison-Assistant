"""Trusted-model loading, input validation, and inference for the local CLI. """
import math
from pathlib import Path

import joblib
import pandas as pd
import sklearn

from common import CATEGORIES, FEATURES, ROOT


class Predictor:
    def __init__(self, path=ROOT / 'artifacts' / 'insurance_model.joblib'):
        # joblib uses pickle. Load only the artifact shipped here or generated locally.
        path = Path(path)
        if not path.is_file():
            raise FileNotFoundError('모델이 없습니다. 프로젝트 폴더에서 python train.py를 먼저 실행하세요.')
        bundle = joblib.load(path)
        if bundle['sklearn_version'] != sklearn.__version__:
            raise ValueError(f"scikit-learn {bundle['sklearn_version']}이 필요합니다. requirements.txt를 설치하세요.")
        self.pipeline = bundle['pipeline']
        self.bounds = bundle['bounds']
        self.name = bundle['model_name']

    def predict(self, profile):
        frame = pd.DataFrame([profile], columns=FEATURES)
        value = float(self.pipeline.predict(frame)[0])
        if not math.isfinite(value):
            raise ValueError('유효한 예측값을 계산하지 못했습니다.')
        return round(max(0.0, value), 2)


def read_number(label, low, high, *, integer=False):
    conv = int if integer else float
    while True:
        right = f'~{high:,.12g}' if high is not None else ' 이상'
        text = input(f'{label} ({low:g}{right}): ').strip()
        try:
            number = conv(text)
            if math.isfinite(number) and number >= low and (high is None or number <= high):
                return number
        except (ValueError, OverflowError):
            pass
        print('입력 범위와 형식을 확인하고 다시 입력하세요.')


def read_choice(label, key):
    options = CATEGORIES[key]
    while True:
        display = ' / '.join(f'{i}: {v}' for i, v in enumerate(options, 1))
        value = input(f'{label} ({display}): ').strip().lower()
        if value in options:
            return value
        if value in {str(i) for i in range(1, len(options) + 1)}:
            return options[int(value) - 1]
        print('목록에서 번호 또는 영문 값을 입력하세요.')


def read_profile(bounds, *, include_smoker=True):
    profile = {
        'age': read_number('나이(세)', *bounds['age'], integer=True),
        'sex': read_choice('성별(데이터 범주)', 'sex'),
        'bmi': read_number('BMI(kg/m²)', *bounds['bmi']),
        'children': read_number('보험 적용 자녀 수(명)', *bounds['children'], integer=True),
    }
    if include_smoker:
        profile['smoker'] = read_choice('흡연 여부', 'smoker')
    profile['region'] = read_choice('미국 거주 권역', 'region')
    return profile


def money(value):
    return f'{value:,.2f} USD'
