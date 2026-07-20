from pathlib import Path

import pandas as pd


def answer_question(base_dir: Path, question: str) -> str:
    data_dir = base_dir / "data"
    metrics_df = pd.read_csv(data_dir / "overall_metrics.csv", encoding="utf-8-sig")
    category_df = pd.read_csv(data_dir / "category_analysis.csv", encoding="utf-8-sig")
    segment_df = pd.read_csv(data_dir / "segment_analysis.csv", encoding="utf-8-sig")

    metrics = dict(zip(metrics_df["指标"], metrics_df["数值"]))
    normalized = question.replace(" ", "").lower()

    # 问题1: 总用户数
    if any(word in normalized for word in ["多少用户", "用户数", "总用户"]):
        return f"数据集中共有{int(metrics['用户数']):,}名用户。"

    # 问题2: 流失率
    if any(word in normalized for word in ["流失率", "流失比例", "留存率"]):
        churn_rate = metrics['流失率']
        churn_count = int(metrics['流失人数'])
        total_users = int(metrics['用户数'])
        return f"总体流失率为 {churn_rate:.1%}，共有 {churn_count:,} 名用户流失（总用户 {total_users:,} 人）。"

    # 问题3: 偏好品类
    if any(word in normalized for word in ["偏好品类", "哪个品类", "最多用户", "热门品类"]):
        sorted_categories = category_df.sort_values('用户数', ascending=False)
        top_category = sorted_categories.iloc[0]['PreferedOrderCat']
        top_count = int(sorted_categories.iloc[0]['用户数'])
        top_rate = sorted_categories.iloc[0]['流失率']

        bottom_category = sorted_categories.iloc[-1]['PreferedOrderCat']
        bottom_count = int(sorted_categories.iloc[-1]['用户数'])

        return f"用户最多的偏好品类是 '{top_category}'，共有 {top_count:,} 名用户（流失率 {top_rate:.1%}）。用户最少的品类是 '{bottom_category}'，仅 {bottom_count:,} 名用户。"

    # 问题4: 生命周期风险
    if any(word in normalized for word in ["生命周期", "哪个阶段", "风险", "最危险", "最高"]):
        max_churn_idx = segment_df['流失率'].idxmax()
        max_stage = segment_df.loc[max_churn_idx, 'TenureGroup']
        max_rate = segment_df.loc[max_churn_idx, '流失率']
        max_users = int(segment_df.loc[max_churn_idx, '用户数'])
        max_churned = int(segment_df.loc[max_churn_idx, '流失人数'])

        min_df = segment_df[segment_df['流失率'] > 0]
        if not min_df.empty:
            min_idx = min_df['流失率'].idxmin()
            min_stage = min_df.loc[min_idx, 'TenureGroup']
            min_rate = min_df.loc[min_idx, '流失率']
            return f"生命周期风险最高的阶段是 '{max_stage}'，流失率 {max_rate:.1%}（{max_users:,} 名用户中流失 {max_churned:,} 人）。风险最低的是 '{min_stage}'，流失率仅 {min_rate:.1%}。"
        else:
            return f"生命周期风险最高的阶段是 '{max_stage}'，流失率 {max_rate:.1%}（{max_users:,} 名用户中流失 {max_churned:,} 人）。"

    # 问题5: 订单相关
    if any(word in normalized for word in ["订单", "平均订单", "订单数", "购买频次"]):
        avg_orders = metrics['平均订单数']
        median_orders = metrics['订单数中位数']
        total_orders = int(metrics['用户数'] * avg_orders)
        return f"用户平均订单数为 {avg_orders:.2f} 笔，中位数为 {median_orders:.1f} 笔。总订单数约为 {total_orders:,} 笔。"

    # 默认回复
    return (
        "我可以回答以下类型的问题：\n"
        "1. 总用户数：'多少用户'\n"
        "2. 流失率：'流失率是多少'\n"
        "3. 偏好品类：'哪个品类用户最多'\n"
        "4. 生命周期风险：'哪个阶段风险最高'\n"
        "5. 订单数据：'平均订单数'\n"
        "请尝试换一种问法。"
    )