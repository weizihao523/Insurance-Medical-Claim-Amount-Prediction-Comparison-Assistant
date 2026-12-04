"""Train and evaluate a regression pipeline; no interactive application code. """
import argparse
import hashlib
import json
import platform
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, KFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from common import ROOT, NUMERIC, CATEGORIES, FEATURES

SEED = 42
TARGET = 'charges'


def load_data(path):
    raw = pd.read_csv(path)
    if set(raw.columns) != set([*FEATURES, TARGET]):
        raise ValueError(f'CSV 열은 {[*FEATURES, TARGET]}이어야 합니다.')
    for col in (*NUMERIC, TARGET):
        raw[col] = pd.to_numeric(raw[col], errors='raise')
    for col, values in CATEGORIES.items():
        raw[col] = raw[col].str.strip().str.lower()
        if not raw[col].isin(values).all():
            raise ValueError(f'{col}: 누락되었거나 지원하지 않는 범주가 있습니다.')
    if not np.isfinite(raw[[*NUMERIC, TARGET]].to_numpy(dtype=float)).all():
        raise ValueError('수치 변수에 결측값 또는 무한대가 있습니다.')
    for col in ('age', 'children'):
        if not ((raw[col] % 1 == 0) & (raw[col] >= 0)).all():
            raise ValueError(f'{col}: 0 이상의 정수가 필요합니다.')
    if not ((raw['bmi'] > 0) & (raw[TARGET] >= 0)).all():
        raise ValueError('BMI는 양수, 청구액은 0 이상이어야 합니다.')
    clean = raw.drop_duplicates().reset_index(drop=True)
    return raw, clean


def pipeline(estimator):
    prep = ColumnTransformer([
        ('numeric', StandardScaler(), list(NUMERIC)),
        ('categorical', OneHotEncoder(handle_unknown='ignore', sparse_output=False), list(CATEGORIES)),
    ])
    return Pipeline([('prep', prep), ('model', estimator)])


def search_models(x, y):
    cv = KFold(n_splits=5, shuffle=True, random_state=SEED)
    specs = [
        ('Dummy', DummyRegressor(strategy='mean'), {}),
        ('Ridge', Ridge(), {'alpha': [0.1, 1.0, 10.0, 100.0]}),
        ('Random Forest', RandomForestRegressor(n_estimators=200, random_state=SEED),
         {'max_depth': [3, 5, 7], 'min_samples_leaf': [3, 8]}),
        ('Gradient Boosting', GradientBoostingRegressor(random_state=SEED),
         {'loss': ['squared_error', 'huber'], 'n_estimators': [80, 140],
          'learning_rate': [0.03, 0.05], 'max_depth': [2, 3], 'min_samples_leaf': [12]}),
    ]
    fitted, comparison = {}, []
    for name, est, params in specs:
        search = GridSearchCV(pipeline(est), {f'model__{k}': v for k, v in params.items()},
                              scoring='r2', cv=cv, n_jobs=1, error_score='raise')
        search.fit(x, y)
        idx = search.best_index_
        comparison.append({'model': name, 'cv_r2_mean': float(search.best_score_),
                           'cv_r2_std': float(search.cv_results_['std_test_score'][idx]),
                           'cv_fold_r2': [float(search.cv_results_[f'split{i}_test_score'][idx]) for i in range(5)],
                           'params': {k.split('__')[1]: v for k, v in search.best_params_.items()}})
        fitted[name] = search.best_estimator_
    return fitted, comparison


def evaluate(y, pred):
    return {'r2': float(r2_score(y, pred)), 'mae': float(mean_absolute_error(y, pred)),
            'rmse': float(np.sqrt(mean_squared_error(y, pred)))}


def train(csv_path, out):
    raw, clean = load_data(csv_path)
    tr, te = train_test_split(clean, test_size=0.20, random_state=SEED, stratify=clean['smoker'])
    x_tr, y_tr = tr[list(FEATURES)], tr[TARGET]
    x_te, y_te = te[list(FEATURES)], te[TARGET]
    fitted, comparison = search_models(x_tr, y_tr)
    winner = max(comparison, key=lambda row: row['cv_r2_mean'])['model']
    estimator = fitted[winner]
    pred = estimator.predict(x_te)
    versions = {'python': platform.python_version(), 'scikit-learn': sklearn.__version__,
                'pandas': pd.__version__, 'numpy': np.__version__, 'joblib': joblib.__version__}
    bounds = {k: [float(x_tr[k].min()), float(x_tr[k].max())] for k in NUMERIC}
    metrics = {
        'data_sha256': hashlib.sha256(csv_path.read_bytes()).hexdigest(),
        'raw_rows': len(raw), 'clean_rows': len(clean), 'duplicates_removed': len(raw) - len(clean),
        'missing_by_column': {k: int(v) for k, v in raw.isna().sum().items()},
        'train_rows': len(tr), 'test_rows': len(te), 'seed': SEED, 'target_r2': 0.85,
        'selection_metric': 'mean 5-fold CV R² on training only', 'winner': winner,
        'cv': comparison, 'test': evaluate(y_te, pred), 'bounds': bounds,
        'train_charge_summary': {k: float(v) for k, v in y_tr.describe().items()},
        'train_smoker_summary': tr.groupby('smoker')[TARGET].agg(['count', 'mean', 'median']).to_dict('index'),
        'test_by_smoker': {k: {'n': int(mask.sum()), **evaluate(y_te[mask], pred[mask.to_numpy()])}
                           for k in CATEGORIES['smoker'] for mask in [x_te['smoker'].eq(k)]},
        'versions': versions,
    }
    metrics['target_met'] = metrics['test']['r2'] >= metrics['target_r2']
    out.mkdir(parents=True, exist_ok=True)
    joblib.dump({'pipeline': estimator, 'bounds': bounds, 'model_name': winner,
                 'sklearn_version': sklearn.__version__}, out / 'insurance_model.joblib', compress=3)
    (out / 'metrics.json').write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"최종 모델: {winner} | 테스트 n={len(te)} | R²={metrics['test']['r2']:.4f} | "
          f"MAE={metrics['test']['mae']:,.2f} USD | RMSE={metrics['test']['rmse']:,.2f} USD")
    print(f"목표 R² ≥ 0.85: {'충족' if metrics['target_met'] else '미충족'} | 저장 위치: {out}")
    return metrics


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=ROOT / 'data' / 'insurance.csv')
    parser.add_argument('--out', type=Path, default=ROOT / 'artifacts')
    args = parser.parse_args()
    try:
        train(args.data, args.out)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'학습 실패: {exc}\n')
