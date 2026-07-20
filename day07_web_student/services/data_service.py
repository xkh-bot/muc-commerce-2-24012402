from pathlib import Path

import pandas as pd


def _read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig")


def load_dashboard_data(base_dir: Path, selected_category: str = "全部") -> dict:
    data_dir = base_dir / "data"
    metrics_df = _read_csv(data_dir / "overall_metrics.csv")
    category_df = _read_csv(data_dir / "category_analysis.csv")
    segment_df = _read_csv(data_dir / "segment_analysis.csv")

    metric_map = dict(zip(metrics_df["指标"], metrics_df["数值"]))

    # 4张指标卡：总用户数、流失用户、总体流失率、平均订单数
    metrics = [
        {"label": "总用户数", "value": f"{int(metric_map['用户数']):,}", "note": "人"},
        {"label": "流失用户", "value": f"{int(metric_map['流失人数']):,}", "note": "人"},
        {"label": "总体流失率", "value": f"{metric_map['流失率']:.1%}", "note": "整体流失比例"},
        {"label": "平均订单数", "value": f"{metric_map['平均订单数']:.2f}", "note": "每用户平均订单"},
    ]

    categories = ["全部", *category_df["PreferedOrderCat"].tolist()]
    table_df = category_df.copy()

    # 品类筛选
    if selected_category != "全部":
        table_df = table_df[table_df["PreferedOrderCat"] == selected_category]

    table_df = table_df.rename(
        columns={
            "PreferedOrderCat": "偏好品类",
            "用户数": "用户数",
            "流失率": "流失率",
            "平均订单数": "平均订单数",
        }
    )[["偏好品类", "用户数", "流失率", "平均订单数"]]
    table_df["流失率"] = table_df["流失率"].map(lambda value: f"{value:.1%}")
    table_df["平均订单数"] = table_df["平均订单数"].map(lambda value: f"{value:.2f}")

    # 数据观察：找出流失率最高的生命周期阶段
    max_churn_idx = segment_df['流失率'].idxmax()
    max_churn_stage = segment_df.loc[max_churn_idx, 'TenureGroup']
    max_churn_rate = segment_df.loc[max_churn_idx, '流失率']

    min_churn_df = segment_df[segment_df['流失率'] > 0]
    if not min_churn_df.empty:
        min_churn_idx = min_churn_df['流失率'].idxmin()
        min_churn_stage = min_churn_df.loc[min_churn_idx, 'TenureGroup']
        min_churn_rate = min_churn_df.loc[min_churn_idx, '流失率']
        insight = f"数据观察：生命周期阶段中，'{max_churn_stage}'阶段的流失率最高（{max_churn_rate:.1%}），而'{min_churn_stage}'阶段的流失率最低（{min_churn_rate:.1%}）。建议重点关注'{max_churn_stage}'用户的留存策略。"
    else:
        insight = f"数据观察：生命周期阶段中，'{max_churn_stage}'阶段的流失率最高（{max_churn_rate:.1%}）。"

    return {
        "metrics": metrics,
        "categories": categories,
        "category_rows": table_df.to_dict("records"),
        "insight": insight,
    }