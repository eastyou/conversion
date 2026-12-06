# -*- coding: utf-8 -*-
"""小学英语：词性转换。

内置 34 组常见词性转换对与 12 条后缀规则（动词→名词、名词→形容词、
动词→形容词、形容词→副词、不规则转换），提供查询、转换说明、
四选一测验、卡片/练习纸/演示页 HTML 生成等功能。
"""

from conversion.core import (
    Question, QuizItem, find_conversions, make_questions, make_quiz,
    normalize_word, transform_info)
from conversion.data import EXTRA_CONVERSIONS, PAIRS, RULES, Pair, Rule
from conversion.render import render_cards, render_demo, render_sheet

__version__ = "0.1.0"

__all__ = [
    "Rule",
    "Pair",
    "RULES",
    "PAIRS",
    "EXTRA_CONVERSIONS",
    "QuizItem",
    "Question",
    "normalize_word",
    "find_conversions",
    "transform_info",
    "make_quiz",
    "make_questions",
    "render_cards",
    "render_sheet",
    "render_demo",
    "__version__",
]
