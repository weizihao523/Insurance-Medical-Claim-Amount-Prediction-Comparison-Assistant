"""Column names and CLI vocabulary shared by training and prediction. """
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NUMERIC = ('age', 'bmi', 'children')
CATEGORIES = {
    'sex': ('female', 'male'),
    'smoker': ('no', 'yes'),
    'region': ('northeast', 'northwest', 'southeast', 'southwest'),
}
FEATURES = ('age', 'sex', 'bmi', 'children', 'smoker', 'region')
