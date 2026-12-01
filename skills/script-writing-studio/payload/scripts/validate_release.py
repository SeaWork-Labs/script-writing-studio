#!/usr/bin/env python3
"""Static release checks for script-writing-studio. No third-party packages required."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
errors = []
passes = []


def check(condition, label):
    if condition:
        passes.append(label)
    else:
        errors.append(label)


def text(relative):
    return (ROOT / relative).read_text(encoding="utf-8-sig")


skill = text("SKILL.md")
frontmatter_match = re.match(r"^---\n(.*?)\n---", skill, re.S)
check(frontmatter_match is not None, "SKILL.md has valid frontmatter boundaries")
frontmatter = frontmatter_match.group(1) if frontmatter_match else ""
expected_metadata = {
    "name": "script-writing-studio",
    "display_name": "元演AI剧本创作工作室",
    "display_name_en": "Yuanyan Writing Studio",
    "version": "1.0.0",
    "author": "元演AI",
    "agent_created": "true",
}
for key, value in expected_metadata.items():
    check(re.search(rf"(?m)^{re.escape(key)}:\s*{re.escape(value)}\s*$", frontmatter) is not None,
          f"metadata {key}={value}")
for key in ("description", "description_zh", "description_en"):
    check(re.search(rf"(?m)^{key}:\s*\S.+$", frontmatter) is not None,
          f"metadata {key} is present")

references = set(re.findall(r"references/[A-Za-z0-9._-]+\.md", skill))
for relative in sorted(references):
    check((ROOT / relative).is_file(), f"referenced file exists: {relative}")

all_markdown = "\n".join(
    path.read_text(encoding="utf-8-sig")
    for path in ROOT.rglob("*.md")
)
legacy_forbidden = {
    "mandatory extra writing confirmation": "每次写作前必做",
    "storyboard waits for answers before Phase 1": "回答后开始 Phase 1",
    "truncated camera rule": "运镜 不能只写\n",
    "fast-cut ten-field contract": "完整 10 个必填字段",
    "optional restriction field": "不是每个分镜都要写",
    "fabricated temporary image": "临时 @图片1",
    "relative mix uses LUFS": "对白下方 -18~-24 LUFS",
    "fixed five-to-eight shots": "每段大分镜下生成 5-8 个分镜",
    "unmotivated OOC is allowed": "OOC 不是问题",
    "A/B/C user choice is removed": "不再要求用户手动选择 A/B/C",
    "unbounded character image ban": "同一角色在所有镜头中必须使用同一个 `@图片N`",
    "broken local startup reference": "按文档开头的【启动检查】",
    "fabricated jury experience": "我经手过几个悬疑短剧",
    "outdated manual file count": "34 个专科子模块",
}
for label, phrase in legacy_forbidden.items():
    check(phrase not in all_markdown, f"legacy rule removed: {label}")

required_rules = {
    "SKILL.md": ["全局安全、隐私与权利来源", "默认文本档案", "当前 WorkBuddy 修复版由元演AI维护", "不在每次最终回复强制追加版权"],
    "agents/openai.yaml": ["单阶段任务不要自动跑完整流水线"],
    "使用手册.md": ["V1.0.0（WorkBuddy 上架修复版）", "编号+四个内容段"],
    "references/01b-startup-triggers.md": ["直接开始写作，不等待用户回复“开始”"],
    "references/02-startup-workflow.md": ["不等待“开始会诊”"],
    "references/03-dialogue-expert.md": ["剧情事实守恒", "保守版，默认", "实际对白", "完整改写"],
    "references/04-ai-video-storyboard.md": ["草稿硬拍模式", "04-boundary-diagnostics.md"],
    "references/04-core-workflow.md": [
        "7 个主 Phase：0-6",
        "节拍与镜头不一一对应",
        "快切镜头**仍必须写完整 11 个必填字段**",
    ],
    "references/04-field-methods.md": ["每个分镜都必须保留 `限制` 字段", "无额外限制"],
    "references/05-core-assets.md": ["确认操作级", "禁止递归移动"],
    "references/05-handoff-output.md": ["受控胶片颗粒", "宣纸、笔墨、晕染"],
    "references/06-advanced-director.md": ["````markdown", "画幅只放代码框外投喂信息"],
    "references/06-core-format.md": ["A 模式有对白时", "C 模式允许把台词合并进镜头轨", "平台适配矩阵", "1900 字符"],
    "references/06-diagnostics.md": ["无 @ 引用的文生视频版", "不得生成虚构的"],
    "references/06-seedance2-adapter.md": ["当前素材用途或可见生成约束允许写“不继承构图"],
    "references/07-post-music-sound-design.md": ["dB ducking", "True Peak 必须基于实际音频测量", "材料审查", "音频实测"],
}
for relative, phrases in required_rules.items():
    content = text(relative)
    for phrase in phrases:
        check(phrase in content, f"required rule in {relative}: {phrase}")

for path in ROOT.rglob("*.md"):
    content = path.read_text(encoding="utf-8-sig")
    check(content.count("```") % 2 == 0, f"balanced Markdown fences: {path.relative_to(ROOT)}")

for path in ROOT.rglob("*"):
    if path.is_file():
        check(len(path.relative_to(ROOT).parts) <= 2,
              f"release directory depth <= 2: {path.relative_to(ROOT)}")

for label in passes:
    print(f"PASS: {label}")
for label in errors:
    print(f"FAIL: {label}", file=sys.stderr)
print(f"SUMMARY: {len(passes)} passed, {len(errors)} failed")
sys.exit(1 if errors else 0)
