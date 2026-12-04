"""Feature 3: compare an estimated charge to the user's hypothetical budget. """
from service import money, read_number, read_profile


def run(predictor):
    profile = read_profile(predictor.bounds)
    budget = round(read_number('동일 청구 건에 대한 가상 예산(USD)', 0, 1_000_000_000), 2)
    predicted = predictor.predict(profile)
    delta = round(budget - predicted, 2)
    print(f'예산: {money(budget)} | 예상 청구액: {money(predicted)}')
    if delta < 0:
        print(f'예산 부족(모델 기준): {money(-delta)}')
    elif delta > 0:
        print(f'예산 여유(모델 기준): {money(delta)}')
    else:
        print('예산과 예상 청구액이 같습니다.')
    print('추정치와 예산의 비교이며, 실제 청구액을 보장하지 않습니다.')
