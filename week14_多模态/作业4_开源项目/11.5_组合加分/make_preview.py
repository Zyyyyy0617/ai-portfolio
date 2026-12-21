# -*- coding: utf-8 -*-
"""11.5 组合式使用与创新 —— 生字预习三件套生成器

一条链路组合 3 个开源项目，各司其职：
  1) jieba        (MIT) 中文分词         -> 切出词语
  2) pypinyin     (MIT) 汉字注音         -> 给每个词标拼音
  3) hanzi-writer (MIT) 笔顺演示         -> 逐字动画写字

教学问题：初级汉语学习者预习课文时，需要同时看到「词怎么切、字怎么读、笔顺怎么写」。
单个库只能做其中一环：jieba 不注音、pypinyin 不分词、hanzi-writer 不认词。
三者组合成一张「生字预习卡」——任何单库都做不到。

运行：D:/Python/myenv/Scripts/python.exe make_preview.py
依赖：pip install jieba pypinyin（均 MIT）；hanzi-writer 库与笔顺数据随包离线提供。
"""
import os
import json
import html

import jieba
from pypinyin import pinyin, Style

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_SRC = r"E:\edge\W13_课后作业\作业4_开源项目\node_modules\hanzi-writer-data"

# 预习课文（自编，无真实学生数据）——国际中文初级例句
SENTENCE = "我的学生明天在公园里看书，老师教汉字。"


def step1_jieba(sentence):
    """环节 1：jieba 分词——独立可跑。"""
    return [w for w in jieba.cut(sentence) if w.strip() and w != "，"]


def step2_pypinyin(words):
    """环节 2：pypinyin 注音——独立可跑。"""
    out = []
    for w in words:
        py = " ".join(x[0] for x in pinyin(w, style=Style.TONE))
        out.append((w, py))
    return out


def step3_hanzi_data(words):
    """环节 3：抽取需演示笔顺的汉字，从 hanzi-writer-data 取数据。"""
    chars = sorted({c for w, _ in words for c in w if "\u4e00" <= c <= "\u9fff"})
    data = {}
    missing = []
    for c in chars:
        p = os.path.join(DATA_SRC, c + ".json")
        if os.path.exists(p):
            data[c] = json.load(open(p, encoding="utf-8"))
        else:
            missing.append(c)
    return data, missing


def build_html(words, data):
    """把三环结果组装成一张生字预习卡（纯前端，离线可开）。"""
    cards = []
    for w, py in words:
        hanzi = "".join(c for c in w if "\u4e00" <= c <= "\u9fff")
        if not hanzi:
            continue
        # 词语卡：词 + 拼音 + 每个字的笔顺演示位
        slots = "".join(
            '<div class="zi"><div class="zi-py">%s</div>'
            '<div class="hanzi" data-ch="%s"></div></div>' % (
                html.escape(" ".join(x[0] for x in pinyin(c, style=Style.TONE))),
                html.escape(c))
            for c in hanzi
        )
        cards.append(
            '<div class="card"><div class="word">%s</div>'
            '<div class="word-py">%s</div><div class="zis">%s</div></div>'
            % (html.escape(w), html.escape(py), slots)
        )
    js_data = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return HTML_TPL % ("".join(cards), js_data)


HTML_TPL = r"""<!doctype html><html lang="zh"><head><meta charset="utf-8">
<title>生字预习三件套 · 11.5 组合加分</title>
<style>
body{font-family:"Microsoft YaHei",sans-serif;background:#f4f6f8;margin:0;padding:24px;color:#1c2430}
.wrap{max-width:1000px;margin:auto;background:#fff;border-radius:12px;padding:26px 30px;box-shadow:0 4px 18px #0001}
h1{font-size:21px;margin:0 0 4px}.sub{color:#667;font-size:12px;margin-bottom:18px}
.chain{background:#eef6ff;border-left:4px solid #48c;padding:8px 14px;font-size:13px;margin-bottom:18px;border-radius:4px}
.cards{display:flex;flex-wrap:wrap;gap:12px}
.card{border:1px solid #e2e8f0;border-radius:10px;padding:12px 14px;min-width:104px;text-align:center;background:#fcfdfe}
.word{font-size:20px;font-weight:700}.word-py{color:#2a7;font-size:13px;margin:2px 0 8px}
.zis{display:flex;gap:6px;justify-content:center}
.zi-py{font-size:11px;color:#888}.hanzi{width:56px;height:56px;border:1px dashed #ccd;border-radius:6px}
button{font-family:inherit;font-size:13px;padding:6px 14px;margin:0 6px 14px 0;border:0;border-radius:6px;background:#48c;color:#fff;cursor:pointer}
.tip{font-size:12px;color:#667;margin-top:14px}
</style></head><body><div class="wrap">
<h1>生字预习三件套 <span style="font-size:12px;color:#2a7">11.5 组合加分</span></h1>
<div class="sub">jieba 0.42.1 (MIT) 分词 → pypinyin 0.56.0 (MIT) 注音 → hanzi-writer 3.7.3 (MIT) 笔顺 ｜ 课文自编，无真实学生数据</div>
<div class="chain">链路：一句课文 → ① jieba 切词 → ② pypinyin 逐词注音 → ③ hanzi-writer 逐字笔顺动画。单用任一库都只能完成一环。</div>
<div><button onclick="all_write()">▶ 演示全部笔顺</button><button onclick="HanziWriter && 0">　</button></div>
<div class="cards">%s</div>
<div class="tip">点击每个汉字方框可单独重播笔顺。库源码未改，全部走官方 create 回调。</div>
</div>
<script src="vendor/hanzi-writer.min.js"></script>
<script>window.HANZI_DATA=%s;</script>
<script>
var writers=[];
document.querySelectorAll('.hanzi').forEach(function(el){
  var ch=el.getAttribute('data-ch');
  if(!window.HANZI_DATA[ch]){el.textContent=ch;return;}
  try{
    var w=HanziWriter.create(el,ch,{charDataLoader:function(c){return window.HANZI_DATA[c];},
      width:56,height:56,padding:4,showOutline:true,strokeAnimationSpeed:1.2,delayBetweenStrokes:220});
    writers.push(w);
  }catch(e){el.textContent=ch;}
});
function all_write(){writers.forEach(function(w,i){setTimeout(function(){w.animateCharacter();},i*260);});}
</script></body></html>"""


if __name__ == "__main__":
    words = step1_jieba(SENTENCE)
    print("【环节1 jieba 分词】", " / ".join(words))
    paired = step2_pypinyin(words)
    print("【环节2 pypinyin 注音】", "  ".join("%s(%s)" % (w, p) for w, p in paired))
    data, missing = step3_hanzi_data(paired)
    print("【环节3 hanzi-writer 笔顺数据】", len(data), "字；缺字：", "".join(missing) or "无")
    out = os.path.join(HERE, "生字预习三件套.html")
    open(out, "w", encoding="utf-8").write(build_html(paired, data))
    print("【组合成品】", out)
    # 供截图/核对用的独立证据
    ev = os.path.join(HERE, "evidence")
    open(os.path.join(ev, "环节1_jieba分词.txt"), "w", encoding="utf-8").write(" / ".join(words))
    open(os.path.join(ev, "环节2_pypinyin注音.txt"), "w", encoding="utf-8").write("\n".join("%s\t%s" % (w, p) for w, p in paired))
    print("证据已写入 evidence/")
