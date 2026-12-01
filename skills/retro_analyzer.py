def gmv_retro(records):
    if not records:
        return "暂无任务记录，无法生成复盘报告"
    summary = f"一共生成 {len(records)} 条种草文案。"
    return summary + "\n建议：多测试不同风格，对比转化效果。"
