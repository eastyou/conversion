# -*- coding: utf-8 -*-
"""命令行入口：rules / find / transform / quiz / cards / sheet / demo。"""

import argparse
import sys
from typing import List, Optional, Sequence

from conversion.core import (
    QuizItem, find_conversions, make_questions, make_quiz,
    normalize_word, transform_info)
from conversion.data import RULES, Pair
from conversion.render import render_cards, render_demo, render_sheet

_OPTION_LETTERS: str = "ABCD"


def _ensure_utf8_console() -> None:
    """尝试将 stdout/stderr 设为 UTF-8，失败则忽略。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (ValueError, OSError, AttributeError):
            pass


def _write_text(path: str, content: str) -> None:
    """以 UTF-8 写入文本文件，失败时抛出中文 ValueError。"""
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    except OSError as exc:
        raise ValueError("无法写入文件 %s：%s" % (path, exc))


def _format_rules() -> str:
    """格式化词性转换规则表（至少 8 条）。"""
    lines: List[str] = [
        "共 %d 条词性转换规则（覆盖常见后缀，不含完整语法体系）：" % len(RULES),
        "",
    ]
    for r in RULES:
        lines.append("[%s] %s → %s（%s），例：%s" % (
            r.suffix, r.from_pos, r.to_pos, r.category, r.example))
    return "\n".join(lines)


def _format_find(pairs: Sequence[Pair]) -> str:
    """格式化某个原词的全部转换对。"""
    word: str = pairs[0].word if pairs else ""
    lines: List[str] = [
        "『%s』的常见词性转换（共 %d 组）：" % (word, len(pairs)),
        "",
    ]
    for p in pairs:
        lines.append("%s（%s）→ %s（%s）" % (
            p.word, p.word_pos, p.converted, p.converted_pos))
        lines.append("  规则：%s" % p.rule)
        lines.append("  例句：%s" % p.example)
        lines.append("")
    return "\n".join(lines)


def _format_transform(rule: str, explanation: str, example: str) -> str:
    """格式化转换规则说明与例句。"""
    return "\n".join([
        "转换规则：%s" % rule,
        "规则说明：%s" % explanation,
        "例句：%s" % example,
    ])


def _format_quiz(items: Sequence[QuizItem]) -> str:
    """格式化四选一测验。"""
    lines: List[str] = []
    for i, item in enumerate(items, start=1):
        lines.append("第 %d 题：%s" % (i, item.question))
        for j, opt in enumerate(item.options):
            lines.append("  %s. %s" % (_OPTION_LETTERS[j], opt))
        lines.append("正确答案：%s" % _OPTION_LETTERS[item.correct])
        lines.append("")
    return "\n".join(lines)


def _run(args: argparse.Namespace) -> int:
    """按子命令分派执行，返回退出码。"""
    cmd: str = args.command
    if cmd == "rules":
        print(_format_rules())
    elif cmd == "find":
        word: str = normalize_word(args.word)
        print(_format_find(find_conversions(word)))
    elif cmd == "transform":
        name: str = normalize_word(args.word)
        rule, explanation, example = transform_info(name)
        print(_format_transform(rule, explanation, example))
    elif cmd == "quiz":
        items: List[QuizItem] = make_quiz(args.count, args.seed)
        print(_format_quiz(items))
    elif cmd == "cards":
        _write_text(args.output, render_cards())
        print("已生成：%s" % args.output)
    elif cmd == "sheet":
        questions = make_questions(args.count, args.seed)
        _write_text(args.output, render_sheet(questions, args.answers))
        print("已生成：%s" % args.output)
    elif cmd == "demo":
        _write_text(args.output, render_demo())
        print("已生成：%s" % args.output)
    else:
        raise ValueError("未知子命令：%s" % cmd)
    return 0


def _build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="conversion",
        description="小学英语：词性转换",
    )
    sub = parser.add_subparsers(dest="command", metavar="子命令")
    sub.required = True

    p_rules = sub.add_parser("rules", help="输出词性转换规则表")
    p_rules.set_defaults(func=_run)

    p_find = sub.add_parser("find", help="查询某个原词的全部常见转换")
    p_find.add_argument("--word", required=True, help="原词（英文单词）")
    p_find.set_defaults(func=_run)

    p_transform = sub.add_parser("transform", help="输出转换规则说明与例句")
    p_transform.add_argument("--word", required=True, help="原词（英文单词）")
    p_transform.set_defaults(func=_run)

    p_quiz = sub.add_parser("quiz", help="四选一测验（给词选转换 / 给转换选规则）")
    p_quiz.add_argument("--count", type=int, default=10, help="题目数量，1 到 30")
    p_quiz.add_argument("--seed", type=int, default=1, help="随机种子，0 到 2**31-1")
    p_quiz.set_defaults(func=_run)

    p_cards = sub.add_parser("cards", help="生成正反面转换卡 HTML")
    p_cards.add_argument("-o", "--output", required=True, help="输出 HTML 文件路径")
    p_cards.set_defaults(func=_run)

    p_sheet = sub.add_parser("sheet", help="生成 A4 练习纸 HTML")
    p_sheet.add_argument("--count", type=int, default=8, help="题目数量，1 到 30")
    p_sheet.add_argument("--seed", type=int, default=1, help="随机种子，0 到 2**31-1")
    p_sheet.add_argument("-o", "--output", required=True, help="输出 HTML 文件路径")
    p_sheet.add_argument("--answers", action="store_true", help="附加答案页")
    p_sheet.set_defaults(func=_run)

    p_demo = sub.add_parser("demo", help="生成后缀规则树演示页 HTML")
    p_demo.add_argument("-o", "--output", required=True, help="输出 HTML 文件路径")
    p_demo.set_defaults(func=_run)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """程序入口：解析参数并执行，成功返回 0，输入非法返回 2。"""
    _ensure_utf8_console()
    parser: argparse.ArgumentParser = _build_parser()
    args: argparse.Namespace = parser.parse_args(argv)
    try:
        return args.func(args)
    except (TypeError, ValueError) as exc:
        print("错误：%s" % exc, file=sys.stderr)
        return 2
