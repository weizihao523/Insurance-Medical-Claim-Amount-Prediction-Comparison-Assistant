"""Feature 2: predict two scenarios while changing only smoker. """
from service import money, read_profile


def run(predictor):
    profile = read_profile(predictor.bounds, include_smoker=False)
    no = predictor.predict({**profile, 'smoker': 'no'})
    yes = predictor.predict({**profile, 'smoker': 'yes'})
    print(f'비흡연 가정: {money(no)}')
    print(f'흡연 가정:   {money(yes)}')
    print(f'차이(흡연 − 비흡연): {yes - no:+,.2f} USD')
    print('흡연 변수만 바꾼 모델 비교이며, 금연에 따른 실제 절감액은 아닙니다.')
