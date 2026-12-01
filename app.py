# -*- coding: utf-8 -*-
import sys
import os

# 尽量在导入业务模块前启用 UTF-8，避免中文触发 ASCII 编码错误
os.environ["PYTHONIOENCODING"] = "utf-8"
os.environ["PYTHONUTF8"] = "1"
os.environ.setdefault("LANG", "en_US.UTF-8")
os.environ.setdefault("LC_ALL", "en_US.UTF-8")

from pathlib import Path
sys.path.append(str(Path(__file__).parent))

import json
import time
import traceback
import pandas as pd
import sqlite3
import streamlit as st

# ========== 业务模块导入 ==========
from integrations.llm_client import LLMClient
llm = LLMClient()
# 下面这些是你之前的技能文件，保持不变
from skills.hot_query import get_hot_queries
from skills.intent import filter_ecommerce_query
from skills.sku_matcher import match_sku
from skills.copy_generator import generate_copy
from skills.content_checker import content_check
from skills.comment_generator import gen_comment_closer
from skills.retro_analyzer import gmv_retro

DB_PATH = "hot_query.db"

# ===================== 缓存工具函数 =====================
def get_cache(q, style):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT content FROM generated_cache WHERE query=? AND style=?", (q, style))
    r = cur.fetchone()
    conn.close()
    return r[0] if r else None

def save_cache(q, style, text):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT OR REPLACE INTO generated_cache(query, style, content) VALUES (?,?,?)", (q, style, text))
    conn.commit()
    conn.close()

style_prompt_map = {
    "小红书种草风": "写小红书种草文案，带情绪，自然，适合年轻人，适当加emoji，不要硬广",
    "抖音短平快口播": "写抖音口播带货文案，简短有力，节奏快，直接讲卖点",
    "简约朋友圈文案": "简短干净，突出产品卖点，适合朋友圈分享",
    "干货测评风": "偏理性测评，客观讲优缺点，专业克制"
}

# ===================== 页面基础配置 =====================
st.set_page_config(
    page_title="电商内容Agent驾驶舱",
    page_icon="🟣",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===================== 紫色中控风CSS｜玻璃拟态 =====================
st.markdown("""
<style>
    .stApp {
        background-color: #f7f4fc;
    }
    section[data-testid="stSidebar"] {
        background-color: #ffffff !important;
        border-right: 1px solid #e9e3f4;
    }
    section[data-testid="stSidebar"] .stRadio input:checked + div {
        background-color: #7B2CBF !important;
        color: white !important;
        border-radius: 8px;
    }
    .cockpit-title{
        font-size: 24px;
        font-weight:700;
        color:#2b2140;
    }
    .glass-card{
        background: rgba(255,255,255,0.75);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(123, 44, 191,0.18);
        border-radius:14px;
        padding:18px;
        box-shadow: 0 4px 18px rgba(123, 44, 191,0.07);
    }
    .kpi-card{
        background: linear-gradient(135deg, #7B2CBF 0%, #9d4edd 100%);
        color:white;
        border-radius:12px;
        padding:16px;
    }
    button[kind="primary"] {
        background-color: #7B2CBF !important;
        border-radius: 9px !important;
        color: white !important;
        font-weight: 600 !important;
        border: none;
    }
    .section-subtitle{
        font-size:16px;
        font-weight:600;
        color:#3c2e57;
        margin:14px 0 8px 0;
    }
</style>
""", unsafe_allow_html=True)

# ===================== 侧边导航 =====================
with st.sidebar:
    st.markdown("### 🟣 电商内容Agent驾驶舱")
    st.divider()
    nav = st.radio("导航面板", ["中控操作台", "历史记录管理", "📈 数据看板"], label_visibility="collapsed")
    st.divider()
    selected_style = st.selectbox("🎛️ 文案风格档位", list(style_prompt_map.keys()))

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

# ===================== 中控操作台（主驾驶舱页面） =====================
if nav == "中控操作台":
    st.markdown('<div class="cockpit-title">🟣 电商内容Agent 驾驶舱</div>', unsafe_allow_html=True)
    st.caption("热点采集｜意图识别｜商品匹配｜文案生成｜内容风控 全链路智能调度系统")
    st.divider()

    # ---------- 顶部KPI仪表盘（一排指标卡，驾驶舱表头） ----------
    hot_list = get_hot_queries()
    conn_cache = sqlite3.connect(DB_PATH)
    cache_df = pd.read_sql("SELECT * FROM generated_cache", conn_cache)
    conn_cache.close()

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.markdown('<div class="kpi-card">📌 热点Query池<br><span style="font-size:28px;font-weight:bold">'+str(len(hot_list))+'</span></div>', unsafe_allow_html=True)
    with kpi2:
        high_intent = sum(1 for item in hot_list if item.get("intent_score",0)>=7.5)
        st.markdown('<div class="kpi-card">🎯 高意向Query<br><span style="font-size:28px;font-weight:bold">'+str(high_intent)+'</span></div>', unsafe_allow_html=True)
    with kpi3:
        st.markdown('<div class="kpi-card">✍️ 累计生成<br><span style="font-size:28px;font-weight:bold">'+str(st.session_state["stat"]["gen_count"])+'</span></div>', unsafe_allow_html=True)
    with kpi4:
        st.markdown('<div class="kpi-card">⚡ LLM缓存<br><span style="font-size:28px;font-weight:bold">'+str(len(cache_df))+'</span></div>', unsafe_allow_html=True)

    st.divider()

    # ---------- 左右双面板：左侧雷达榜单，右侧控制台 ----------
    panel_left, panel_right = st.columns([1, 1])
    with panel_left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-subtitle">📡 热点Query雷达面板</div>', unsafe_allow_html=True)
        if not hot_list:
            st.warning("暂无热点数据，请执行采集脚本 collect_hot_query.py")
        else:
            opt_text = [f'{item["query"]}｜意向分:{item["intent_score"]:.2f}｜热度:{item["hot_score"]:.1f}' for item in hot_list]
            select_idx = st.selectbox("选择目标Query", range(len(hot_list)), format_func=lambda i: opt_text[i])
            selected_query = hot_list[select_idx]["query"]
            st.success(f"选中目标词：{selected_query}")

            st.markdown('<div class="section-subtitle">📊 Top10 意向分值仪表盘</div>', unsafe_allow_html=True)
            df_hot = pd.DataFrame(hot_list).head(10).set_index("query")
            st.bar_chart(df_hot["intent_score"], use_container_width=True, color="#7B2CBF")
        st.markdown('</div>', unsafe_allow_html=True)

    with panel_right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-subtitle">🎛️ Agent调度控制台</div>', unsafe_allow_html=True)
        run_btn = st.button("🚀 启动全链路调度", type="primary")

        if run_btn:
            with st.status("🤖 Agent链路执行日志", expanded=True) as status:
                try:
                    st.write("【Step 1/5】意图解析模块运行中 ...")
                    intent_res = filter_ecommerce_query(selected_query)
                    st.session_state["intent"] = intent_res
                    time.sleep(0.6)
                except Exception as e:
                    st.error(f"意图解析异常：{e}")
                    st.code(traceback.format_exc())
                    st.session_state["intent"] = None

                try:
                    st.write("【Step 2/5】商品匹配模块运行中 ...")
                    sku_result = match_sku(selected_query)
                    st.session_state["sku"] = sku_result
                    time.sleep(0.6)
                except Exception as e:
                    st.error(f"商品匹配异常：{e}")
                    st.code(traceback.format_exc())
                    st.session_state["sku"] = {}

                st.write("【Step 3/5】文案生成模块（校验缓存）...")
                cache_text = get_cache(selected_query, selected_style)
                if cache_text:
                    st.success("✅ 缓存命中，跳过LLM调用")
                    copy_result = cache_text
                else:
                    copy_result = ""
                    try:
                        copy_result = generate_copy(selected_query, st.session_state.get("sku", {}), style_prompt_map[selected_style])
                        if copy_result:
                            save_cache(selected_query, selected_style, copy_result)
                    except Exception as e:
                        st.error(f"文案生成异常：{e}")
                        st.code(traceback.format_exc())
                st.session_state["article"] = copy_result
                st.session_state["stat"]["gen_count"] +=1
                time.sleep(0.6)

                try:
                    st.write("【Step 4/5】内容风控校验模块 ...")
                    check_res = content_check(st.session_state["article"])
                    st.session_state["check_res"] = check_res
                    time.sleep(0.6)
                except Exception as e:
                    st.error(f"风控校验异常：{e}")
                    st.code(traceback.format_exc())
                    st.session_state["check_res"] = "校验模块异常，请查看错误详情"

                try:
                    st.write("【Step 5/5】导购话术生成模块 ...")
                    comment_text = gen_comment_closer(st.session_state["sku"], st.session_state["article"])
                    st.session_state["comment"] = comment_text
                    time.sleep(0.4)
                except Exception as e:
                    st.error(f"导购话术生成异常：{e}")
                    st.code(traceback.format_exc())
                    st.session_state["comment"] = "话术生成失败，请查看错误详情"

                status.update(label="✅ 全链路调度完成", state="complete", expanded=True)

        if "article" in st.session_state:
            st.markdown('<div class="section-subtitle">📄 输出结果面板</div>', unsafe_allow_html=True)
            edit_content = st.text_area("文案预览/编辑", value=st.session_state["article"], height=200)
            st.session_state["final_text"] = edit_content
            st.info(f"风控校验：{st.session_state.get('check_res','')}")
            st.markdown('<div class="section-subtitle">💬 配套导购话术</div>', unsafe_allow_html=True)
            st.write(st.session_state.get("comment",""))
        st.markdown('</div>', unsafe_allow_html=True)

    st.divider()
    # ---------- 底部：任务日志面板 ----------
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-subtitle">📜 任务日志入库</div>', unsafe_allow_html=True)
    if st.button("📥 保存本次任务记录"):
        record = {
            "query": selected_query,
            "style": selected_style,
            "sku": json.dumps(st.session_state.get("sku", {}), ensure_ascii=False),
            "original": st.session_state.get("article", ""),
            "edited": st.session_state.get("final_text", ""),
            "check_result": st.session_state.get("check_res","")
        }
        st.session_state["records"].append(record)
        st.success("✅ 任务记录已存入系统日志")
    st.markdown('</div>', unsafe_allow_html=True)

# ===================== 历史记录管理 =====================
elif nav == "历史记录管理":
    st.markdown('<div class="cockpit-title">📜 任务历史日志</div>', unsafe_allow_html=True)
    st.divider()
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    if st.session_state["records"]:
        df_rec = pd.DataFrame(st.session_state["records"])
        st.dataframe(df_rec, use_container_width=True)
        csv_out = df_rec.to_csv(index=False, encoding="utf-8-sig")
        st.download_button("📥 导出日志CSV", csv_out, "task_records.csv", "text/csv", type="primary")

        st.markdown('<div class="section-subtitle">📊 链路复盘诊断</div>', unsafe_allow_html=True)
        if st.button("生成优化报告", type="secondary"):
            retro_result = gmv_retro(st.session_state["records"])
            st.text_area("复盘结论", retro_result, height=180)
    else:
        st.info("暂无任务记录，完成一次调度并保存后展示")
    st.markdown('</div>', unsafe_allow_html=True)

# ===================== 数据看板 =====================
elif nav == "📈 数据看板":
    st.markdown('<div class="cockpit-title">📈 全局数据看板</div>', unsafe_allow_html=True)
    st.caption("热点榜单统计、意向分布、缓存统计")
    st.divider()
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT query, hot_score, intent_score FROM hot_query ORDER BY intent_score DESC", conn)
    conn.close()

    if df.empty:
        st.warning("暂无热点采集数据")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Query总量", len(df))
        c2.metric("平均热度", round(df["hot_score"].mean(),1))
        c3.metric("平均意向分", round(df["intent_score"].mean(),2))
        c4.metric("最高意向分", round(df["intent_score"].max(),2))

        st.divider()
        st.markdown('<div class="section-subtitle">🔥 Top10 高意向Query排行</div>', unsafe_allow_html=True)
        top10 = df.head(10).copy().set_index("query")
        st.bar_chart(top10["intent_score"], use_container_width=True, color="#7B2CBF")

        st.markdown('<div class="section-subtitle">📊 热度 — 意向散点分布</div>', unsafe_allow_html=True)
        st.scatter_chart(df, x="hot_score", y="intent_score", color="intent_score", use_container_width=True)

        st.markdown('<div class="section-subtitle">📋 全量原始榜单</div>', unsafe_allow_html=True)
        st.dataframe(df, use_container_width=True)
        csv_raw = df.to_csv(index=False, encoding="utf-8-sig")
        st.download_button("📥 导出榜单CSV", csv_raw, "hot_query_full.csv", "text/csv", type="secondary")

    conn_cache = sqlite3.connect(DB_PATH)
    df_cache = pd.read_sql("SELECT query, style FROM generated_cache", conn_cache)
    conn_cache.close()
    st.divider()
    st.markdown('<div class="section-subtitle">🧾 缓存资源统计</div>', unsafe_allow_html=True)
    st.metric("缓存条目总数", len(df_cache))
    if not df_cache.empty:
        st.dataframe(df_cache, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
