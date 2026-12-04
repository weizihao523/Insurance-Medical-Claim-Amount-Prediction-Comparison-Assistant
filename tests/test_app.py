"""Smoke tests for the real joblib pipeline and CLI behavior. """
import contextlib
import io
import json
import unittest
from unittest.mock import patch

from app import main
from common import ROOT
from service import Predictor, read_choice, read_number

PROFILE = ['40', 'female', '29.5', '2', 'no', 'southeast']


class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.predictor = Predictor()

    def cli(self, values):
        buf = io.StringIO()
        with patch('builtins.input', side_effect=values), contextlib.redirect_stdout(buf):
            code = main([])
        self.assertEqual(code, 0)
        return buf.getvalue()

    def test_actual_model_and_report(self):
        metrics = json.loads((ROOT / 'artifacts' / 'metrics.json').read_text(encoding='utf-8'))
        self.assertEqual(self.predictor.name, metrics['winner'])
        self.assertGreaterEqual(metrics['test']['r2'], metrics['target_r2'])
        self.assertEqual(metrics['train_rows'] + metrics['test_rows'], metrics['clean_rows'])

    def test_estimate(self):
        log = self.cli(['1', *PROFILE, '0'])
        self.assertIn('예상 의료 청구액: 8,168.89 USD', log)

    def test_scenario(self):
        log = self.cli(['2', *PROFILE[:4], PROFILE[-1], '0'])
        for expected in ('비흡연 가정: 8,168.89 USD', '21,734.58 USD', '+13,565.69 USD', '실제 절감액은 아닙니다'):
            self.assertIn(expected, log)

    def test_budget(self):
        for amount, expected in [('6000', '예산 부족(모델 기준): 2,168.89 USD'),
                                 ('10000', '예산 여유(모델 기준): 1,831.11 USD'),
                                 ('8168.89', '예산과 예상 청구액이 같습니다.')]:
            with self.subTest(amount=amount):
                self.assertIn(expected, self.cli(['3', *PROFILE, amount, '0']))

    def test_input_reprompt_and_menu(self):
        buf = io.StringIO()
        with patch('builtins.input', side_effect=['nan', 'inf', '65', '40']), contextlib.redirect_stdout(buf):
            self.assertEqual(read_number('나이', 18, 64, integer=True), 40)
        self.assertEqual(buf.getvalue().count('다시 입력'), 3)
        with patch('builtins.input', side_effect=['unknown', '2']), contextlib.redirect_stdout(buf):
            self.assertEqual(read_choice('흡연', 'smoker'), 'yes')
        self.assertIn('표시된 메뉴 번호', self.cli(['9', '0']))

    def test_missing_model(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(main(['--model', str(ROOT / 'missing.joblib')]), 1)
        self.assertIn('모델이 없습니다', buf.getvalue())

    def test_eof(self):
        buf = io.StringIO()
        with patch('builtins.input', side_effect=EOFError), contextlib.redirect_stdout(buf):
            self.assertEqual(main([]), 0)
        self.assertIn('종료합니다', buf.getvalue())


if __name__ == '__main__':
    unittest.main()
