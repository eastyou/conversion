# -*- coding: utf-8 -*-
"""HTML 渲染：转换卡、A4 练习纸、后缀规则树演示页。

所有动态文本一律经 html.escape 转义后再拼入 HTML。
"""

import html
from typing import Dict, List, Sequence, Tuple

from conversion.core import Question
from conversion.data import PAIRS, RULES, Pair

_KIND_LABEL: Dict[str, str] = {
    "blank": "转换填空",
    "rule": "规则判断",
    "match": "转换对配对",
    "example": "例句填空",
}

_CSS: str = """
body { font-family: "PingFang SC", "Microsoft YaHei", sans-serif; margin: 24px; color: #333; }
h1 { text-align: center; }
h2 { text-align: center; }
.card-grid { display: flex; flex-wrap: wrap; gap: 16px; justify-content: center; }
.card { width: 240px; height: 320px; border: 1px solid #ccc; border-radius: 10px; box-shadow: 0 2px 6px rgba(0,0,0,0.12); background: #fff; }
.card .front { height: 320px; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 38px; font-weight: bold; color: #1a5276; }
.card .front .pos { font-size: 14px; color: #888; margin-top: 6px; }
.card .back { display: none; padding: 14px; font-size: 14px; line-height: 1.8; }
.card:hover .front { display: none; }
.card:hover .back { display: block; }
.sheet { width: 210mm; margin: 0 auto; background: #fff; }
.item { border-bottom: 1px dashed #999; padding: 10px 0 26px; }
.item .tag { display: inline-block; background: #eaf2f8; color: #1a5276; border-radius: 4px; padding: 1px 8px; font-size: 12px; margin-right: 8px; }
.blank { border-bottom: 1px solid #333; width: 100%; height: 40px; margin-top: 10px; }
.page-break { page-break-before: always; }
.rule { border: 1px solid #ddd; border-radius: 8px; padding: 12px 18px; margin: 14px 0; }
.rule table { border-collapse: collapse; width: 100%; margin-top: 8px; }
.rule th, .rule td { border: 1px solid #ddd; padding: 6px 10px; font-size: 14px; text-align: left; }
.rule th { background: #f2f2f2; }
@media print { .sheet { width: auto; } }
"""


def _esc(text: str) -> str:
    """对 HTML 文本进行转义。"""
    return html.escape(text, quote=True)


def _page_head(title: str) -> str:
    """生成 HTML 页面头部。"""
    return (
        "<!DOCTYPE html>\n<html lang=\"zh-CN\">\n<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        "<title>%s</title>\n<style>%s</style>\n</head>\n<body>\n"
        % (_esc(title), _CSS)
    )


def render_cards() -> str:
    """生成正反面卡片 HTML：正面原词，背面转换对与例句。"""
    cards: List[str] = []
    for p in PAIRS:
        cards.append(
            '<div class="card">'
            '<div class="front">%s<div class="pos">%s</div></div>'
            '<div class="back">'
            '<p><b>转换</b>：%s（%s）→ %s（%s）</p>'
            '<p><b>规则</b>：%s</p>'
            '<p><b>例句</b>：%s</p>'
            '</div></div>'
            % (_esc(p.word), _esc(p.word_pos), _esc(p.word), _esc(p.word_pos),
               _esc(p.converted), _esc(p.converted_pos), _esc(p.rule),
               _esc(p.example))
        )
    body: str = (
        "<h1>英语词性转换卡</h1>\n"
        "<p style=\"text-align:center;color:#666;\">"
        "鼠标悬停卡片查看背面（转换对、规则与例句）</p>\n"
        "<div class=\"card-grid\">%s</div>\n"
        % "".join(cards)
    )
    return _page_head("英语词性转换卡") + body + "</body>\n</html>\n"


def render_sheet(questions: Sequence[Question], answers: bool) -> str:
    """生成 A4 练习纸 HTML；answers 为 True 时附加答案页。"""
    if not questions:
        raise ValueError("练习题不能为空")
    body: List[str] = []
    body.append(
        "<div class=\"sheet\">\n<h2>英语词性转换练习纸</h2>\n"
        "<p style=\"text-align:center;color:#666;\">"
        "班级：______ 姓名：______ 得分：______</p>\n")
    for i, q in enumerate(questions, start=1):
        label: str = _KIND_LABEL.get(q.kind, q.kind)
        body.append(
            '<div class="item"><p><span class="tag">%s</span>%d. %s</p>'
            '<div class="blank"></div></div>\n'
            % (_esc(label), i, _esc(q.question))
        )
    if answers:
        body.append('<div class="page-break"></div>\n<h2>参考答案</h2>\n<ol>\n')
        for q in questions:
            body.append("<li>%s</li>\n" % _esc(q.answer))
        body.append("</ol>\n")
    body.append("</div>\n")
    return _page_head("英语词性转换练习纸") + "".join(body) + "</body>\n</html>\n"


def _svg_line(x1: int, y1: int, x2: int, y2: int) -> str:
    """生成一条 SVG 连线。"""
    return '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#999" stroke-width="1.5"/>' % (
        x1, y1, x2, y2)


def _svg_rect(x: int, y: int, w: int, h: int, fill: str) -> str:
    """生成一个 SVG 矩形。"""
    return '<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="%s"/>' % (
        x, y, w, h, fill)


def _svg_text(x: int, y: int, text: str, size: int, fill: str,
              bold: bool = False) -> str:
    """生成一段 SVG 文本（居中）。"""
    weight: str = "bold" if bold else "normal"
    return (
        '<text x="%d" y="%d" text-anchor="middle" font-size="%d" '
        'font-weight="%s" fill="%s">%s</text>'
        % (x, y, size, weight, fill, _esc(text))
    )


def _svg_tree() -> str:
    """生成后缀规则树 SVG：动词/名词/形容词/副词分支与后缀叶子。"""
    # 分支中心 x 坐标：动词→名词 110、名词→形容词 250、
    # 动词→形容词 390、形容词→副词 530
    branches: List[Tuple[str, str, int]] = [
        ("动词→名词", "#1a5276", 110),
        ("名词→形容词", "#217d63", 250),
        ("动词→形容词", "#7d5a21", 390),
        ("形容词→副词", "#6c2d82", 530),
    ]
    # 每个分支下的后缀叶子（第一行 y=260，行距 34）
    leaves: Dict[int, List[str]] = {
        110: ["-tion  act→action", "-ment  move→movement",
              "-er  teach→teacher", "-ing  swim→swimming"],
        250: ["-ful  beauty→beautiful", "-ous  danger→dangerous",
              "-y  rain→rainy", "-al  nature→natural"],
        390: ["-able  enjoy→enjoyable", "-ive  create→creative"],
        530: ["-ly  quick→quickly"],
    }
    parts: List[str] = [
        '<svg width="680" height="420" viewBox="0 0 680 420" '
        'xmlns="http://www.w3.org/2000/svg">\n',
        _svg_rect(255, 20, 170, 44, "#1a5276"),
        _svg_text(340, 48, "词性转换规则", 17, "#ffffff", True),
        "\n",
    ]
    for name, color, cx in branches:
        parts.append(_svg_line(340, 64, cx, 140))
    parts.append("\n")
    for name, color, cx in branches:
        parts.append(_svg_rect(cx - 70, 140, 140, 44, color))
        parts.append(_svg_text(cx, 166, name, 15, "#ffffff", True))
        parts.append("\n")
    for name, color, cx in branches:
        parts.append(_svg_line(cx, 184, cx, 260))
    parts.append("\n")
    for cx, items in leaves.items():
        y: int = 260
        for item in items:
            parts.append(_svg_rect(cx - 92, y - 18, 184, 26, "#f4f6f7"))
            parts.append(_svg_text(cx, y, item, 13, "#2c3e50"))
            y += 34
        parts.append("\n")
    parts.append("</svg>\n")
    return "".join(parts)


def _irregular_block() -> str:
    """生成不规则转换示例区块。"""
    rows: List[str] = []
    for p in PAIRS:
        if p.rule.startswith("不规则"):
            rows.append(
                "<tr><td>%s</td><td>%s（%s）→ %s（%s）</td>"
                "<td>%s</td><td>%s</td></tr>"
                % (_esc(p.word), _esc(p.word), _esc(p.word_pos),
                   _esc(p.converted), _esc(p.converted_pos),
                   _esc(p.rule), _esc(p.example))
            )
    return (
        '<div class="rule"><h3>不规则转换</h3>'
        '<p>不规则转换不按后缀规律变化（如 good→well），'
        '名词复数也有不规则形式（如 man→men），需要逐个记忆。</p>\n'
        '<table><tr><th>原词</th><th>转换</th><th>规则</th><th>例句</th></tr>\n'
        "%s</table></div>\n" % "".join(rows)
    )


def render_demo() -> str:
    """生成后缀规则树（SVG）与不规则转换示例演示页。"""
    body: str = (
        "<h1>英语词性转换规则树</h1>\n"
        "<p style=\"text-align:center;color:#666;\">"
        "从动词、名词、形容词到新词性的常见后缀</p>\n"
        + _svg_tree()
        + _irregular_block()
    )
    return _page_head("英语词性转换规则树") + body + "</body>\n</html>\n"
