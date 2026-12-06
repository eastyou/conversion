# -*- coding: utf-8 -*-
"""conversion 的单元测试（仅用 unittest，产物写临时目录）。"""

import contextlib
import html.parser
import io
import os
import shutil
import sys
import tempfile
import unittest
from typing import List, Optional, Tuple

import conversion
from conversion.cli import main
from conversion.core import (
    Question, QuizItem, find_conversions, make_questions, make_quiz,
    normalize_word, transform_info)
from conversion.data import PAIRS, RULES, Pair
from conversion.render import render_cards, render_demo, render_sheet


class HtmlParseCheck(html.parser.HTMLParser):
    """用 html.parser 解析 HTML 并统计标签，用于验证输出可解析。"""

    def __init__(self) -> None:
        html.parser.HTMLParser.__init__(self)
        self.tags: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        self.tags.append(tag)


def _assert_html_parses(test: unittest.TestCase, text: str) -> None:
    """断言文本可被 html.parser 正常解析且包含标签。"""
    parser = HtmlParseCheck()
    parser.feed(text)
    parser.close()
    test.assertTrue(len(parser.tags) > 0, "HTML 中没有解析出任何标签")


def _run_cli(args: List[str]) -> Tuple[int, str, str]:
    """直接调用 main，捕获 stdout/stderr 与退出码。"""
    out: io.StringIO = io.StringIO()
    err: io.StringIO = io.StringIO()
    code: int = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = main(args)
        except SystemExit as exc:  # argparse 参数错误
            code = int(exc.code)
    return code, out.getvalue(), err.getvalue()


class TempDirMixin:
    """提供临时目录管理的混入类。"""

    def setUp(self) -> None:
        self.tmp_dir: str = tempfile.mkdtemp(prefix="conversion_test_")
        self.addCleanup(shutil.rmtree, self.tmp_dir, ignore_errors=True)

    def tmp_path(self, name: str = "out.html") -> str:
        return os.path.join(self.tmp_dir, name)


class TestDataValidation(unittest.TestCase):
    """内置数据校验：数量、原词唯一、字段非空、规则覆盖。"""

    def test_at_least_30_pairs(self) -> None:
        self.assertGreaterEqual(len(PAIRS), 30)

    def test_pairs_words_unique(self) -> None:
        names: List[str] = [p.word for p in PAIRS]
        self.assertEqual(len(names), len(set(names)))

    def test_pairs_fields_nonempty(self) -> None:
        for p in PAIRS:
            for field in ("word", "word_pos", "converted", "converted_pos", "rule", "example"):
                value: str = getattr(p, field)
                self.assertIsInstance(value, str)
                self.assertTrue(value.strip(), "字段 %s 为空：%s" % (field, p.word))

    def test_at_least_8_rules(self) -> None:
        self.assertGreaterEqual(len(RULES), 8)

    def test_rules_fields_nonempty(self) -> None:
        for r in RULES:
            for field in ("suffix", "category", "from_pos", "to_pos", "example"):
                value: str = getattr(r, field)
                self.assertIsInstance(value, str)
                self.assertTrue(value.strip(), "规则字段 %s 为空：%s" % (field, r.suffix))

    def test_cover_verb_to_noun_suffixes(self) -> None:
        converted: set = {p.converted for p in PAIRS}
        for word in ("action", "movement", "teacher", "swimming", "invention"):
            self.assertIn(word, converted, "缺少动词→名词转换：%s" % word)

    def test_cover_noun_to_adj_suffixes(self) -> None:
        converted: set = {p.converted for p in PAIRS}
        for word in ("beautiful", "dangerous", "rainy", "natural", "helpful"):
            self.assertIn(word, converted, "缺少名词→形容词转换：%s" % word)

    def test_cover_verb_to_adj_suffixes(self) -> None:
        converted: set = {p.converted for p in PAIRS}
        for word in ("enjoyable", "creative", "comfortable", "impressive"):
            self.assertIn(word, converted, "缺少动词→形容词转换：%s" % word)

    def test_cover_adj_to_adv_suffixes(self) -> None:
        converted: set = {p.converted for p in PAIRS}
        for word in ("quickly", "happily", "carefully", "slowly", "loudly"):
            self.assertIn(word, converted, "缺少形容词→副词转换：%s" % word)

    def test_cover_irregular_good_well(self) -> None:
        pairs_by_word: dict = {p.word: p for p in PAIRS}
        self.assertEqual(pairs_by_word["good"].converted, "well")

    def test_required_words_included(self) -> None:
        names: set = {p.word for p in PAIRS}
        required: List[str] = [
            "act", "move", "teach", "play", "swim", "read",
            "beauty", "danger", "rain", "nature", "sun",
            "enjoy", "create", "quick", "happy", "careful",
            "good", "man", "child",
        ]
        for name in required:
            self.assertIn(name, names, "缺少规定原词：%s" % name)

    def test_examples_contain_converted_word(self) -> None:
        for p in PAIRS:
            self.assertIn(p.converted, p.example, "例句不含转换后词：%s" % p.word)

    def test_rules_cover_common_suffixes(self) -> None:
        suffixes: List[str] = [r.suffix for r in RULES]
        for suffix in ("-tion", "-ment", "-er", "-ing", "-ful", "-ous", "-y", "-al", "-able", "-ive", "-ly"):
            self.assertIn(suffix, suffixes, "规则表缺少后缀：%s" % suffix)

    def test_rules_categories_valid(self) -> None:
        for r in RULES:
            self.assertIn(r.category, ("加后缀", "去字母", "不规则"))

    def test_rules_has_irregular_entry(self) -> None:
        categories: set = {r.category for r in RULES}
        self.assertIn("不规则", categories)

    def test_pair_positions_valid(self) -> None:
        positions: List[str] = ["动词", "名词", "形容词", "副词", "名词复数"]
        for p in PAIRS:
            self.assertIn(p.word_pos, positions, "原词性非法：%s" % p.word)
            self.assertIn(p.converted_pos, positions, "转换后词性非法：%s" % p.word)


class TestNormalize(unittest.TestCase):
    """normalize_word 的边界与错误处理。"""

    def test_normalize_strips_spaces(self) -> None:
        self.assertEqual(normalize_word("  act  "), "act")

    def test_normalize_known_word_ok(self) -> None:
        self.assertEqual(normalize_word("beauty"), "beauty")
        self.assertEqual(normalize_word("good"), "good")

    def test_normalize_case_insensitive(self) -> None:
        self.assertEqual(normalize_word("Act"), "act")
        self.assertEqual(normalize_word("BEAUTY"), "beauty")

    def test_normalize_empty_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_word("")

    def test_normalize_whitespace_only_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_word("   ")

    def test_normalize_non_string_raises(self) -> None:
        with self.assertRaises(ValueError):
            normalize_word(123)  # type: ignore[arg-type]

    def test_normalize_non_alpha_raises(self) -> None:
        for bad in ("act1", "act!", "动作", "act-ing"):
            with self.assertRaises(ValueError):
                normalize_word(bad)


class TestFind(unittest.TestCase):
    """find_conversions 的查询与错误处理。"""

    def test_find_act_returns_conversions(self) -> None:
        pairs: List[Pair] = find_conversions("act")
        self.assertGreaterEqual(len(pairs), 1)

    def test_find_act_includes_action(self) -> None:
        converted: List[str] = [p.converted for p in find_conversions("act")]
        self.assertIn("action", converted)

    def test_find_act_includes_actor(self) -> None:
        converted: List[str] = [p.converted for p in find_conversions("act")]
        self.assertIn("actor", converted)

    def test_find_returns_main_pair_fields(self) -> None:
        pairs: List[Pair] = find_conversions("beauty")
        main_pair: Pair = pairs[0]
        self.assertEqual(main_pair.word, "beauty")
        self.assertEqual(main_pair.converted, "beautiful")
        self.assertEqual(main_pair.converted_pos, "形容词")
        self.assertTrue(main_pair.example.strip())

    def test_find_unknown_raises(self) -> None:
        with self.assertRaises(ValueError):
            find_conversions("zzzz")

    def test_find_unknown_message_lists_at_least_5(self) -> None:
        try:
            find_conversions("zzzz")
        except ValueError as exc:
            message: str = str(exc)
            self.assertIn("可选词", message)
            for name in PAIRS[:5]:
                self.assertIn(name.word, message)
        else:
            self.fail("应当抛出 ValueError")

    def test_find_case_insensitive(self) -> None:
        pairs: List[Pair] = find_conversions("ACT")
        self.assertEqual(pairs[0].converted, "action")

    def test_find_beauty_extra(self) -> None:
        converted: List[str] = [p.converted for p in find_conversions("beauty")]
        self.assertIn("beautify", converted)

    def test_find_simple_word_single_pair(self) -> None:
        pairs: List[Pair] = find_conversions("rain")
        self.assertEqual(len(pairs), 1)
        self.assertEqual(pairs[0].converted, "rainy")


class TestTransform(unittest.TestCase):
    """transform_info 的三元组输出。"""

    def test_transform_returns_three_items(self) -> None:
        result: Tuple[str, str, str] = transform_info("beauty")
        self.assertEqual(len(result), 3)

    def test_transform_rule_has_arrow(self) -> None:
        rule, _, _ = transform_info("beauty")
        self.assertIn("→", rule)
        self.assertIn("beautiful", rule)

    def test_transform_explanation_mentions_rule(self) -> None:
        _, explanation, _ = transform_info("beauty")
        self.assertIn("beautiful", explanation)
        self.assertIn("名词", explanation)

    def test_transform_example_matches(self) -> None:
        _, _, example = transform_info("beauty")
        self.assertIn("beautiful", example)

    def test_transform_unknown_raises(self) -> None:
        with self.assertRaises(ValueError):
            transform_info("xyzabc")

    def test_transform_beauty_rule(self) -> None:
        rule, _, _ = transform_info("beauty")
        self.assertEqual(rule, "beauty → beautiful")

    def test_transform_case_insensitive(self) -> None:
        rule, _, _ = transform_info("BEAUTY")
        self.assertEqual(rule, "beauty → beautiful")


class TestMakeQuiz(unittest.TestCase):
    """四选一测验：数量、种子、选项质量。"""

    def test_quiz_count_one(self) -> None:
        items: List[QuizItem] = make_quiz(1, 7)
        self.assertEqual(len(items), 1)

    def test_quiz_count_thirty(self) -> None:
        items: List[QuizItem] = make_quiz(30, 7)
        self.assertEqual(len(items), 30)

    def test_quiz_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(0, 1)

    def test_quiz_count_thirty_one_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(31, 1)

    def test_quiz_count_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(-3, 1)

    def test_quiz_count_float_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5.0, 1)  # type: ignore[arg-type]

    def test_quiz_count_bool_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(True, 1)  # type: ignore[arg-type]

    def test_quiz_seed_reproducible(self) -> None:
        a: List[QuizItem] = make_quiz(10, 42)
        b: List[QuizItem] = make_quiz(10, 42)
        self.assertEqual(a, b)

    def test_quiz_seed_zero(self) -> None:
        items: List[QuizItem] = make_quiz(5, 0)
        self.assertEqual(len(items), 5)

    def test_quiz_seed_max(self) -> None:
        items: List[QuizItem] = make_quiz(5, 2 ** 31 - 1)
        self.assertEqual(len(items), 5)

    def test_quiz_seed_above_max_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, 2 ** 31)

    def test_quiz_seed_negative_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, -1)

    def test_quiz_seed_float_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_quiz(5, 1.5)  # type: ignore[arg-type]

    def test_quiz_options_distinct_and_contain_answer(self) -> None:
        for item in make_quiz(30, 9):
            self.assertEqual(len(item.options), 4)
            self.assertEqual(len(set(item.options)), 4, "选项互不相同：%s" % item.options)
            self.assertIn(item.answer, item.options, "选项必须包含正确答案")

    def test_quiz_correct_index_points_to_answer(self) -> None:
        for item in make_quiz(30, 9):
            self.assertIn(item.correct, range(4))
            self.assertEqual(item.options[item.correct], item.answer)

    def test_quiz_different_seed_different_order(self) -> None:
        a: List[QuizItem] = make_quiz(10, 1)
        b: List[QuizItem] = make_quiz(10, 2)
        self.assertNotEqual(a, b)

    def test_quiz_questions_nonempty(self) -> None:
        for item in make_quiz(20, 3):
            self.assertTrue(item.question.strip())
            self.assertTrue(item.word)


class TestMakeQuestions(unittest.TestCase):
    """练习纸题目：题型覆盖、种子一致、边界。"""

    def test_questions_count_default_eight(self) -> None:
        questions: List[Question] = make_questions(8, 1)
        self.assertEqual(len(questions), 8)

    def test_questions_four_kinds_covered(self) -> None:
        questions: List[Question] = make_questions(8, 5)
        kinds: set = {q.kind for q in questions}
        self.assertEqual(kinds, {"blank", "rule", "match", "example"})

    def test_questions_answers_nonempty(self) -> None:
        for q in make_questions(10, 6):
            self.assertTrue(q.answer.strip())

    def test_questions_seed_reproducible(self) -> None:
        a: List[Question] = make_questions(8, 123)
        b: List[Question] = make_questions(8, 123)
        self.assertEqual(a, b)

    def test_questions_count_one(self) -> None:
        questions: List[Question] = make_questions(1, 4)
        self.assertEqual(len(questions), 1)

    def test_questions_count_zero_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(0, 1)

    def test_questions_count_over_max_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(31, 1)

    def test_questions_seed_invalid_raises(self) -> None:
        with self.assertRaises(ValueError):
            make_questions(5, 2 ** 31)

    def test_questions_question_text_nonempty(self) -> None:
        for q in make_questions(12, 2):
            self.assertTrue(q.question.strip())

    def test_questions_example_kind_has_blank(self) -> None:
        for q in make_questions(16, 3):
            if q.kind == "example":
                self.assertIn("____", q.question)
                self.assertNotIn(q.answer, q.question.replace("____", ""), "例句填空泄漏答案")


class TestRenderCards(unittest.TestCase):
    """正反面转换卡 HTML。"""

    def test_cards_parses_as_html(self) -> None:
        _assert_html_parses(self, render_cards())

    def test_cards_contains_every_word(self) -> None:
        out: str = render_cards()
        for p in PAIRS:
            self.assertIn(p.word, out)

    def test_cards_contains_conversions(self) -> None:
        out: str = render_cards()
        for p in PAIRS[:5]:
            self.assertIn(p.converted, out)
        self.assertIn("转换", out)
        self.assertIn("规则", out)
        self.assertIn("例句", out)

    def test_cards_escapes_special_chars(self) -> None:
        p: Pair = PAIRS[0]
        original: str = p.example
        p.example = "甲<乙>&丙"
        try:
            out: str = render_cards()
            self.assertNotIn("甲<乙>&丙", out)
            self.assertIn("甲&lt;乙&gt;&amp;丙", out)
        finally:
            p.example = original

    def test_cards_has_front_and_back(self) -> None:
        out: str = render_cards()
        self.assertIn("class=\"front\"", out)
        self.assertIn("class=\"back\"", out)

    def test_cards_nonempty(self) -> None:
        self.assertTrue(render_cards().strip())


class TestRenderSheet(unittest.TestCase):
    """A4 练习纸 HTML。"""

    def test_sheet_parses_as_html(self) -> None:
        questions: List[Question] = make_questions(8, 1)
        _assert_html_parses(self, render_sheet(questions, False))

    def test_sheet_contains_questions(self) -> None:
        questions: List[Question] = make_questions(8, 1)
        out: str = render_sheet(questions, False)
        self.assertIn(questions[0].question, out)
        self.assertIn(questions[7].question, out)

    def test_sheet_with_answers_has_answer_page(self) -> None:
        questions: List[Question] = make_questions(4, 1)
        out: str = render_sheet(questions, True)
        self.assertIn("参考答案", out)
        self.assertIn(questions[0].answer, out)

    def test_sheet_without_answers_omits_answer_page(self) -> None:
        questions: List[Question] = make_questions(4, 1)
        out: str = render_sheet(questions, False)
        self.assertNotIn("参考答案", out)
        self.assertNotIn(questions[0].answer, out)

    def test_sheet_empty_questions_raises(self) -> None:
        with self.assertRaises(ValueError):
            render_sheet([], True)

    def test_sheet_escapes_special_chars(self) -> None:
        questions: List[Question] = make_questions(2, 1)
        original: str = questions[0].question
        questions[0].question = "题干<脚本>&x"
        try:
            out: str = render_sheet(questions, True)
            self.assertNotIn("题干<脚本>&x", out)
            self.assertIn("题干&lt;脚本&gt;&amp;x", out)
        finally:
            questions[0].question = original

    def test_sheet_has_a4_page_rule(self) -> None:
        out: str = render_sheet(make_questions(4, 1), False)
        self.assertIn("210mm", out)
        self.assertIn("@media print", out)

    def test_sheet_answers_page_has_all_answers(self) -> None:
        questions: List[Question] = make_questions(8, 2)
        out: str = render_sheet(questions, True)
        for q in questions:
            self.assertIn(q.answer, out)


class TestRenderDemo(unittest.TestCase):
    """后缀规则树演示页。"""

    def test_demo_parses_as_html(self) -> None:
        _assert_html_parses(self, render_demo())

    def test_demo_contains_svg_tree(self) -> None:
        out: str = render_demo()
        self.assertIn("<svg", out)
        self.assertIn("</svg>", out)
        self.assertIn("词性转换规则", out)

    def test_demo_contains_four_branches(self) -> None:
        out: str = render_demo()
        for branch in ("动词→名词", "名词→形容词", "动词→形容词", "形容词→副词"):
            self.assertIn(branch, out)

    def test_demo_contains_irregular_block(self) -> None:
        out: str = render_demo()
        self.assertIn("不规则转换", out)
        self.assertIn("good", out)
        self.assertIn("well", out)

    def test_demo_contains_suffixes(self) -> None:
        out: str = render_demo()
        for suffix in ("-tion", "-ful", "-able", "-ive", "-ly"):
            self.assertIn(suffix, out)

    def test_demo_nonempty(self) -> None:
        self.assertTrue(render_demo().strip())


class TestCli(TempDirMixin, unittest.TestCase):
    """CLI 各子命令与错误处理。"""

    def test_main_rules_returns_zero(self) -> None:
        code, out, _ = _run_cli(["rules"])
        self.assertEqual(code, 0)

    def test_main_rules_prints_rules(self) -> None:
        _, out, _ = _run_cli(["rules"])
        self.assertIn("词性转换规则", out)
        for r in RULES[:3]:
            self.assertIn(r.example, out)

    def test_main_rules_lists_at_least_8(self) -> None:
        _, out, _ = _run_cli(["rules"])
        self.assertIn("共 %d 条" % len(RULES), out)
        self.assertGreaterEqual(len(RULES), 8)

    def test_main_find_returns_zero(self) -> None:
        code, out, _ = _run_cli(["find", "--word", "act"])
        self.assertEqual(code, 0)
        self.assertIn("action", out)

    def test_main_find_prints_all_conversions(self) -> None:
        _, out, _ = _run_cli(["find", "--word", "act"])
        for part in ("action", "actor", "active"):
            self.assertIn(part, out)

    def test_main_find_unknown_returns_two(self) -> None:
        code, out, err = _run_cli(["find", "--word", "zzzz"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_find_empty_word_returns_two(self) -> None:
        code, out, err = _run_cli(["find", "--word", "  "])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_transform_returns_zero(self) -> None:
        code, out, _ = _run_cli(["transform", "--word", "beauty"])
        self.assertEqual(code, 0)
        self.assertIn("beautiful", out)

    def test_main_transform_prints_fields(self) -> None:
        _, out, _ = _run_cli(["transform", "--word", "beauty"])
        for field in ("转换规则", "规则说明", "例句"):
            self.assertIn(field, out)

    def test_main_transform_unknown_returns_two(self) -> None:
        code, out, err = _run_cli(["transform", "--word", "xyzabc"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_quiz_returns_zero(self) -> None:
        code, out, _ = _run_cli(["quiz", "--count", "10", "--seed", "1"])
        self.assertEqual(code, 0)
        self.assertIn("正确答案", out)

    def test_main_quiz_bad_count_returns_two(self) -> None:
        code, out, err = _run_cli(["quiz", "--count", "0"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_quiz_bad_seed_returns_two(self) -> None:
        code, out, err = _run_cli(["quiz", "--seed", "-1"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_quiz_prints_options(self) -> None:
        _, out, _ = _run_cli(["quiz", "--count", "3", "--seed", "1"])
        for letter in ("A.", "B.", "C.", "D."):
            self.assertIn(letter, out)

    def test_main_cards_writes_html_file(self) -> None:
        path: str = self.tmp_path("cards.html")
        code, out, _ = _run_cli(["cards", "-o", path])
        self.assertEqual(code, 0)
        self.assertTrue(os.path.exists(path))
        with open(path, "r", encoding="utf-8") as f:
            _assert_html_parses(self, f.read())

    def test_main_sheet_writes_html_file(self) -> None:
        path: str = self.tmp_path("sheet.html")
        code, out, _ = _run_cli(["sheet", "--count", "8", "-o", path])
        self.assertEqual(code, 0)
        self.assertTrue(os.path.exists(path))

    def test_main_sheet_with_answers_writes_file(self) -> None:
        path: str = self.tmp_path("sheet_ans.html")
        code, out, _ = _run_cli(["sheet", "--count", "4", "--answers", "-o", path])
        self.assertEqual(code, 0)
        self.assertTrue(os.path.exists(path))
        with open(path, "r", encoding="utf-8") as f:
            content: str = f.read()
        self.assertIn("参考答案", content)

    def test_main_demo_writes_html_file(self) -> None:
        path: str = self.tmp_path("demo.html")
        code, out, _ = _run_cli(["demo", "-o", path])
        self.assertEqual(code, 0)
        self.assertTrue(os.path.exists(path))
        with open(path, "r", encoding="utf-8") as f:
            _assert_html_parses(self, f.read())

    def test_main_help_returns_zero(self) -> None:
        code, out, _ = _run_cli(["--help"])
        self.assertEqual(code, 0)
        for name in ("rules", "find", "transform", "quiz", "cards", "sheet", "demo"):
            self.assertIn(name, out)

    def test_main_no_command_returns_two(self) -> None:
        code, out, err = _run_cli([])
        self.assertEqual(code, 2)

    def test_main_unknown_command_returns_two(self) -> None:
        code, out, err = _run_cli(["不存在的命令"])
        self.assertEqual(code, 2)

    def test_main_cards_bad_output_path_returns_two(self) -> None:
        path: str = os.path.join(self.tmp_dir, "无此目录", "cards.html")
        code, out, err = _run_cli(["cards", "-o", path])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_stderr_contains_error_prefix(self) -> None:
        _, _, err = _run_cli(["find", "--word", "zzzz"])
        self.assertIn("错误：", err)
        self.assertIn("可选词", err)

    def test_main_quiz_seed_reproducible_via_cli(self) -> None:
        _, out_a, _ = _run_cli(["quiz", "--count", "10", "--seed", "7"])
        _, out_b, _ = _run_cli(["quiz", "--count", "10", "--seed", "7"])
        self.assertEqual(out_a, out_b)

    def test_main_transform_case_insensitive(self) -> None:
        code, out, _ = _run_cli(["transform", "--word", "BEAUTY"])
        self.assertEqual(code, 0)
        self.assertIn("beautiful", out)


class TestPackage(unittest.TestCase):
    """包级 API 与版本。"""

    def test_version_is_0_1_0(self) -> None:
        self.assertEqual(conversion.__version__, "0.1.0")

    def test_init_exposes_api(self) -> None:
        for name in ("RULES", "PAIRS", "normalize_word", "find_conversions",
                     "transform_info", "make_quiz", "make_questions",
                     "render_cards", "render_sheet", "render_demo",
                     "Rule", "Pair", "QuizItem", "Question"):
            self.assertTrue(hasattr(conversion, name), "缺少 API：%s" % name)

    def test_version_attribute_type(self) -> None:
        self.assertIsInstance(conversion.__version__, str)

    def test_import_main_module_works(self) -> None:
        import conversion.__main__  # noqa: F401

    def test_cli_module_has_main(self) -> None:
        from conversion.cli import main  # noqa: F401
        self.assertTrue(callable(main))

    def test_rules_and_pairs_exported(self) -> None:
        self.assertGreaterEqual(len(conversion.PAIRS), 30)
        self.assertGreaterEqual(len(conversion.RULES), 8)


if __name__ == "__main__":
    unittest.main()
