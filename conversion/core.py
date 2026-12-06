# -*- coding: utf-8 -*-
"""词性转换核心逻辑：名称规范化、查询、转换说明、出题。

所有外部输入（单词、数量、种子）都先做合法性校验，
非法输入抛出中文 ValueError。
"""

import random
from dataclasses import dataclass
from typing import List, Sequence, Tuple

from conversion.data import EXTRA_CONVERSIONS, PAIRS, Pair

# 随机种子允许的最大值：2**31 - 1
MAX_SEED: int = 2 ** 31 - 1
# 单次出题数量范围
MIN_COUNT: int = 1
MAX_COUNT: int = 30
# 练习纸四种题型（轮换）
_KINDS: Tuple[str, str, str, str] = ("blank", "rule", "match", "example")


@dataclass
class QuizItem:
    """一道四选一测验题。

    - word: 题目对应的原词
    - question: 题干
    - options: 四个选项，互不相同且含正确答案
    - answer: 正确答案文本
    - correct: 正确答案在 options 中的下标
    """

    word: str
    question: str
    options: List[str]
    answer: str
    correct: int


@dataclass
class Question:
    """一道练习纸题目。

    - kind: 题型（blank 转换填空 / rule 规则判断 / match 转换对配对 / example 例句填空）
    - word: 题目对应的原词
    - question: 题干
    - answer: 参考答案
    """

    kind: str
    word: str
    question: str
    answer: str


def normalize_word(text: str) -> str:
    """规范化原词：去除首尾空白、统一小写，并校验为英文单词。

    空值、含非英文字母的值抛出中文 ValueError。
    """
    if not isinstance(text, str):
        raise ValueError("原词必须是字符串")
    word: str = text.strip().lower()
    if not word:
        raise ValueError("原词不能为空，例如：act、beauty、good")
    if not (word.isascii() and word.isalpha()):
        raise ValueError("原词必须是由英文字母组成的单词，收到：%s" % text.strip())
    return word


def _lookup_pairs(name: str) -> List[Pair]:
    """按规范化名称查找 PAIRS 中的主转换对；未找到返回空列表。"""
    result: List[Pair] = []
    for p in PAIRS:
        if p.word == name:
            result.append(p)
    return result


def _unknown_error(name: str) -> ValueError:
    """构造未知单词的中文 ValueError，列出至少 5 个可选词。"""
    options: str = "、".join(p.word for p in PAIRS[:5])
    return ValueError(
        "未知单词『%s』，可选词（共 %d 个）：%s 等" % (name, len(PAIRS), options))


def find_conversions(word: str) -> List[Pair]:
    """查询某个原词的全部常见转换（主转换 + 附加转换）。

    未知原词抛中文 ValueError 并列出至少 5 个可选词。
    """
    name: str = normalize_word(word)
    main: List[Pair] = _lookup_pairs(name)
    if not main:
        raise _unknown_error(name)
    result: List[Pair] = list(main)
    extra: List[Pair] = EXTRA_CONVERSIONS.get(name, [])
    if extra:
        result.extend(extra)
    return result


def transform_info(word: str) -> Tuple[str, str, str]:
    """返回转换的（规则、说明、例句）三元组。

    未知原词抛中文 ValueError 并列出可选词。
    """
    name: str = normalize_word(word)
    main: List[Pair] = _lookup_pairs(name)
    if not main:
        raise _unknown_error(name)
    p: Pair = main[0]
    rule: str = "%s → %s" % (p.word, p.converted)
    explanation: str = (
        "%s（%s）通过规则『%s』变为 %s（%s）" % (
            p.word, p.word_pos, p.rule, p.converted, p.converted_pos))
    return (rule, explanation, p.example)


def _validate_count(count: int) -> int:
    """校验题目数量：必须是 1 到 30 之间的整数（bool 不算数值）。"""
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("题目数量必须是 %d 到 %d 之间的整数" % (MIN_COUNT, MAX_COUNT))
    if count < MIN_COUNT or count > MAX_COUNT:
        raise ValueError("题目数量必须在 %d 到 %d 之间，收到：%s" % (
            MIN_COUNT, MAX_COUNT, count))
    return count


def _validate_seed(seed: int) -> int:
    """校验随机种子：必须是 0 到 2**31-1 之间的整数（bool 不算数值）。"""
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("随机种子必须是 0 到 %d 之间的整数" % MAX_SEED)
    if seed < 0 or seed > MAX_SEED:
        raise ValueError("随机种子必须在 0 到 %d 之间，收到：%s" % (MAX_SEED, seed))
    return seed


def _unique_excluding(pool: Sequence[str], exclude: str) -> List[str]:
    """返回去重且不含 exclude 的候选列表（保持原顺序）。"""
    seen: set = set()
    result: List[str] = []
    for p in pool:
        if p not in seen and p != exclude:
            seen.add(p)
            result.append(p)
    return result


def make_quiz(count: int, seed: int) -> List[QuizItem]:
    """生成 count 道四选一测验题。

    两种题型：给词选正确转换、给转换选规则。
    相同 seed 生成结果一致；四个选项互不相同且含正确答案。
    """
    n: int = _validate_count(count)
    _validate_seed(seed)
    rng: random.Random = random.Random(seed)
    order: List[Pair] = list(PAIRS)
    rng.shuffle(order)
    total: int = len(order)
    converted_pool: List[str] = [p.converted for p in PAIRS]
    rule_pool: List[str] = [p.rule for p in PAIRS]
    items: List[QuizItem] = []
    for i in range(n):
        p: Pair = order[i % total]
        if rng.random() < 0.5:
            question: str = "『%s』（%s）可以转换成哪个%s？" % (
                p.word, p.word_pos, p.converted_pos)
            answer: str = p.converted
            candidates: List[str] = _unique_excluding(converted_pool, answer)
        else:
            question = "『%s』变成『%s』用的是什么规则？" % (p.word, p.converted)
            answer = p.rule
            candidates = _unique_excluding(rule_pool, answer)
        if len(candidates) < 3:
            raise ValueError("干扰选项不足，无法生成题目")
        options: List[str] = [answer] + rng.sample(candidates, 3)
        rng.shuffle(options)
        correct: int = options.index(answer)
        items.append(QuizItem(
            word=p.word, question=question, options=options,
            answer=answer, correct=correct))
    return items


def make_questions(count: int, seed: int) -> List[Question]:
    """生成 count 道练习纸题目（四种题型轮换，seed 相同结果一致）。"""
    n: int = _validate_count(count)
    _validate_seed(seed)
    rng: random.Random = random.Random(seed)
    order: List[Pair] = list(PAIRS)
    rng.shuffle(order)
    total: int = len(order)
    questions: List[Question] = []
    for i in range(n):
        p: Pair = order[i % total]
        kind: str = _KINDS[i % len(_KINDS)]
        if kind == "blank":
            q: str = "把『%s』（%s）转换成%s，写出转换后的词。（转换填空）" % (
                p.word, p.word_pos, p.converted_pos)
            answer: str = p.converted
        elif kind == "rule":
            q = "『%s』变成『%s』使用的是什么规则？（规则判断）" % (p.word, p.converted)
            answer = p.rule
        elif kind == "match":
            q = "为『%s』（%s）找出对应的转换后词，并写出其词性。（转换对配对）" % (
                p.word, p.word_pos)
            answer = "%s（%s）" % (p.converted, p.converted_pos)
        else:
            filled: str = p.example.replace(p.converted, "____")
            q = "补全例句（用『%s』的转换形式）：『%s』。（例句填空）" % (p.word, filled)
            answer = p.converted
        questions.append(Question(
            kind=kind, word=p.word, question=q, answer=answer))
    return questions
