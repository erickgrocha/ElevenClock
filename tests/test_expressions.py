import datetime
import sys
import unittest
from pathlib import Path

ELEVENCLOCK_DIR = Path(__file__).resolve().parent.parent / "elevenclock"
if str(ELEVENCLOCK_DIR) not in sys.path:
    sys.path.insert(0, str(ELEVENCLOCK_DIR))

import expression_utils


class TestEvaluateSimpleExpression(unittest.TestCase):
    def test_single_addition_and_subtraction(self):
        self.assertEqual(expression_utils.evaluate_simple_expression("10-1"), 9)
        self.assertEqual(expression_utils.evaluate_simple_expression("09+1"), 10)
        self.assertEqual(expression_utils.evaluate_simple_expression("100 - 1"), 99)

    def test_multiple_operations_left_to_right(self):
        self.assertEqual(expression_utils.evaluate_simple_expression("10+2-1"), 11)
        self.assertEqual(expression_utils.evaluate_simple_expression("05-2+4-1"), 6)


# Testes relacionados à correção da issue #1399 (preservação de zeros à esquerda em offsets)
class TestIssue1399WeekAndZeroPaddingOffsets(unittest.TestCase):
    def test_week_transition_two_to_one_digit_preserves_leading_zero(self):
        # 2025-03-10 -> %W is "10", %y is "25", %w is "1"
        ts = datetime.datetime(2025, 3, 10, 10, 15, 30).timestamp()
        self.assertEqual(
            expression_utils.evaluate_expression_string(ts, "%y{%W-1}.%w"),
            "2509.1",
        )
        self.assertEqual(
            expression_utils.evaluate_expression_string(ts, "{%W-9}"),
            "01",
        )
        self.assertEqual(
            expression_utils.evaluate_expression_string(ts, "{%W-10}"),
            "00",
        )

    def test_week_transition_one_to_two_digits_does_not_add_extra_zero(self):
        # 2025-03-03 -> %W is "09"
        ts = datetime.datetime(2025, 3, 3, 9, 5, 4).timestamp()
        self.assertEqual(
            expression_utils.evaluate_expression_string(ts, "{%W+1}"),
            "10",
        )
        self.assertEqual(
            expression_utils.evaluate_expression_string(ts, "%y{%W+1}.%w"),
            "2510.1",
        )

    def test_week_zero_and_iso_and_sunday_weeks(self):
        # 2025-01-01 -> %W="00", %U="00", %V="01"
        ts_jan1 = datetime.datetime(2025, 1, 1, 9, 5, 4).timestamp()
        self.assertEqual(expression_utils.evaluate_expression_string(ts_jan1, "{%W+1}"), "01")
        self.assertEqual(expression_utils.evaluate_expression_string(ts_jan1, "{%U+1}"), "01")
        self.assertEqual(expression_utils.evaluate_expression_string(ts_jan1, "{%V+9}"), "10")

        # 2025-01-06 -> %V="02"
        ts_jan6 = datetime.datetime(2025, 1, 6, 9, 5, 4).timestamp()
        self.assertEqual(expression_utils.evaluate_expression_string(ts_jan6, "{%V-1}"), "01")

    def test_three_and_four_digit_specifiers(self):
        # 2025-04-10 -> day 100 (%j="100")
        ts_100 = datetime.datetime(2025, 4, 10, 8, 4, 9).timestamp()
        self.assertEqual(expression_utils.evaluate_expression_string(ts_100, "{%j-1}"), "099")
        self.assertEqual(expression_utils.evaluate_expression_string(ts_100, "{%j-95}"), "005")
        self.assertEqual(expression_utils.evaluate_expression_string(ts_100, "{%Y+1}"), "2026")

        # 2025-01-09 -> day 9 (%j="009")
        ts_9 = datetime.datetime(2025, 1, 9, 23, 59, 1).timestamp()
        self.assertEqual(expression_utils.evaluate_expression_string(ts_9, "{%j+1}"), "010")
        self.assertEqual(expression_utils.evaluate_expression_string(ts_9, "{%j+91}"), "100")

    def test_other_two_digit_time_and_date_specifiers(self):
        ts = datetime.datetime(2005, 10, 10, 10, 9, 9).timestamp()
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%H-1}"), "09")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%I-1}"), "09")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%M+1}"), "10")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%S+1}"), "10")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%d-1}"), "09")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%m-1}"), "09")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%y+5}"), "10")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%y-1}"), "04")

    def test_non_padded_specifiers_remain_unpadded(self):
        # Windows CRT %# removes leading zero; %w/%u are single-digit
        ts = datetime.datetime(2025, 3, 10, 10, 15, 30).timestamp()
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%#W-1}"), "9")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%#H-1}"), "9")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%#d-1}"), "9")

        ts_sat = datetime.datetime(2025, 3, 8, 12, 0, 0).timestamp()
        self.assertEqual(expression_utils.evaluate_expression_string(ts_sat, "{%w+1}"), "7")
        self.assertEqual(expression_utils.evaluate_expression_string(ts_sat, "{%u-1}"), "5")

    def test_multiple_operations_in_custom_offset(self):
        ts = datetime.datetime(2025, 3, 10, 10, 5, 4).timestamp()
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%W+2-1}"), "11")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%W-3+2}"), "09")

    def test_numeric_literals_and_negative_results(self):
        ts = datetime.datetime(2025, 1, 6, 9, 5, 4).timestamp()
        # Literal without leading zero stays unpadded
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{10-1}"), "9")
        # Literal with leading zero keeps width without producing "010"
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{08+1}"), "09")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{09+1}"), "10")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{005+1}"), "006")
        # Negative result never renders as "0-3"
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{%W-4}"), "-3")
        self.assertEqual(expression_utils.evaluate_expression_string(ts, "{01-4}"), "-3")


class TestSecHairsecOffsetAndErrors(unittest.TestCase):
    def test_sec_offset_blocks_and_internet_time_offset(self):
        ts = datetime.datetime(2025, 3, 10, 9, 30, 0).timestamp()
        # ({sec+3600}) shifts timestamp +3600s -> 10:30, while main uses ts - offset
        res = expression_utils.evaluate_expression_string(
            ts, "(%H:%M {sec+3600}) | %H:%M | {%W-1}", offset=60
        )
        self.assertEqual(res, "10:30  | 09:29 | 09")

    def test_hairsec_placeholder_preserved(self):
        ts = datetime.datetime(2025, 3, 10, 9, 5, 1).timestamp()
        res = expression_utils.evaluate_expression_string(ts, "%H:%M:%Shairsec\n%d/%m/%Y")
        self.assertEqual(res, "09:05:01hairsec\n10/03/2025")

    def test_non_math_braces_and_invalid_formats(self):
        ts = datetime.datetime(2025, 3, 10, 9, 5, 4).timestamp()
        self.assertEqual(
            expression_utils.evaluate_expression_string(ts, "{abc} {} {foo %H}"),
            "{abc} {} {foo 09}",
        )
        with self.assertRaises(ValueError):
            expression_utils.evaluate_expression_string(ts, "{%Q+1}")
        with self.assertRaises(ValueError):
            expression_utils.evaluate_expression_string(ts, "{%-W+1}")


# Testes de regressão para formatos personalizados complexos sem offsets
class TestComplexCustomFormatsRegressionWithoutOffsets(unittest.TestCase):
    def test_multiline_html_and_css_tags_without_offsets(self):
        dt = datetime.datetime(2025, 3, 10, 9, 5, 4)
        ts = dt.timestamp()
        fmt = (
            '<p style="line-height:0.9"><span>'
            '<b>%H:%M:%S</b><br>'
            '<span style="color: red">%a %#d %b</span><br>'
            '(W%W) %d/%m/%Y'
            '</span></p>'
        )
        self.assertEqual(
            expression_utils.evaluate_expression_string(ts, fmt),
            dt.strftime(fmt),
        )

    def test_escaped_percent_signs_and_mixed_text_without_offsets(self):
        dt = datetime.datetime(2025, 1, 6, 14, 3, 9)
        ts = dt.timestamp()
        fmt = "CPU 100%% | %H:%M\nWeek %W / ISO %V\n{%%W+1} {status:ok}"
        expected = dt.strftime("CPU 100%% | %H:%M\nWeek %W / ISO %V\n{%%W+1} {status:ok}")
        self.assertEqual(
            expression_utils.evaluate_expression_string(ts, fmt),
            expected,
        )

    def test_complex_format_with_sec_block_and_html_without_arithmetic_offsets(self):
        ts = datetime.datetime(2025, 6, 15, 23, 45, 12).timestamp()
        fmt = (
            '<span style="color: #00ff00">UTC+1: (%H:%M {sec+3600})</span>\n'
            'Local: %H:%M:%S\n'
            '%A, %#d %B %Y'
        )
        dt_local = datetime.datetime.fromtimestamp(ts)
        dt_plus = datetime.datetime.fromtimestamp(ts + 3600)
        expected = (
            f'<span style="color: #00ff00">UTC+1: {dt_plus.strftime("%H:%M ")}</span>\n'
            f'Local: {dt_local.strftime("%H:%M:%S")}\n'
            f'{dt_local.strftime("%A, %#d %B %Y")}'
        )
        self.assertEqual(
            expression_utils.evaluate_expression_string(ts, fmt),
            expected,
        )

    def test_unpadded_and_text_specifiers_together_without_offsets(self):
        dt = datetime.datetime(2025, 1, 1, 0, 5, 9)
        ts = dt.timestamp()
        fmt = "%#H:%M:%S\n%#d/%#m/%Y\nDay %#j (W%W)"
        self.assertEqual(
            expression_utils.evaluate_expression_string(ts, fmt),
            dt.strftime(fmt),
        )


if __name__ == "__main__":
    unittest.main()
