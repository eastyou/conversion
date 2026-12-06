# conversion

[![CI](https://github.com/eastyou/conversion/actions/workflows/ci.yml/badge.svg)](https://github.com/eastyou/conversion/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-brightgreen.svg)](pyproject.toml)

小学英语词性转换练习工具。内置 34 组常见词性转换对与 12 条后缀规则，
覆盖动词→名词（-tion/-ment/-er/-ing）、名词→形容词（-ful/-ous/-y/-al）、
动词→形容词（-able/-ive）、形容词→副词（-ly）以及不规则转换（good→well、
man→men 等），支持规则查询、单词转换查询、四选一测验与卡片/练习纸/演示页
HTML 生成。本工具只覆盖小学阶段最常见的转换后缀，不含完整英语语法体系。

## 特性

- 内置 34 组词性转换对，每组含原词、原词性、转换后词、转换后词性、规则类别与例句
- 内置 12 条词性转换规则表，覆盖常见后缀与不规则转换
- `find` 查询某个原词的全部常见转换（如 act → action / actor / active）
- `transform` 输出单个转换的规则说明与例句
- `quiz` 四选一测验：给词选正确转换、给转换选规则，选项互不相同且含正确答案
- `cards` / `sheet` / `demo` 生成正反面卡片、A4 练习纸与后缀规则树演示页 HTML
- 同一种子生成结果完全一致（seed 可复现），便于课堂讲解与批改
- 全部输出经 HTML 转义，安全可打印；零第三方依赖，仅用 Python 标准库

## 安装

本项目不依赖第三方库，克隆后直接在仓库目录运行即可：

```bash
cd conversion
python3 -m conversion --help
```

也可通过 pip 安装后使用 console script：

```bash
pip install .
conversion rules
```

## 使用

### rules：输出词性转换规则表

```bash
python3 -m conversion rules
```

实际输出（节选）：

```
共 12 条词性转换规则（覆盖常见后缀，不含完整语法体系）：

[-tion] 动词 → 名词（加后缀），例：act → action
[-ment] 动词 → 名词（加后缀），例：move → movement
[-er] 动词 → 名词（加后缀），例：teach → teacher
[-ing] 动词 → 名词（加后缀），例：swim → swimming
[-ful] 名词 → 形容词（加后缀），例：beauty → beautiful
[-ous] 名词 → 形容词（加后缀），例：danger → dangerous
[-y] 名词 → 形容词（加后缀），例：rain → rainy
[-al] 名词 → 形容词（加后缀），例：nature → natural
[-able] 动词 → 形容词（加后缀），例：enjoy → enjoyable
[-ive] 动词 → 形容词（加后缀），例：create → creative
[-ly] 形容词 → 副词（加后缀），例：quick → quickly
[不规则] 形容词 → 副词（不规则），例：good → well
```

### find：查询某个原词的全部常见转换

```bash
python3 -m conversion find --word act
```

实际输出：

```
『act』的常见词性转换（共 3 组）：

act（动词）→ action（名词）
  规则：动词加后缀 -tion 变名词
  例句：His brave action saved the little boy.

act（动词）→ actor（名词）
  规则：动词加后缀 -or 变名词（人）
  例句：The actor acts in the film.

act（动词）→ active（形容词）
  规则：动词加后缀 -ive 变形容词
  例句：She is active in class.
```

### transform：输出转换规则说明与例句

```bash
python3 -m conversion transform --word beauty
```

实际输出：

```
转换规则：beauty → beautiful
规则说明：beauty（名词）通过规则『名词 y 变 i 加后缀 -ful 变形容词』变为 beautiful（形容词）
例句：The flowers are beautiful in spring.
```

### quiz：四选一测验

```bash
python3 -m conversion quiz --count 3 --seed 1
```

实际输出：

```
第 1 题：『teach』变成『teacher』用的是什么规则？
  A. 形容词加后缀 -ly 变副词
  B. 动词加后缀 -er 变名词（人）
  C. 动词加后缀 -tion 变名词
  D. 名词加后缀 -ful 变形容词
正确答案：B

第 2 题：『sun』（名词）可以转换成哪个形容词？
  A. loudly
  B. windy
  C. dangerous
  D. sunny
正确答案：D

第 3 题：『decide』（动词）可以转换成哪个名词？
  A. windy
  B. decision
  C. invention
  D. changeable
正确答案：B
```

### cards / sheet / demo：生成 HTML

```bash
python3 -m conversion cards -o cards.html            # 正反面转换卡
python3 -m conversion sheet --count 8 --seed 1 -o sheet.html            # A4 练习纸
python3 -m conversion sheet --count 4 --seed 1 --answers -o sheet.html  # 附加答案页
python3 -m conversion demo -o demo.html             # 后缀规则树演示页
```

生成的文件用浏览器打开即可查看或打印。

### 参数

| 子命令 | 参数 | 说明 | 默认值 |
| --- | --- | --- | --- |
| rules | 无 | 输出词性转换规则表 | - |
| find | `--word` | 原词（英文单词），未知词会报错并列出可选词 | 必填 |
| transform | `--word` | 原词（英文单词），未知词会报错并列出可选词 | 必填 |
| quiz | `--count` | 题目数量，1 到 30 | 10 |
| quiz | `--seed` | 随机种子，0 到 2**31-1 | 1 |
| cards | `-o/--output` | 输出 HTML 文件路径 | 必填 |
| sheet | `--count` | 题目数量，1 到 30 | 8 |
| sheet | `--seed` | 随机种子，0 到 2**31-1 | 1 |
| sheet | `-o/--output` | 输出 HTML 文件路径 | 必填 |
| sheet | `--answers` | 附加答案页 | 关闭 |
| demo | `-o/--output` | 输出 HTML 文件路径 | 必填 |

### 退出码

| 退出码 | 含义 |
| --- | --- |
| 0 | 执行成功 |
| 2 | 输入非法（未知单词、数量或种子超范围、写入文件失败等） |

## 作为库使用

```python
from conversion import (
    PAIRS, RULES, find_conversions, make_quiz, make_questions,
    normalize_word, render_cards, render_demo, render_sheet, transform_info)

# 查询 act 的全部常见转换
pairs = find_conversions("act")          # action / actor / active
print(pairs[0].converted)                # action

# 查看 beauty 的转换规则说明与例句
rule, explanation, example = transform_info("beauty")
print(rule)                              # beauty → beautiful

# 生成 10 道四选一测验（seed 一致则结果一致）
items = make_quiz(10, seed=1)
print(items[0].options[items[0].correct])  # 正确答案

# 生成 8 道练习纸题目（四种题型轮换）
questions = make_questions(8, seed=1)
print(questions[0].question, questions[0].answer)

# 生成 HTML
cards_html = render_cards()
sheet_html = render_sheet(questions, answers=True)
demo_html = render_demo()
```

## 开发与测试

仓库使用 unittest 测试，共 117 个测试方法，覆盖内置数据校验（数量、原词唯一、
字段非空）、normalize/find/transform 的边界与错误处理、四选一选项质量、
种子可复现、HTML 可解析性、全部子命令与包级 API。测试产物写入临时目录，
不会留在仓库内。

```bash
cd conversion
python3 -m unittest discover -s tests -v
```

同时支持 Python 3.9 及以上版本，语法兼容 3.9（不使用 3.10+ 独有的类型语法）。

## License

[MIT](LICENSE) © 2026 eastyou
