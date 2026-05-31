#!/usr/bin/env python3
"""Compute Fanqie genre opportunity scores from a CSV ranking sample."""

from __future__ import annotations

import csv
import math
import sys
from collections import defaultdict
from pathlib import Path


LIST_WEIGHTS = {
    "推荐榜": 0.16,
    "阅读榜": 0.18,
    "黑马榜": 0.16,
    "追更榜": 0.16,
    "新书榜": 0.12,
    "完本榜": 0.08,
    "巅峰榜": 0.10,
    "礼物榜": 0.04,
}

DEMAND_LISTS = {"推荐榜", "阅读榜", "礼物榜"}
GROWTH_LISTS = {"黑马榜", "新书榜"}
RETENTION_LISTS = {"追更榜", "完本榜"}
ENDURANCE_LISTS = {"完本榜", "巅峰榜"}

FIT_BY_CLUSTER = {
    "都市奇幻/异能": 72,
    "悬疑/诡异": 85,
    "玄幻": 62,
    "历史/古代": 55,
    "都市现实/日常": 78,
    "游戏/副本": 50,
    "衍生同人": 30,
    "西幻": 30,
    "其他": 45,
}

CATEGORY_TO_CLUSTER = {
    "都市高武": "都市奇幻/异能",
    "都市修真": "都市奇幻/异能",
    "都市脑洞": "都市奇幻/异能",
    "悬疑脑洞": "悬疑/诡异",
    "悬疑灵异": "悬疑/诡异",
    "玄幻脑洞": "玄幻",
    "传统玄幻": "玄幻",
    "历史古代": "历史/古代",
    "历史脑洞": "历史/古代",
    "都市日常": "都市现实/日常",
    "游戏体育": "游戏/副本",
    "男频衍生": "衍生同人",
    "西方奇幻": "西幻",
}


def as_float(value: str) -> float | None:
    value = (value or "").strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def normalize(scores: dict[str, float]) -> dict[str, float]:
    if not scores:
        return {}
    max_score = max(scores.values()) or 1.0
    return {key: value / max_score * 100 for key, value in scores.items()}


def score_rows(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    by_list: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        by_list[row["list_name"]].append(row)

    metric_max: dict[str, float] = {}
    for list_name, list_rows in by_list.items():
        values = [as_float(row.get("metric_value", "")) for row in list_rows]
        metric_max[list_name] = max([value for value in values if value is not None] or [0])

    scored: list[dict[str, object]] = []
    for list_name, list_rows in by_list.items():
        n = max(len(list_rows), 1)
        max_metric = metric_max.get(list_name, 0)
        for row in list_rows:
            rank = int(row["rank"])
            rank_score = (n - rank + 1) / n * 100
            metric = as_float(row.get("metric_value", ""))
            if metric is not None and max_metric > 0:
                metric_score = math.log1p(metric) / math.log1p(max_metric) * 100
            else:
                metric_score = rank_score
            row_score = rank_score * 0.7 + metric_score * 0.3
            weight = LIST_WEIGHTS.get(list_name, 0.05)
            category = row["category"].strip() or "其他"
            cluster = CATEGORY_TO_CLUSTER.get(category, "其他")
            scored.append(
                {
                    **row,
                    "rank_score": rank_score,
                    "metric_score": metric_score,
                    "row_score": row_score,
                    "weighted_score": row_score * weight,
                    "cluster": cluster,
                    "fit": FIT_BY_CLUSTER.get(cluster, 45),
                }
            )
    return scored


def aggregate(scored: list[dict[str, object]], key: str) -> list[dict[str, object]]:
    raw: dict[str, float] = defaultdict(float)
    demand: dict[str, float] = defaultdict(float)
    growth: dict[str, float] = defaultdict(float)
    retention: dict[str, float] = defaultdict(float)
    endurance: dict[str, float] = defaultdict(float)
    counts: dict[str, int] = defaultdict(int)
    fit: dict[str, float] = {}

    for row in scored:
        name = str(row[key])
        list_name = str(row["list_name"])
        value = float(row["weighted_score"])
        raw[name] += value
        counts[name] += 1
        fit[name] = float(row["fit"])
        if list_name in DEMAND_LISTS:
            demand[name] += value
        if list_name in GROWTH_LISTS:
            growth[name] += value
        if list_name in RETENTION_LISTS:
            retention[name] += value
        if list_name in ENDURANCE_LISTS:
            endurance[name] += value

    raw_n = normalize(raw)
    demand_n = normalize(demand)
    growth_n = normalize(growth)
    retention_n = normalize(retention)
    endurance_n = normalize(endurance)
    max_count = max(counts.values() or [1])

    output = []
    for name in raw:
        red_ocean = counts[name] / max_count * 100
        opportunity = (
            demand_n.get(name, 0) * 0.32
            + growth_n.get(name, 0) * 0.23
            + retention_n.get(name, 0) * 0.20
            + endurance_n.get(name, 0) * 0.10
            + fit.get(name, 45) * 0.15
            - red_ocean * 0.08
        )
        output.append(
            {
                "name": name,
                "heat": raw_n.get(name, 0),
                "opportunity": opportunity,
                "demand": demand_n.get(name, 0),
                "growth": growth_n.get(name, 0),
                "retention": retention_n.get(name, 0),
                "endurance": endurance_n.get(name, 0),
                "fit": fit.get(name, 45),
                "red_ocean": red_ocean,
                "count": counts[name],
            }
        )
    return sorted(output, key=lambda item: item["opportunity"], reverse=True)


def print_table(title: str, rows: list[dict[str, object]], limit: int = 10) -> None:
    print(f"\n## {title}\n")
    print("| 排名 | 题材 | 机会分 | 热度分 | 需求 | 增长 | 留存 | 长线 | 适配 | 竞争 | 上榜数 |")
    print("|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for idx, row in enumerate(rows[:limit], 1):
        print(
            "| {idx} | {name} | {op:.1f} | {heat:.1f} | {demand:.1f} | {growth:.1f} | "
            "{retention:.1f} | {endurance:.1f} | {fit:.0f} | {red:.1f} | {count} |".format(
                idx=idx,
                name=row["name"],
                op=row["opportunity"],
                heat=row["heat"],
                demand=row["demand"],
                growth=row["growth"],
                retention=row["retention"],
                endurance=row["endurance"],
                fit=row["fit"],
                red=row["red_ocean"],
                count=row["count"],
            )
        )


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: compute_fanqie_genres.py <ranking_sample.csv>", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    scored = score_rows(rows)
    cluster_rows = aggregate(scored, "cluster")
    category_rows = aggregate(scored, "category")

    print(f"# 番茄榜单题材推算结果\n\n样本文件：`{path}`\n样本行数：{len(rows)}")
    print_table("题材簇机会排名", cluster_rows)
    print_table("细分类目机会排名", category_rows)

    best = cluster_rows[0] if cluster_rows else None
    if best:
        print(
            "\n## 结论\n\n"
            f"当前样本下，机会分最高的题材簇是 **{best['name']}**。"
            "注意：该结论只基于输入样本；如果更新 CSV，需重新计算。"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
