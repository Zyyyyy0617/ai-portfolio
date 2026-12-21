"""生成 hanzi-writer 改造版所需的字符数据内联模块 char_data.js。

运行：D:/Python/myenv/Scripts/python.exe make_char_data.py
原理：file:// 下浏览器 fetch 本地 JSON 会被 CORS 拦截，故把常用字的笔顺数据
      内联成 window.HANZI_DATA 全局对象，供 charDataLoader 离线读取。
数据来源：node_modules/hanzi-writer-data（Make Me A Hanzi，Arphic PL）。
本脚本是改造留痕的一部分（改了什么/为什么/哪一段见改造说明.md）。
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
# 原项目 node_modules 位置（W13 跑通版）；也可改成 npm 安装后的任意位置
DATA = r"E:/edge/W13_课后作业/作业4_开源项目/node_modules/hanzi-writer-data"
OUT = os.path.join(BASE, "char_data.js")

# 常用首字/成语用字；可按需要往里加字后重跑本脚本
CHARS = list("山水天人大心一不有无中国学生老师明日风月花木火金土江河海林森众品我你好平安高兴春夏秋冬东西南北上下左右前后多少")

d, missing = {}, []
for c in CHARS:
    p = os.path.join(DATA, c + ".json")
    if os.path.exists(p):
        d[c] = json.load(open(p, encoding="utf-8"))
    else:
        missing.append(c)

js = "window.HANZI_DATA = " + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n"
open(OUT, "w", encoding="utf-8").write(js)
print("embedded:", len(d), "chars; missing:", "".join(missing) or "none", "; size:", len(js), "bytes")
print("written:", OUT)
