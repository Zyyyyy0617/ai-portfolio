# 华文小助手 v2.0（Capstone）

> 国际中文教学智能体：会备课、会批改、会陪练、能看图出题。由一学期 W6–W14 产出装配而成，壳为 Streamlit（W15 `app.py`）。

## 一、安装

```bash
# Python 3.13，进入骨架根目录
cd E:/edge/111
pip install -r requirements.txt          # openai / requests / python-dotenv / streamlit / chromadb 等
# 密钥：复制 .env.example 为 .env，填入你本人申请的 key（DEEPSEEK_API_KEY 必填；
#       图像 DASHSCOPE_API_KEY、语音 OPENAI_API_KEY 按需填；.env 绝不提交）
# 可选本地模型：ollama pull qwen2.5:0.5b 与 nomic-embed-text（断网兜底用）
```

## 二、启动

```bash
# 主入口：备课方案（浏览器打开 http://localhost:8501）
streamlit run week15_部署/app.py
# 端口占用：streamlit run week15_部署/app.py --server.port 8502

# 学科小游戏（纯前端，双击即玩）：week13_小游戏/subject_game.html
# 看图写话（需 DASHSCOPE_API_KEY）：python week14_多模态/multimodal.py
```

页面用法：输入课文名（如"愚公移山"）→ 可选启用 RAG → 选引擎（本地优先/云端优先）→ 点"生成备课方案"。

## 三、已知限制

1. **本地 Ollama**：未启动或未 `ollama pull nomic-embed-text / qwen2.5:0.5b` 时，本地链路失败；此时选"云端优先"或按 `llm.py` 的双向兜底自动切换。
2. **云端密钥**：云端功能需本人 key；图像/语音链路的 `DASHSCOPE_API_KEY`/`OPENAI_API_KEY` 未填时对应功能跳过，属正常。
3. **语音链路**：浏览器麦克风需 HTTPS 或 localhost；手机跨端需隧道（下周部署收官）。纯自编提示音不能用于流利度点评。
4. **数据边界**：真实学生录音/照片/作文须先脱敏授权；`data/private/` 不进公开仓库；`.env` 绝不提交。
5. **RAG 语料**：`chroma_db/` 仅含课程节选语料（如《愚公移山》），非全量教材，答案以教材与官方《等级标准》为准。

## 四、目录结构

```
week06_双引擎/   llm.py           双引擎大脑
week07_RAG/      rag_qa.py        知识库问答
week08_助手v1.0/ assistant_v1.py  助手基线
week09_工具调用/ tool_agent.py    工具能力
week10_MCP/      hsk_mcp_server.py HSK 词表工具
week11_智能体/   planner_agent.py 备课规划
week12_低代码/   system_prompt.md 反馈三段式
week13_小游戏/   subject_game.html 成语接龙 + faces/
week14_多模态/   multimodal.py    图像 + 语音
week15_部署/     app.py           Streamlit 壳（主入口）
```

## 五、AI 使用披露（下周项目报告必写，缺段是红线）

本项目中，代码骨架由课程提供，W12–W14 的改造与文档整理有 AI 辅助参与；所有改动均经本人阅读、按周提交清单留痕（见各周 `作业N_提交清单.md` 与 `改造说明.md`）。无真实 API key、无真实学生数据进入仓库。
