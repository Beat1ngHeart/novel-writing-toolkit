from __future__ import annotations

import re
from pathlib import Path

from build_formal_manuscripts import build_docx


BASE = Path(__file__).resolve().parent
SRC = BASE / "高武_我能看见死亡故障率_正式书稿_前五章_二轮优化版.md"
OUT_MD = BASE / "高武_我能看见死亡故障率_正式书稿_前五章_三轮优化版.md"
OUT_DOCX = BASE / "高武_我能看见死亡故障率_正式书稿_前五章_三轮优化版.docx"
REPORT = BASE / "高武_我能看见死亡故障率_前五章_三轮审稿与优化记录.md"


OPENING = """# 高武：我把死亡当故障修

## 简介

高武时代，气血值决定命运。

武考当天，临时维修工许砚看见一名考生头顶弹出死亡故障率：

97%。

十一分钟后，她会死在一台“验收合格”的测力机前。

全场都说机器正常，监控正常，流程正常。许砚砸停武考机，被当成疯子。

十一分钟后，机器吐出一枚刻着名字的黑色骨钉。

从那天起，许砚发现武考、医院、地铁、武院里的每一次“合格”，都可能是一场提前写好的死亡验收。

他没背景，没气血，只有一件旧维修马甲和一双能看见故障的眼睛。

别人练武升级。

他修死亡升级。

直到某天，他收到一张来自父亲的维修单：

“别相信合格。”

# 正文
"""


def replace_opening(text: str) -> str:
    marker = "## 第一章 测力机合格"
    idx = text.index(marker)
    return OPENING + "\n" + text[idx:]


def chapter_metrics(text: str) -> list[dict[str, int | str]]:
    chapters: list[tuple[str, int]] = []
    for match in re.finditer(r"^## (第[一二三四五六七八九十]+章[^\n]*)$", text, flags=re.M):
        chapters.append((match.group(1), match.start()))
    chapters.append(("END", len(text)))
    rows: list[dict[str, int | str]] = []
    for (title, start), (_, end) in zip(chapters, chapters[1:]):
        body = text[start:end]
        body = re.sub(r"^## .*\n", "", body, count=1, flags=re.M)
        rows.append(
            {
                "chapter": title,
                "chars": len(re.sub(r"\s+", "", body)),
                "paragraphs": len([line for line in body.splitlines() if line.strip()]),
                "dialog": len(re.findall(r"“[^”]+”", body)),
                "rules": body.count("```") // 2,
            }
        )
    return rows


def render_metrics_table(rows: list[dict[str, int | str]]) -> str:
    out = ["| 章节 | 字数 | 段落 | 对白段 | 规则块 | 判断 |", "|---|---:|---:|---:|---:|---|"]
    for row in rows:
        chars = int(row["chars"])
        verdict = "合格" if 1800 <= chars <= 2300 else "需复查"
        out.append(
            f"| {row['chapter']} | {chars} | {row['paragraphs']} | {row['dialog']} | {row['rules']} | {verdict} |"
        )
    return "\n".join(out)


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    text = replace_opening(text)

    replacements = {
        "他想起阅读榜截图里那些怪物一样的热度数字，想起三号测力机上“验收结论：合格”，想起陈芮体检表上提前盖好的淘汰章。":
        "他想起那张空白工牌里浮出的父亲脸，想起三号测力机上“验收结论：合格”，想起陈芮体检表上提前盖好的淘汰章。",
        "许砚头顶什么也没有。\n\n周闻头顶也没有故障率。\n\n但他胸口别的那枚校徽，有。":
        "许砚先看周闻的头顶。\n\n什么也没有。\n\n没有故障率。\n\n但周闻胸口别的那枚校徽，有。",
        "画面断了。\n\n许砚抬头。":
        "画面断了。\n\n许砚记住了那只袖口。\n\n蓝色齿轮章，只露半枚，和沈柏那张空白工牌背面的压痕一样。\n\n许砚抬头。",
        "周闻跪在地上，忽然笑了。":
        "周闻跪在地上，喉咙里挤出一声笑。",
    }

    for old, new in replacements.items():
        if old not in text:
            raise RuntimeError(f"missing expected text: {old[:40]}")
        text = text.replace(old, new, 1)

    OUT_MD.write_text(text, encoding="utf-8")
    build_docx(OUT_MD, OUT_DOCX)

    rows = chapter_metrics(text)
    report = f"""# 《高武：我把死亡当故障修》三轮审稿与优化记录

## 审稿结论

按当前模型重新检查，前五章主线、章末钩子和单章字数基本合格，不需要大改结构。仍需优化的点集中在三类：

1. 书稿开头仍使用旧标题和旧简介，没有完全承接全局大纲、包装模型和“修死亡升级”的长线承诺。
2. 第三章存在一处明显模型残留：“阅读榜截图”，会破坏沉浸感，也会增加 AI 痕迹风险。
3. 第五章已出现“低阶故障回放”，但证据链还可以更明确，以支撑“神探/破案/推理”标签。

## 三轮优化动作

1. 将书稿标题改为《高武：我把死亡当故障修》，简介替换为全局推荐版，保持标题、简介、封面、标签和正文长线一致。
2. 删除第三章“阅读榜截图”模型残留，替换为父亲旧工牌、三号机验收结论、陈芮淘汰章三段证据回想。
3. 第五章低阶故障回放后补入“蓝色齿轮章/沈柏工牌压痕”证据细节，强化破案链条和后续厂家线索。
4. 微调第五章周闻无心跳前的表述，减少突兀副词，让恐怖感从动作和物件里出来。

## 三轮优化后章节指标

{render_metrics_table(rows)}

## 本轮新增学习规则

```yaml
- 规则: 正文开头的标题和简介必须跟随全局大纲、包装方案和标签方案同步更新。
  适用平台: 番茄连载
  适用题材: 都市高武、悬疑脑洞、规则悬疑
  证据: 本稿二轮正文仍使用旧标题和旧简介，无法完整承接“修死亡升级/拆死亡验收后台”的长线承诺；三轮优化后改为全局推荐标题和简介。
  生效指标: 待验证点击后承诺一致性、收藏转化率、评论是否能复述长线卖点。
  注意事项: 标题简介不是只属于包装文件，正式书稿开头也要同步。

- 规则: 正文必须扫描并删除模型工作流残留词。
  适用平台: 所有投稿平台
  适用题材: 所有题材
  证据: 本稿第三章出现“阅读榜截图”一类创作过程残留，属于强出戏和高AI痕迹风险；三轮优化后改为角色可感知的证据回想。
  生效指标: 待验证审核、评论区AI痕迹反馈、前3章完读。
  注意事项: 扫描词包括榜单、截图、模型、平台、标签、热度、流量、提示词等非剧情词。

- 规则: 如果投稿标签包含破案/推理/神探，前五章必须出现可追踪证据链。
  适用平台: 番茄连载
  适用题材: 都市高武+悬疑脑洞
  证据: 三轮优化在第五章低阶故障回放后补入“蓝色齿轮章/沈柏工牌压痕”证据细节，让案件线索从三号测力机、沈柏工牌、厂家制服形成连续链条。
  生效指标: 待验证前3章完读、评论是否认可推理/破案爽点。
  注意事项: 证据链要通过物件呈现，不用旁白宣布“这是线索”。
```
"""
    REPORT.write_text(report, encoding="utf-8")

    print(OUT_MD)
    print(OUT_DOCX)
    print(REPORT)


if __name__ == "__main__":
    main()
