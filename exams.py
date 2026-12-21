"""Render the two past papers from the local, reviewed question bank."""
import json
from html import escape
from pathlib import Path

BASE = 'https://github.com/EmptyBlueBox/Reinforcement_Learning-2024Fall-PKU/blob/main/Final/2023-'
SOURCES = {
    '2023': f'<a href="{BASE}Question.md">EmptyBlueBox · 原题</a> / <a href="{BASE}Answer.md">仓库答案</a>',
    '2024': '《往年题2024.pdf》 · 2024–2025 秋季学期，页码按 PDF 文件计',
}
READING = {
    'dqn': ('DQN 算法 1', 'https://web.stanford.edu/class/psych209/Readings/MnihEtAlHassibis15NatureControlDeepRL.pdf#page=7'),
    'duel': ('Dueling DQN', 'https://proceedings.mlr.press/v48/wangf16.html'),
    'per': ('优先经验回放', 'https://arxiv.org/abs/1511.05952'),
    'trpo': ('TRPO 向量积实现', 'https://spinningup.openai.com/en/latest/algorithms/trpo.html'),
    'ppo': ('PPO 原论文', 'https://arxiv.org/abs/1707.06347'),
    'imp': ('IMPALA', 'https://proceedings.mlr.press/v80/espeholt18a.html'),
    'seed': ('SEED RL', 'https://arxiv.org/abs/1910.06591'),
    'dou': ('DouZero', 'https://arxiv.org/abs/2106.06135'),
    'pid': ('PerfectDou', 'https://arxiv.org/abs/2203.16406'),
    'a2c': ('A2C 原始说明', 'https://openai.com/index/openai-baselines-acktr-a2c/'),
    'td': ('教材 §6.3','https://www.andrew.cmu.edu/course/10-703/textbook/BartoSutton.pdf#page=150'),
    'diff': ('教材 §10.3','https://web.stanford.edu/class/psych209/Readings/SuttonBartoRL.pdf#page=253'),
}
REFS = {'2023': {23:'dqn',25:'duel per',33:'trpo',35:'ppo',48:'imp seed',49:'imp seed',50:'imp seed',58:'dou pid'},
        '2024': {26:'td',39:'diff',41:'dqn',43:'dqn',49:'a2c'}}


def paper(year, rows):
    anchor = 'exam' + year
    grid, review, key, cards = [], [], [], []
    for i, (stem, options, original, page, title, body, result, source) in enumerate(rows, 1):
        target = f'{anchor}-q{i}'
        loc = f'PDF 第 {page} 页' if page else 'GitHub 原卷'
        grid.append(f'<a href="#{target}" title="{escape(title)}">{i:02}</a>')
        if source:
            review.append(f'<a href="#{target}">{i:02} {escape(title)}</a>')
        key.append(f'<a href="#{target}" class="{"flag" if source else ""}"><small>{i:02}</small>{escape(result)}</a>')
        links = [f'<a href="{READING[k][1]}">{READING[k][0]}</a>' for k in REFS[year].get(i,'').split()]
        evidence = ' · '.join(filter(None,[escape(source),*links]))
        choices = ''.join(f'<li><b>{letter}.</b> {escape(option)}</li>' for letter,option in zip('ABCD',options))
        # Original papers are single choice. Accept either defensible answer.
        accepted = {'B、C 均可':'BC', 'B、C 均错':'BC', 'A、C 均错':'AC',
                    'A、D 均对':'AD', 'B（C 也过强）':'BC', 'A（目标简写）':'A'}
        key_letters = accepted.get(result, result if result in 'ABCD' else '')
        mode = 'review' if not key_letters else 'single'
        cards.append(f"""<article class="question" id="{target}" data-key="{key_letters}" data-mode="{mode}">
<div class="eyebrow">{year} 年卷 / 第 {i:02} 题 · {loc}</div><h3>{escape(title)}</h3>
<p class="stem">{escape(stem)}</p><ol class="options">{choices}</ol>
<details open class="solution"><summary>答案与解析</summary>
<div class="answer">核对结论　{escape(result)}</div><p class="muted">原标答　{original}</p>
<p class="{'note' if source else 'explanation'}">{escape(body)}</p>
{f'<aside class="extension"><h4>核对依据与延伸阅读</h4>{evidence}</aside>' if evidence else ''}
</details><a class="back-paper" href="#{anchor}">↑ 返回 {year} 年题号导航</a></article>""")
    return f"""<section class="homework paper" id="{anchor}"><div class="eyebrow">PAST PAPER / {year}</div>
<h2>{year} 年期末试题</h2><p class="muted">{len(rows)} 题 · {SOURCES[year]}</p>
<div class="paper-grid">{''.join(grid)}</div>
<details class="overview" open><summary>争议与条件说明 · {len(review)} 题</summary>
<p>点击题名查看原标答、判断依据与适用条件。无法给出唯一可靠答案的题目会注明不确定或列出多个成立的选项。</p>
<div class="review-links">{''.join(review)}</div></details>
<details class="overview" open><summary>答案速查 · 核对版</summary><div class="paper-key">{''.join(key)}</div></details>
{''.join(cards)}</section>"""


def render_papers():
    data = json.loads(Path(__file__).with_name('exams.json').read_text(encoding='utf8'))
    return ''.join(paper(y, rows) for y, rows in data.items())
