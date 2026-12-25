# -*- coding: utf-8 -*-
"""
生成产物自检（无需浏览器，秒级完成）：确认 HTML 已完整生成、无模板占位符残留、学科与卡片齐全。
用法: python scripts/verify_html.py docs/index.html [content.json]
"""
import json
import re
import sys
from pathlib import Path


def verify_html(html_path, content_path=None):
    p = Path(html_path)
    problems = []
    if not p.exists():
        return [f"找不到生成的 HTML：{p}"], 0
    text = p.read_text(encoding="utf-8")
    if len(text) < 20000:
        problems.append(f"HTML 文件体积异常（仅 {len(text)} 字符，正常应在 5 万字符以上）")
    for ph in ("__SUBJECTS__", "__QUIZ__", "__EXAMS__", "__SITE_URL__", "__QR_ROWS__", "__SITE_TITLE__", "__SITE_AUTHOR__"):
        if ph in text:
            problems.append(f"HTML 中残留未替换的模板占位符 {ph}（说明生成被中断或模板不匹配）")
    if 'class="pt"' not in text and 'class="lec"' not in text:
        problems.append("HTML 中没有任何背诵卡（.pt）或讲解卡（.lec），可能生成了空页面")
    card_count = len(re.findall(r'<article class="(?:pt|lec)"(?:\s|>)', text))
    if content_path and Path(content_path).exists():
        try:
            data = json.loads(Path(content_path).read_text(encoding="utf-8-sig"))
            expected = sum(len(ch.get("cards", [])) for s in data["subjects"] for ch in s["chapters"])
            if card_count != expected:
                problems.append(f"卡片数量对不上：HTML 里有 {card_count} 张，content.json 里有 {expected} 张（可能用错旧文件生成）")
            for s in data["subjects"]:
                if s["name"] not in text:
                    problems.append(f"HTML 里找不到学科名 {s['name']!r}（请确认是针对当前 content.json 重新生成的）")
        except Exception as e:
            problems.append(f"读取对照 content.json 失败：{e}")
    return problems, card_count


def main():
    args = sys.argv[1:]
    hp = args[0] if args else str(Path(__file__).resolve().parent.parent / "docs" / "index.html")
    cp = args[1] if len(args) > 1 else None
    problems, n = verify_html(hp, cp)
    if problems:
        print("[HTML 自检未通过]")
        for x in problems:
            print(" - " + x)
        return 1
    print(f"[OK] HTML 自检通过：{hp}（共 {n} 张卡片，无占位符残留）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
