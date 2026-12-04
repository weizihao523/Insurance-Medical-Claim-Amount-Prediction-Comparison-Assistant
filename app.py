"""Run the Korean-language insurance charge CLI using the saved model. """
import argparse
from importlib import import_module
from pathlib import Path

from common import ROOT
from service import Predictor

MENU = {
    '1': ('예상 의료 청구액 조회', 'feature_estimate'),
    '2': ('흡연 여부별 가정 비교', 'feature_scenario'),
    '3': ('예산 대비 차액 확인', 'feature_budget'),
}


def main(argv=None):
    parser = argparse.ArgumentParser(description='보험 의료 청구액 예측·비교 도우미')
    parser.add_argument('--model', default=ROOT / 'artifacts' / 'insurance_model.joblib', type=Path,
                        help='이 프로젝트에서 생성한 신뢰할 수 있는 joblib 파일 경로')
    args = parser.parse_args(argv)
    try:
        predictor = Predictor(args.model)
    except (OSError, ValueError, KeyError) as exc:
        print(f'시작 실패: {exc}')
        return 1
    # Only known features are considered. This also permits independent feature commits.
    available = {k: (title, import_module(module).run)
                 for k, (title, module) in MENU.items() if (ROOT / f'{module}.py').is_file()}
    print(f'보험 의료 청구액 예측·비교 도우미 | {predictor.name}')
    print('교육용 추정치입니다. 실제 보험료·의료비 견적이나 의료 조언이 아닙니다.')
    try:
        while True:
            print()
            for key, (title, _) in available.items():
                print(f'{key}. {title}')
            print('0. 종료')
            key = input('메뉴 선택: ').strip()
            if key == '0':
                break
            if key not in available:
                print('표시된 메뉴 번호를 입력하세요.')
                continue
            try:
                available[key][1](predictor)
            except ValueError as exc:
                print(f'계산 실패: {exc}')
    except (EOFError, KeyboardInterrupt):
        print()
    print('종료합니다.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
