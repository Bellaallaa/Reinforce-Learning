"""Build the offline reading and practice edition."""
from pathlib import Path
from html import escape
import json, re

ROOT = Path(__file__).resolve().parent
def read(name):
    return (ROOT/name).read_text(encoding='utf-8-sig')

lessons = dict(line.split(" ", 1) for line in read("lessons.txt").splitlines() if line)
terms = [line.split(" ", 1) for line in read("basics.txt").splitlines() if line]
lesson_ids = {}
for line in read("lesson_map.txt").splitlines():
    group, *ids = line.split()
    anchor = group if group.startswith("hw") else "exam" + group
    for i, keys in enumerate(ids, 1):
        num = i+1 if group=="hw11" and i>=2 else i
        lesson_ids[f"{anchor}-q{num}"] = keys.split(".")
assert len(lesson_ids) == 204


def guidance(target, text):
    blocks = []
    for name in lesson_ids[target]:
        parts = lessons[name].split("|")
        assert len(parts) >= 3, name
        intro, formula, *steps = parts
        blocks.append('<div class="walk"><p>'+escape(intro)+'</p><div class="example">'+
                      escape(formula).replace("~","<br>")+'</div>'+
                      ''.join('<p>'+escape(t)+'</p>' for t in steps)+'</div>')
    definitions = []
    for aliases, definition in terms:
        for word in aliases.split('/'):
            word = word.replace("_", " ")
            pattern = r"(?<![a-zA-Z])"+re.escape(word)+r"(?![a-zA-Z])" if word.isascii() else re.escape(word)
            if re.search(pattern, text, re.I):
                definitions.append('<li>'+escape(definition)+'</li>')
                break
    glossary = ('<div class="terms"><strong>题中名词速查</strong><ul>'+
                ''.join(definitions)+'</ul></div>') if definitions else ''
    return glossary + ''.join(blocks)


def card(anchor, label, number, stem, choices, key, mode, conclusion, note, original='', source=''):
    target = f'{anchor}-q{number}'
    options = ''.join(f'<li><b>{letter}.</b> {escape(option)}</li>' for letter,option in zip('ABCDEFGH',choices))
    kind = '多选题' if mode.startswith('multi') else '判断题' if len(choices)==2 else '单选题'
    hint = f' · 原标答 {original}' if original and original!=conclusion else ''
    ref = f'<small>{escape(source)}</small>' if source else ''
    warning = ' caution' if 'review' in mode or hint else ''
    return f"""<article class="question" id="{target}" data-mode="{mode}" data-key="{key}">
<div class="eyebrow">{label}　/　第 {number:02} 题　·　{kind}</div>
<h3 class="stem">{stem}</h3><ol class="options">{options}</ol>
<details open class="solution{warning}"><summary>答案与解析</summary>
<div class="answer"><strong>答案　{escape(conclusion)}</strong>{hint}</div>
<p class="reason">{escape(note)}</p>
{guidance(target, ' '.join([stem,*choices,note]))}{ref}</details></article>"""

def render(questions, assignments):
    notes = dict(line.split(' ',1) for line in read('review.txt').splitlines() if line)
    assert len(notes)==len(questions)==84
    nav,sections=[],[]
    def section(anchor,title,rows,description=''):
        nav.append(f'<a href="#{anchor}">{title}<span>{len(rows)}</span></a>')
        links=''.join(f'<a href="#{anchor}-q{i}">{i:02}</a>' for i,_ in rows)
        grid=f'<details class="jump"><summary>跳至题号</summary><div>{links}</div></details>' if len(rows)>15 else ''
        sections.append(f'<section id="{anchor}"><h2>{title}</h2>{description}{grid}'+''.join(c for _,c in rows)+f'<a class="top" href="#{anchor}">↑ 回到本组开头</a></section>')
    nav.append('<b>作业题 · 84</b>')
    for hw,title,_ in sorted(assignments):
        rows=[]
        for h,i,_,stem,choices,ans,*_ in questions:
            if h!=hw: continue
            multi=isinstance(ans,tuple)
            key=''.join(chr(65+k) for k in (ans if multi else [ans]))
            mode='multi' if multi else 'single'
            conclusion='、'.join(key)
            if (h,i) in {(4,1),(10,3),(11,1),(12,3)}:
                mode='multi-review' if multi else 'review'
                conclusion='不确定 · 建议 '+conclusion
            rows.append((i,card(f'hw{h}',f'作业 {h}',i,stem,choices,key,mode,conclusion,notes[f'{h}.{i}'])))
        section(f'hw{hw}',f'{hw:02}　{title}',rows,'<small>原截图缺第 2 题，沿用原题号。</small>' if hw==11 else '')
    nav.append('<b>考试题 · 120</b>')
    for year,items in json.loads(read('exams.json')).items():
        rows=[]
        for i,(stem,choices,old,page,_,note,result,source) in enumerate(items,1):
            accepted={'B、C 均可':'BC','B、C 均错':'BC','A、C 均错':'AC','A、D 均对':'AD','B（C 也过强）':'BC','A（目标简写）':'A'}
            key=accepted.get(result,result if result in 'ABCD' else '')
            mode='single' if key else 'review'
            source=source.split('，教材')[0]
            if source.startswith('课件未'): source=''
            rows.append((i,card('exam'+year,year+' 年卷',i,escape(stem),choices,key,mode,result,note,old,source)))
        assert len(rows)==60
        section('exam'+year,year+' 年期末试题',rows)
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>强化学习 · 考前复习</title><style>{read('styles.css')}</style></head>
<body><header><a class="brand" href="#start">强化学习 <span>/ 考前复习</span></a>
<div><button id="study" aria-pressed="false">自测模式</button> <button id="print">打印 / PDF</button></div></header>
<div class="layout" id="start"><nav aria-label="题目目录">{''.join(nav)}</nav>
<main><div class="intro"><h1>强化学习 · 从零开始读题</h1>
<p>每题先说明为什么这样选，再用例子拆解相关概念和公式。题中名词随解析一起显示。想自己练习时，切换到自测模式。</p>
<div><a href="#hw1">作业题 · 84</a><a href="#exam2023">2023 年卷 · 60</a><a href="#exam2024">2024 年卷 · 60</a></div></div>
{''.join(sections)}
<footer>2023 年卷来自 EmptyBlueBox 的 <a href="https://github.com/EmptyBlueBox/Reinforcement_Learning-2024Fall-PKU/blob/main/Final/2023-Question.md">原题</a>和<a href="https://github.com/EmptyBlueBox/Reinforcement_Learning-2024Fall-PKU/blob/main/Final/2023-Answer.md">答案</a>。2024 年卷来自《往年题2024.pdf》。有争议的题目保留原标答供对照。</footer>
</main></div><script>{read('app.js')}</script></body></html>"""

