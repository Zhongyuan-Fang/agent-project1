import os
import json
import pandas as pd
import sqlite3
import streamlit as st
from openai import OpenAI

try:
    api_key = st.secrets["DEEPSEEK_API_KEY"]
    base_url = st.secrets["DEEPSEEK_BASE_URL"]
except KeyError:
    st.error("❌ 缺少DeepSeek密钥，请配置Secrets")
    st.stop()

client = OpenAI(
    api_key=api_key,
    base_url=base_url
)



# ===================== Skill 函数 =====================
# Skill2：读取已经采集入库的热点（只读，不采集；采集交给 collect_hot_query.py）
def get_hot_queries():
    conn = sqlite3.connect("hot_query.db")
    df = pd.read_sql("""
        SELECT DISTINCT query, normalized_score AS hot_score
        FROM hot_queries
        ORDER BY normalized_score DESC
    """, conn)
    conn.close()
    return df.to_dict("records")

# Skill1：电商意图识别
def filter_ecommerce_query(raw_query: str):
    prompt = f"""
    判断搜索query是否带有电商购买、选购、比价、避坑、推荐的消费意向。
    只输出JSON：{{"is_ecom": true/false, "reason": "简短理由"}}
    query：{raw_query}
    """
    try:
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        return json.loads(resp.choices[0].message.content)
    except Exception as e:
        st.error(f"意图识别异常：{e}")
        return {"is_ecom": False, "reason": "识别失败"}

# Skill3：SKU匹配
sku_pool = [
    {"id": "sku001", "name": "UPF50 大檐防晒帽", "卖点": "防紫外线、可折叠、透气"},
    {"id": "sku002", "name": "350ml 便携随行水杯", "卖点": "防漏、轻便、耐高温"},
    {"id": "sku003", "name": "迷你桌面除湿机", "卖点": "静音、体积小、宿舍可用"},
    {"id": "sku004", "name": "简约通勤帆布包", "卖点": "自重轻、多隔层、耐磨"},
    {"id": "sku005", "name": "凉感冰丝运动短袖", "卖点": "速干透气、弹力好"},
]

def match_sku(query):
    prompt = f"""
    根据搜索词：{query}，从下面商品列表里选出最合适的一个商品，只返回商品的json，不要额外文字。
    商品列表：{sku_pool}
    """
    try:
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        return json.loads(resp.choices[0].message.content)
    except Exception as e:
        st.error(f"SKU匹配异常：{e}")
        return None

# Skill4：生成带货文案
def generate_copy(query, sku_info):
    prompt = f"""
    根据搜索词：{query}，商品信息：{sku_info}
    写适合搜索种草的标题+文案，简短自然。输出格式：标题：xxx 文案：xxx
    """
    try:
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        return resp.choices[0].message.content
    except Exception as e:
        st.error(f"文案生成异常：{e}")
        return None

# 合规校验节点
def content_check(text):
    prompt = f"""
    判断下面文案是否有灌水、硬广、违规内容。只输出：通过 / 警告 / 拦截，附带一句简短理由
    内容：{text}
    """
    try:
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        return resp.choices[0].message.content
    except Exception as e:
        st.error(f"校验异常：{e}")
        return "校验失败"

# Skill5：评论话术
def gen_comment_closer(sku_info, article_text):
    prompt = f"""
    根据商品信息和种草文案，写2-3条自然的评论区答疑引导话术，不要硬广导流。
    商品：{sku_info}
    文案：{article_text}
    直接返回话术列表
    """
    try:
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        return resp.choices[0].message.content
    except Exception as e:
        st.error(f"评论话术生成异常：{e}")
        return None

# Skill6：复盘诊断
def gmv_retro(records):
    if len(records) == 0:
        return "暂无数据，无法复盘"
    prompt = f"""
    根据这批带货生成记录，从选品、query方向、文案风格三个维度输出简短优化建议。
    记录：{json.dumps(records, ensure_ascii=False)}
    """
    try:
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5
        )
        return resp.choices[0].message.content
    except Exception as e:
        st.error(f"复盘诊断异常：{e}")
        return "复盘失败"

# ===================== 页面样式 =====================
st.set_page_config(
    page_title="电商内容导演工作台",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp {
        background-color: #ffffff;
    }
    section[data-testid="stSidebar"] {
        background-color: #f7f8fa !important;
        width: 220px !important;
    }
    section[data-testid="stSidebar"] .stRadio > div {
        background: transparent;
        box-shadow: none;
        padding: 0;
    }
    section[data-testid="stSidebar"] .stRadio label {
        color: #333 !important;
        font-weight: 500;
        padding: 9px 12px;
        border-radius: 8px;
        margin: 2px 0;
    }
    section[data-testid="stSidebar"] .stRadio input:checked + div {
        background-color: #e63946 !important;
        color: white !important;
        border-radius: 8px;
    }
    .sidebar-brand {
        font-size: 17px;
        font-weight: 700;
        color: #e63946;
        padding: 12px 8px 16px 8px;
        border-bottom: 1px solid #eee;
        margin-bottom: 8px;
    }
    .section-title {
        font-size: 16px;
        font-weight: 600;
        color: #222;
        margin: 32px 0 10px 0;
    }
    [data-baseweb="select"], textarea, input {
        border-radius: 10px !important;
    }
    button[kind="primary"] {
        background-color: #e63946 !important;
        border-radius: 8px !important;
        color: white !important;
        font-weight: 500 !important;
    }
</style>
""", unsafe_allow_html=True)

# ===================== 侧边导航 =====================
with st.sidebar:
    st.markdown('<div class="sidebar-brand">🎬 导演台工作台</div>', unsafe_allow_html=True)
    nav = st.radio("", ["内容生产", "历史记录管理"], label_visibility="collapsed")

# session 初始化
if "stat" not in st.session_state:
    st.session_state["stat"] = {
        "gen_count": 0,
        "pass": 0,
        "warn": 0,
        "block": 0
    }
if "records" not in st.session_state:
    st.session_state["records"] = []

# ===================== 内容生产页面 =====================
if nav == "内容生产":
    st.markdown('<h2 style="font-weight:700;color:#222;">你好，今天要生成什么种草内容</h2>', unsafe_allow_html=True)

    st.markdown('<p style="font-size:14px;color:#666;margin-bottom:16px;">数据概览</p>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("累计生成", st.session_state["stat"]["gen_count"])
    c2.metric("通过", st.session_state["stat"]["pass"])
    c3.metric("警告", st.session_state["stat"]["warn"])
    c4.metric("拦截", st.session_state["stat"]["block"])

    st.markdown("<hr style='border-color:#eee;margin:20px 0'>", unsafe_allow_html=True)

    st.markdown('<div class="section-title">🔥 Skill2：热点 Query 选择（来自采集数据库）</div>', unsafe_allow_html=True)
    hot_list = get_hot_queries()
    if not hot_list:
        st.warning("数据库暂无热点词！请在终端运行：python collect_hot_query.py 采集数据")
    else:
        opt_text = [f'{item["query"]} ｜热度：{item["hot_score"]:.1f}' for item in hot_list]
        select_idx = st.selectbox("选择带货热点 Query", range(len(hot_list)), format_func=lambda i: opt_text[i])
        selected_query = hot_list[select_idx]["query"]
        st.info(f"当前选中：{selected_query}")

        if st.button("🔍 Skill1：电商意图识别", type="secondary"):
            intent_res = filter_ecommerce_query(selected_query)
            st.session_state["intent"] = intent_res
            if intent_res["is_ecom"]:
                st.success(f"✅ 具备电商购买意向，理由：{intent_res['reason']}，允许进入选品")
            else:
                st.warning(f"❌ 无电商购买意向：{intent_res['reason']}，不建议带货")

    st.markdown('<div class="section-title">🎯 Skill3：词-SKU 智能匹配</div>', unsafe_allow_html=True)
    if st.button("开始匹配商品SKU", type="primary"):
        sku_result = match_sku(selected_query)
        if sku_result:
            st.session_state["sku"] = sku_result
            st.success("匹配完成")
            st.json(sku_result)

    if "sku" in st.session_state:
        st.markdown('<div class="section-title">✍️ Skill4：AI生成种草文案</div>', unsafe_allow_html=True)
        if st.button("AI生成图文内容", type="primary"):
            copy_result = generate_copy(selected_query, st.session_state["sku"])
            if copy_result:
                st.session_state["article"] = copy_result
                st.session_state["stat"]["gen_count"] += 1
                st.success("生成完毕")

    if "article" in st.session_state:
        st.markdown('<div class="section-title">🧑‍💻 人工编辑</div>', unsafe_allow_html=True)
        edit_content = st.text_area("可以直接修改文案", value=st.session_state["article"], height=200)
        st.session_state["final_text"] = edit_content

        st.markdown('<div class="section-title">🛡️ 反作弊内容校验</div>', unsafe_allow_html=True)
        if st.button("提交校验", type="primary"):
            if not st.session_state.get("final_text", "").strip():
                st.warning("请先编辑文案")
            else:
                check_res = content_check(st.session_state["final_text"])
                st.info("校验结果：" + check_res)
                if check_res.startswith("通过"):
                    st.success("✅ 内容校验通过")
                    st.session_state["stat"]["pass"] += 1
                elif check_res.startswith("警告"):
                    st.warning("⚠️ 警告")
                    st.session_state["stat"]["warn"] += 1
                elif check_res.startswith("拦截"):
                    st.error("❌ 拦截")
                    st.session_state["stat"]["block"] += 1

                record = {
                    "query": selected_query,
                    "sku": json.dumps(st.session_state.get("sku", {}), ensure_ascii=False),
                    "original": st.session_state.get("article", ""),
                    "edited": st.session_state.get("final_text", ""),
                    "check_result": check_res
                }
                st.session_state["records"].append(record)

        if "final_text" in st.session_state and "sku" in st.session_state:
            st.markdown('<div class="section-title">💬 Skill5：评论区导购话术</div>', unsafe_allow_html=True)
            if st.button("生成评论引导话术", type="secondary"):
                comment_text = gen_comment_closer(st.session_state["sku"], st.session_state["final_text"])
                st.session_state["comment"] = comment_text
                st.write(comment_text)

# ===================== 历史&复盘页面 =====================
else:
    st.markdown('<h2 style="font-weight:700;color:#222;">📜 历史记录管理 & 复盘诊断</h2>', unsafe_allow_html=True)
    if st.session_state["records"]:
        df_rec = pd.DataFrame(st.session_state["records"])
        st.dataframe(df_rec, use_container_width=True)
        csv_out = df_rec.to_csv(index=False, encoding="utf-8-sig")
        st.download_button("📥 导出CSV记录", csv_out, "content_records.csv", "text/csv", type="primary")

        st.markdown('<div class="section-title">📊 Skill6：GMV归因复盘</div>', unsafe_allow_html=True)
        if st.button("生成链路优化建议", type="secondary"):
            retro_result = gmv_retro(st.session_state["records"])
            st.text_area("复盘结论", retro_result, height=180)
    else:
        st.info("暂无记录，完成一次内容校验之后会保存记录")
