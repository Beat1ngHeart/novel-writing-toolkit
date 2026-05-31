import math
import re
from pathlib import Path

from create_qidian_novel_doc import CHAPTERS, EXTRA_CHAPTERS, clean_count, join_publish_chapter


OUT = Path("/Users/Zhuanz/Documents/New project 7/起点人工感本地模型报告.md")

PUBLISH_TITLES = [
    "第一章 雨夜量缝",
    "第二章 三寸写作七寸",
    "第三章 借一城的炁",
    "第四章 鸦翎钉",
    "第五章 药铺里的女账房",
    "第六章 第一笔天功",
    "第七章 押往州司",
    "第八章 黑河驿",
    "第九章 州司大堂",
    "第十章 两本账",
    "第十一章 罪匠营",
    "第十二章 黑河旧梁",
]

EXPOSITION_PATTERNS = [
    "所谓", "其实", "因为", "所以", "原来", "也就是说", "这说明", "这意味着",
    "不是", "而是", "按规矩", "按律", "需要", "必须", "不能", "可以理解",
    "方砚知道", "方砚明白", "他明白", "他知道", "只要", "若是", "若",
]

CONCEPT_TERMS = [
    "天漏", "天缝", "补天", "补天债", "阴债", "活账", "鸦钉", "鸦翎钉", "鸦炉",
    "州司", "青玉梁", "黑河", "罪匠", "听缝", "残铜尺", "邢氏", "白账房",
    "旧案", "旧梁", "灵灰", "正账", "空批文",
]

SCENE_TERMS = [
    "雨", "泥", "水", "血", "门", "桥", "墙", "井", "灯", "风", "手", "脚",
    "咳", "笑", "骂", "疼", "冷", "热", "苦", "汗", "马", "车", "碗", "药",
]


def split_sentences(text):
    parts = re.split(r"(?<=[。！？；])", text)
    return [p.strip() for p in parts if p.strip()]


def split_paragraphs(text):
    return [p.strip() for p in text.split("\n\n") if p.strip()]


def count_terms(text, terms):
    return sum(text.count(t) for t in terms)


def std(values):
    if not values:
        return 0.0
    mean = sum(values) / len(values)
    return math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))


def clamp(value, low, high):
    return max(low, min(high, value))


def chapter_metrics(title, text):
    chars = clean_count(text)
    sentences = split_sentences(text)
    paragraphs = split_paragraphs(text)
    sentence_lengths = [clean_count(s) for s in sentences]
    paragraph_lengths = [clean_count(p) for p in paragraphs]
    dialogue_chars = sum(clean_count(m) for m in re.findall(r"“[^”]*”", text))
    dialogue_ratio = dialogue_chars / chars if chars else 0
    avg_sentence = sum(sentence_lengths) / len(sentence_lengths) if sentence_lengths else 0
    sentence_cv = std(sentence_lengths) / avg_sentence if avg_sentence else 0
    short_sentence_ratio = sum(1 for v in sentence_lengths if v <= 8) / len(sentence_lengths) if sentence_lengths else 0
    long_sentence_ratio = sum(1 for v in sentence_lengths if v >= 38) / len(sentence_lengths) if sentence_lengths else 0
    para_cv = std(paragraph_lengths) / (sum(paragraph_lengths) / len(paragraph_lengths)) if paragraph_lengths else 0
    exposition_density = count_terms(text, EXPOSITION_PATTERNS) / chars * 1000 if chars else 0
    concept_density = count_terms(text, CONCEPT_TERMS) / chars * 1000 if chars else 0
    scene_density = count_terms(text, SCENE_TERMS) / chars * 1000 if chars else 0
    starts = [re.sub(r"^[“\"]?", "", p)[:2] for p in paragraphs if p]
    top_start_ratio = max((starts.count(s) for s in set(starts)), default=0) / len(starts) if starts else 0

    score = 100
    # Human-like serial prose tends to have uneven sentence/paragraph rhythm,
    # enough dialogue friction, concrete sensory anchors, moderate exposition,
    # and chapter lengths that follow story pressure instead of exact integers.
    score -= abs(dialogue_ratio - 0.24) * 120
    score -= max(0, 0.55 - sentence_cv) * 45
    score -= max(0, avg_sentence - 27) * 0.9
    score -= max(0, 18 - avg_sentence) * 0.8
    score -= max(0, 2100 - chars) * 0.018
    score -= max(0, chars - 3200) * 0.012
    if chars in {2000, 2001, 2002, 1999}:
        score -= 12
    score -= max(0, concept_density - 18) * 1.7
    score -= max(0, exposition_density - 20) * 1.3
    score -= max(0, 30 - scene_density) * 0.9
    score -= max(0, top_start_ratio - 0.24) * 65
    score += min(short_sentence_ratio, 0.18) * 20
    score += min(long_sentence_ratio, 0.22) * 12
    score += min(para_cv, 0.9) * 8
    score = clamp(score, 0, 100)

    flags = []
    if dialogue_ratio < 0.16:
        flags.append("对白少")
    if sentence_cv < 0.55:
        flags.append("句长过齐")
    if concept_density > 18:
        flags.append("设定名词密")
    if exposition_density > 20:
        flags.append("解释句密")
    if scene_density < 30:
        flags.append("现场细节少")
    if top_start_ratio > 0.24:
        flags.append("段落开头重复")

    return {
        "title": title,
        "chars": chars,
        "human_proxy": round(score, 1),
        "dialogue_ratio": round(dialogue_ratio * 100, 1),
        "avg_sentence": round(avg_sentence, 1),
        "sentence_cv": round(sentence_cv, 2),
        "concept_density": round(concept_density, 1),
        "exposition_density": round(exposition_density, 1),
        "scene_density": round(scene_density, 1),
        "top_start_ratio": round(top_start_ratio * 100, 1),
        "flags": "、".join(flags) if flags else "通过",
    }


def build_report():
    all_chapters = CHAPTERS + EXTRA_CHAPTERS
    rows = []
    for n, i in enumerate(range(0, len(all_chapters), 2), 1):
        text = join_publish_chapter(all_chapters[i:i + 2], n)
        rows.append(chapter_metrics(PUBLISH_TITLES[n - 1], text))

    avg = sum(r["human_proxy"] for r in rows) / len(rows)
    lines = [
        "# 起点人工感本地模型报告",
        "",
        "说明：这是本地启发式模型，不是外部检测器，也不保证任何平台或第三方检测分数。它用于发现“太工整、太解释、太像设定稿”的章节。",
        "",
        f"全稿人工感代理均分：{avg:.1f}",
        "",
        "| 章节 | 字数 | 人工感代理分 | 对白% | 均句长 | 句长波动 | 设定密度 | 解释密度 | 现场密度 | 重复开头% | 风险 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['title']} | {r['chars']} | {r['human_proxy']} | {r['dialogue_ratio']} | "
            f"{r['avg_sentence']} | {r['sentence_cv']} | {r['concept_density']} | "
            f"{r['exposition_density']} | {r['scene_density']} | {r['top_start_ratio']} | {r['flags']} |"
        )
    lines += [
        "",
        "## 改稿规则",
        "",
        "1. 对白少：增加插话、误解、打断、没说完的话，不让对白只承担设定说明。",
        "2. 句长过齐：让短句、半句、长句自然混杂，避免每段都按同一节拍推进。",
        "3. 设定名词密：同一章只强化一到两个核心名词，其他概念用动作表现。",
        "4. 解释句密：删掉“这说明/也就是说/原来”等总结，改成角色反应或后果。",
        "5. 现场细节少：补具体物件、身体不适、口误、旁人杂声、环境摩擦。",
        "6. 段落开头重复：减少连续“方砚/沈青梨/陆承白”起段，改用动作、物件、声音开段。",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    return rows, avg


if __name__ == "__main__":
    rows, avg = build_report()
    print(f"report={OUT}")
    print(f"avg={avg:.1f}")
    for r in rows:
        print(r["title"], r["human_proxy"], r["flags"])
