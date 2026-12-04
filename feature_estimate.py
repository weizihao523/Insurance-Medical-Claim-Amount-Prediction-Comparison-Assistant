"""Feature 1: predict the amount for one profile. """
from service import money, read_profile


def run(predictor):
    profile = read_profile(predictor.bounds)
    print(f'예상 의료 청구액: {money(predictor.predict(profile))}')
