# skills/intent.py
def filter_ecommerce_query(query):
    # 简易意图识别，固定返回电商意图结果
    return f"该关键词【{query}】属于电商购物意向，适合种草转化"
