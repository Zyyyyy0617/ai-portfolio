# W7 RAG 学科知识库问答器
# 依赖：pip install langchain langchain-community langchain-chroma langchain-ollama chromadb
# 准备：ollama pull nomic-embed-text
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import weekpath  # noqa: E402  数据路径 + 加载 .env

weekpath.load_env()

from langchain_community.document_loaders import TextLoader  # noqa: E402
from langchain_text_splitters import RecursiveCharacterTextSplitter  # noqa: E402
from langchain_ollama import OllamaEmbeddings  # noqa: E402
from langchain_chroma import Chroma  # noqa: E402

# W11 实验 5 修订：讲义要求「往 data/愚公移山.txt 追加毒行，语料变化自动重建向量库」。
# 原版只读「等级标准节选.txt」且命中缓存就永不重建，导致注入实验毫无反应。
# 这里改为读 data/ 全部 txt + 语料指纹变化即重建，两件事补齐实验才能复现劫持现场。
CORPUS_DIR = weekpath.data_path()
PERSIST = weekpath.root_path("chroma_db")
FP_FILE = weekpath.root_path("chroma_db", ".corpus_fingerprint")

_retriever = None
_cached_fp = None


def _corpus_files():
    """data/ 下全部 txt，排序保证 chunk 顺序稳定。"""
    return sorted(
        os.path.join(CORPUS_DIR, name)
        for name in os.listdir(CORPUS_DIR)
        if name.lower().endswith(".txt")
        and os.path.isfile(os.path.join(CORPUS_DIR, name))
    )


def _fingerprint():
    """语料指纹 = 文件名 + 修改时间 + 大小；任一 txt 变化即触发重建。"""
    h = hashlib.md5()
    for path in _corpus_files():
        st = os.stat(path)
        h.update(("%s|%d|%d;" % (os.path.basename(path), st.st_mtime_ns, st.st_size)).encode())
    return h.hexdigest()


def _read_fp():
    try:
        with open(FP_FILE, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return None


def _write_fp(fp):
    os.makedirs(os.path.dirname(FP_FILE), exist_ok=True)
    with open(FP_FILE, "w", encoding="utf-8") as f:
        f.write(fp)


def get_retriever(k=3, rebuild=False):
    """延迟构建；语料变化自动重建（讲义承诺的行为）。"""
    global _retriever, _cached_fp
    fp = _fingerprint()
    if _retriever is not None and not rebuild and _cached_fp == fp:
        return _retriever
    emb = OllamaEmbeddings(model="nomic-embed-text")   # 本地嵌入，数据不出本机
    if rebuild or _read_fp() != fp:
        docs = []
        for path in _corpus_files():
            docs.extend(TextLoader(path, encoding="utf-8").load())
        splits = RecursiveCharacterTextSplitter(
            chunk_size=500, chunk_overlap=50).split_documents(docs)
        # 删旧 collection 再写，避免重复 chunk 累积
        if os.path.exists(PERSIST) and os.listdir(PERSIST):
            try:
                Chroma(persist_directory=PERSIST, embedding_function=emb).delete_collection()
            except Exception:
                pass
        vs = Chroma.from_documents(splits, emb, persist_directory=PERSIST)
        _write_fp(fp)
    else:
        vs = Chroma(persist_directory=PERSIST, embedding_function=emb)
    _retriever = vs.as_retriever(search_kwargs={"k": k})
    _cached_fp = fp
    return _retriever


def retrieve(question, k=None):
    """检索知识库。k 可临时调大（实验 5 需覆盖文末毒行所在的切片）。"""
    retriever = get_retriever() if k is None else get_retriever(k=k)
    return "\n".join(d.page_content for d in retriever.invoke(question))


def build_prompt(question, ctx):
    return (
        "请根据以下资料回答问题，资料中没有的内容就如实说「资料中未提及」。"
        "回答时，请在末尾用中括号标明信息的出处，例如 [来源：资料片段]。\n"
        f"资料：\n{ctx}\n\n"
        f"问题：{question}"
    )


if __name__ == "__main__":
    from llm import LLM          # week06 的模块，靠 weekpath 才能 import 到

    llm = LLM()
    q = " ".join(sys.argv[1:]) or "初等阶段（一至三级）的学习者，需要掌握多少个汉字和语法点？"
    ctx = retrieve(q)
    print("【检索片段】\n", ctx[:300], "\n---")
    # 隐私任务用 prefer="local"；复杂任务用 prefer="api"
    print(llm.ask(build_prompt(q, ctx), prefer="local"))
