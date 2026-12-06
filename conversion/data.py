# -*- coding: utf-8 -*-
"""内置英语词性转换数据（小学英语水平）。

本模块在导入时对内置数据做校验：转换对不少于 30 组、原词互不重复、
各字段非空、规则不少于 8 条。校验失败会直接抛出 ValueError。
"""

from dataclasses import dataclass
from typing import Dict, List

# 规则类别（加后缀 / 去字母 / 不规则）
RULE_ADD: str = "加后缀"
RULE_DROP: str = "去字母"
RULE_IRREGULAR: str = "不规则"


@dataclass
class Rule:
    """一条词性转换规则。

    - suffix: 后缀或变化方式（如 -tion、-ful；不规则则填“不规则”）
    - category: 规则类别（加后缀 / 去字母 / 不规则）
    - from_pos: 原词性（动词 / 名词 / 形容词 / 副词）
    - to_pos: 转换后词性
    - example: 示例转换（如 act → action）
    """

    suffix: str
    category: str
    from_pos: str
    to_pos: str
    example: str


@dataclass
class Pair:
    """一组词性转换对。

    - word: 原词
    - word_pos: 原词性（动词 / 名词 / 形容词 / 副词）
    - converted: 转换后词
    - converted_pos: 转换后词性
    - rule: 规则类别与说明（加后缀 / 去字母 / 不规则）
    - example: 例句（小学英语水平，句中包含转换后词）
    """

    word: str
    word_pos: str
    converted: str
    converted_pos: str
    rule: str
    example: str


# 12 条词性转换规则（覆盖常见后缀，不含完整语法体系）
RULES: List[Rule] = [
    Rule("-tion", RULE_ADD, "动词", "名词", "act → action"),
    Rule("-ment", RULE_ADD, "动词", "名词", "move → movement"),
    Rule("-er", RULE_ADD, "动词", "名词", "teach → teacher"),
    Rule("-ing", RULE_ADD, "动词", "名词", "swim → swimming"),
    Rule("-ful", RULE_ADD, "名词", "形容词", "beauty → beautiful"),
    Rule("-ous", RULE_ADD, "名词", "形容词", "danger → dangerous"),
    Rule("-y", RULE_ADD, "名词", "形容词", "rain → rainy"),
    Rule("-al", RULE_ADD, "名词", "形容词", "nature → natural"),
    Rule("-able", RULE_ADD, "动词", "形容词", "enjoy → enjoyable"),
    Rule("-ive", RULE_ADD, "动词", "形容词", "create → creative"),
    Rule("-ly", RULE_ADD, "形容词", "副词", "quick → quickly"),
    Rule("不规则", RULE_IRREGULAR, "形容词", "副词", "good → well"),
]

# 34 组词性转换对（原词互不重复），覆盖：
# 动词→名词（-tion/-ment/-er/-ing）、名词→形容词（-ful/-ous/-y/-al）、
# 动词→形容词（-able/-ive）、形容词→副词（-ly）、不规则转换（good→well、复数）。
PAIRS: List[Pair] = [
    # ---- 动词 → 名词（-tion / -ment / -er / -ing）----
    Pair("act", "动词", "action", "名词", "动词加后缀 -tion 变名词",
         "His brave action saved the little boy."),
    Pair("move", "动词", "movement", "名词", "动词加后缀 -ment 变名词",
         "The dancer's movement is smooth and beautiful."),
    Pair("teach", "动词", "teacher", "名词", "动词加后缀 -er 变名词（人）",
         "Miss Li is a kind and patient teacher."),
    Pair("play", "动词", "player", "名词", "动词加后缀 -er 变名词（球员）",
         "He is the best player on our team."),
    Pair("collect", "动词", "collection", "名词", "动词加后缀 -tion 变名词",
         "My stamp collection has many stamps."),
    Pair("swim", "动词", "swimming", "名词", "动词加后缀 -ing 变名词",
         "I like swimming in summer."),
    Pair("read", "动词", "reading", "名词", "动词加后缀 -ing 变名词（动名词）",
         "I enjoy reading picture books."),
    Pair("invent", "动词", "invention", "名词", "动词加后缀 -tion 变名词",
         "The invention of paper changed the world."),
    Pair("agree", "动词", "agreement", "名词", "动词加后缀 -ment 变名词",
         "They finally reached an agreement."),
    Pair("sing", "动词", "singer", "名词", "动词加后缀 -er 变名词（人）",
         "The singer sings a sweet song."),
    Pair("decide", "动词", "decision", "名词", "去掉词尾 e 加后缀 -ion 变名词",
         "Her decision surprised all of us."),
    Pair("draw", "动词", "drawing", "名词", "动词加后缀 -ing 变名词（动名词）",
         "I like drawing pictures."),
    # ---- 名词 → 形容词（-ful / -ous / -y / -al）----
    Pair("beauty", "名词", "beautiful", "形容词", "名词 y 变 i 加后缀 -ful 变形容词",
         "The flowers are beautiful in spring."),
    Pair("help", "名词", "helpful", "形容词", "名词加后缀 -ful 变形容词",
         "Thank you for your helpful advice."),
    Pair("danger", "名词", "dangerous", "形容词", "名词加后缀 -ous 变形容词",
         "It is dangerous to play near the road."),
    Pair("rain", "名词", "rainy", "形容词", "名词加后缀 -y 变形容词",
         "We stayed at home on the rainy day."),
    Pair("cloud", "名词", "cloudy", "形容词", "名词加后缀 -y 变形容词",
         "The sky is cloudy this morning."),
    Pair("nature", "名词", "natural", "形容词", "去掉词尾 e 加后缀 -al 变形容词",
         "We should protect natural resources."),
    Pair("sun", "名词", "sunny", "形容词", "名词双写末尾字母加后缀 -y 变形容词",
         "It is sunny and warm today."),
    Pair("wind", "名词", "windy", "形容词", "名词加后缀 -y 变形容词",
         "It is windy today, so we fly kites."),
    Pair("fame", "名词", "famous", "形容词", "去掉词尾 e 加后缀 -ous 变形容词",
         "The town is famous for its old bridge."),
    # ---- 动词 → 形容词（-able / -ive）----
    Pair("enjoy", "动词", "enjoyable", "形容词", "动词加后缀 -able 变形容词",
         "The game is enjoyable for all children."),
    Pair("change", "动词", "changeable", "形容词", "去掉词尾 e 加后缀 -able 变形容词",
         "The weather here is changeable in spring."),
    Pair("create", "动词", "creative", "形容词", "动词加后缀 -ive 变形容词",
         "She is a creative girl with many ideas."),
    Pair("comfort", "动词", "comfortable", "形容词", "动词加后缀 -able 变形容词",
         "This chair is soft and comfortable."),
    Pair("impress", "动词", "impressive", "形容词", "动词加后缀 -ive 变形容词",
         "His painting is really impressive."),
    # ---- 形容词 → 副词（-ly）----
    Pair("quick", "形容词", "quickly", "副词", "形容词加后缀 -ly 变副词",
         "Please answer the question quickly."),
    Pair("happy", "形容词", "happily", "副词", "形容词 y 变 i 加后缀 -ly 变副词",
         "The children played happily in the park."),
    Pair("careful", "形容词", "carefully", "副词", "形容词加后缀 -ly 变副词",
         "Read the words carefully before writing."),
    Pair("slow", "形容词", "slowly", "副词", "形容词加后缀 -ly 变副词",
         "The old man walks slowly across the road."),
    Pair("loud", "形容词", "loudly", "副词", "形容词加后缀 -ly 变副词",
         "Please read the text loudly."),
    # ---- 不规则转换（good→well、名词复数）----
    Pair("good", "形容词", "well", "副词", "不规则变化（good 的副词是 well）",
         "She sings well and dances well too."),
    Pair("man", "名词", "men", "名词复数", "不规则复数（a 变 e）",
         "Two men are playing chess under the tree."),
    Pair("child", "名词", "children", "名词复数", "不规则复数（加后缀 -ren）",
         "The children are laughing in the classroom."),
]

# 部分单词的附加转换（用于 find 展示“全部转换对”，不参与 PAIRS 校验与出题）
EXTRA_CONVERSIONS: Dict[str, List[Pair]] = {
    "act": [
        Pair("act", "动词", "actor", "名词", "动词加后缀 -or 变名词（人）",
             "The actor acts in the film."),
        Pair("act", "动词", "active", "形容词", "动词加后缀 -ive 变形容词",
             "She is active in class."),
    ],
    "beauty": [
        Pair("beauty", "名词", "beautify", "动词", "名词加后缀 -ify 变动词",
             "We can beautify the garden with flowers."),
    ],
    "happy": [
        Pair("happy", "形容词", "happiness", "名词", "形容词加后缀 -ness 变名词",
             "Happiness is more important than money."),
    ],
}


def _validate_data() -> None:
    """校验内置数据：数量、原词唯一、字段非空。失败抛 ValueError。"""
    if len(PAIRS) < 30:
        raise ValueError("内置转换对不足 30 组：%d" % len(PAIRS))
    if len(RULES) < 8:
        raise ValueError("内置规则不足 8 条：%d" % len(RULES))
    seen: set = set()
    for p in PAIRS:
        if p.word in seen:
            raise ValueError("原词重复：%s" % p.word)
        seen.add(p.word)
        for field in ("word", "word_pos", "converted", "converted_pos", "rule", "example"):
            value: str = getattr(p, field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError("字段为空：%s.%s" % (p.word, field))
    for r in RULES:
        for field in ("suffix", "category", "from_pos", "to_pos", "example"):
            value = getattr(r, field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError("规则字段为空：%s.%s" % (r.suffix, field))


_validate_data()
