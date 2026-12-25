# -*- coding: utf-8 -*-
"""
content.json 校验器（零第三方依赖，Python 3.8+）
用法: python scripts/check_content.py [content.json]
退出码: 0 = 通过（warnings 不阻塞）；1 = 有错误，拒绝生成网页。
"""
import json
import re
import sys
from datetime import date
from pathlib import Path

ALLOWED_VERIFY = {"verified", "checked", "pending"}


def _check_quiz(qz, where, errors, allow_score=False):
    if not isinstance(qz, dict):
        errors.append(f"{where}：quiz/题目 必须是对象，不能是字符串或数组")
        return
    if not isinstance(qz.get("q"), str) or not qz["q"].strip():
        errors.append(f"{where}：缺少题干 q（非空字符串）")
    opts = qz.get("opts")
    if not isinstance(opts, list) or not (2 <= len(opts) <= 6):
        errors.append(f"{where}：opts 必须是 2～6 个选项组成的数组")
        return
    for oi, o in enumerate(opts):
        if not isinstance(o, str) or not o.strip():
            errors.append(f"{where}：opts[{oi}] 必须是非空字符串（选项文字，不要只写数字）")
    if "ans" not in qz:
        errors.append(f'{where}：缺少 "ans" 字段（正确选项下标，从 0 开始：第 1 个选项写 0，多选写 [0, 2]；注意不要写成 answer 或 A）')
        return
    ans = qz.get("ans")
    raw_ans = ans if isinstance(ans, list) else [ans]
    if not raw_ans:
        errors.append(f"{where}：ans 不能为空数组")
    for a in raw_ans:
        if isinstance(a, bool) or not isinstance(a, int):
            errors.append(f"{where}：ans 里的 {a!r} 不是整数下标；单选写 0，多选写 [0, 2]")
            continue
        if a < 0 or a >= len(opts):
            errors.append(f"{where}：ans={a} 超出选项范围（共 {len(opts)} 个选项，合法下标是 0～{len(opts) - 1}，注意从 0 开始数）")
    traps = qz.get("traps")
    if traps is not None:
        if not isinstance(traps, list):
            errors.append(f"{where}：traps 必须是数组，例如 [2]")
        else:
            for t in traps:
                if isinstance(t, bool) or not isinstance(t, int) or t < 0 or t >= len(opts):
                    errors.append(f"{where}：traps 里的 {t!r} 不是合法选项下标（0～{len(opts) - 1}）")
    onote = qz.get("onote")
    if onote is not None:
        if not isinstance(onote, dict):
            errors.append(f"{where}：onote 必须是对象，键为选项下标字符串，例如 {{\"3\": \"批注\"}}")
        else:
            for k in onote:
                if not str(k).lstrip("-").isdigit() or not (0 <= int(k) < len(opts)):
                    errors.append(f"{where}：onote 的键 {k!r} 不是合法选项下标（\"0\"～\"{len(opts) - 1}\"）")
    if allow_score and "score" in qz:
        sc = qz["score"]
        if isinstance(sc, bool) or not isinstance(sc, (int, float)) or sc <= 0:
            errors.append(f"{where}：score 分值必须是大于 0 的数字")


def validate(data):
    errors, warnings = [], []
    stats = {"subjects": 0, "cards": 0, "lectures": 0, "quiz": 0, "exams": 0}
    if not isinstance(data, dict):
        return ["顶层 JSON 必须是对象 {{...}}，不能是数组或直接一段文字"], warnings, stats

    subs = data.get("subjects")
    if not isinstance(subs, list) or not subs:
        return ["缺少非空数组 subjects：至少要有一门学科"], warnings, stats

    stats["subjects"] = len(subs)
    seen_sid = set()
    for si, s in enumerate(subs):
        sw = f"subjects[{si}]"
        if not isinstance(s, dict):
            errors.append(f"{sw} 必须是对象")
            continue
        sid = s.get("id")
        if not isinstance(sid, str) or not sid.strip():
            errors.append(f"{sw} 缺少 id（字符串，如 \"math\"）")
        elif sid in seen_sid:
            errors.append(f"{sw} 的 id={sid!r} 与其他学科重复，学科 id 必须唯一")
        else:
            seen_sid.add(sid)
        if not isinstance(s.get("name"), str) or not s["name"].strip():
            errors.append(f"{sw}（id={sid}）缺少 name（学科名称）")
        ed = s.get("examDate")
        if ed:
            if not isinstance(ed, str) or not re.match(r"^\d{4}-\d{2}-\d{2}$", ed):
                errors.append(f"{sw}（{s.get('name', sid)}）examDate 格式必须是 YYYY-MM-DD，例如 \"2027-01-15\"，当前为 {ed!r}")
            else:
                try:
                    date.fromisoformat(ed)
                except ValueError:
                    errors.append(f"{sw} examDate={ed!r} 不是真实存在的日期（检查月份/日）")
        tc = s.get("todayCount", 5)
        if isinstance(tc, bool) or not isinstance(tc, int) or not (1 <= tc <= 50):
            errors.append(f"{sw} todayCount 必须是 1～50 的整数（每天默认背几张），当前为 {tc!r}")

        chs = s.get("chapters")
        if not isinstance(chs, list) or not chs:
            errors.append(f"{sw}（{s.get('name', sid)}）缺少非空数组 chapters")
            chs = []
        seen_cid = set()
        for ci, ch in enumerate(chs):
            cw = f"{sw} 第 {ci + 1} 章"
            if not isinstance(ch, dict):
                errors.append(f"{cw} 必须是对象 {{no, title, cards}}")
                continue
            if not isinstance(ch.get("title"), str) or not ch["title"].strip():
                errors.append(f"{cw} 缺少 title（章节标题）")
            cards = ch.get("cards")
            if not isinstance(cards, list) or not cards:
                errors.append(f"{cw}（{ch.get('title', '')}）cards 必须是非空数组（一章至少一张卡）")
                continue
            for ki, c in enumerate(cards):
                kw = f"{cw} 第 {ki + 1} 张卡"
                if not isinstance(c, dict):
                    errors.append(f"{kw} 必须是对象")
                    continue
                cid = c.get("id")
                label = f"{kw}（id={cid}）"
                if not isinstance(cid, str) or not cid.strip():
                    errors.append(f"{kw} 缺少 id（同学科内唯一字符串）")
                elif cid in seen_cid:
                    errors.append(f"{label} 的 id 在同一学科内重复（与前面的卡重名，会导致进度互相覆盖）")
                else:
                    seen_cid.add(cid)
                if not isinstance(c.get("title"), str) or not c["title"].strip():
                    errors.append(f"{label} 缺少 title（考点标题）")
                elif len(c["title"]) > 45:
                    warnings.append(f"{label} 标题 {len(c['title'])} 字偏长，手机屏建议控制在 20 字左右")

                is_lec = c.get("kind") == "lecture"
                if is_lec:
                    stats["lectures"] += 1
                    blks = c.get("blocks")
                    body = c.get("body")
                    if blks is not None:
                        if not isinstance(blks, list) or not blks:
                            errors.append(f"{label} 讲解卡 blocks 必须是非空数组")
                        else:
                            for bi, b in enumerate(blks):
                                if not isinstance(b, dict) or not isinstance(b.get("body"), str) or not b["body"].strip():
                                    errors.append(f"{label} blocks[{bi}] 必须包含非空 body；块标题键名是 h（不是 t）")
                    elif not (isinstance(body, str) and body.strip()):
                        errors.append(f"{label} 讲解卡需要非空 blocks 或 body 至少填一个")
                else:
                    stats["cards"] += 1
                    if not isinstance(c.get("body"), str) or not c["body"].strip():
                        errors.append(f"{label} 缺少正文 body（HTML 字符串，如 \"<p class='txt'>…</p>\"）")

                v = c.get("verify")
                if v and v not in ALLOWED_VERIFY:
                    errors.append(f"{label} verify={v!r} 不合法，只能是 \"verified\"（已复算）/ \"checked\"（已核对）/ \"pending\"（待核）")
                st = c.get("stars", "")
                if st and (not isinstance(st, str) or re.search(r"[^☆★]", st)):
                    errors.append(f"{label} stars 只能用星号字符 ☆ 或 ★ 组成（如 \"☆☆\"，推荐用 ☆），当前为 {st!r}")

                if "fill" in c and c["fill"] is not None:
                    fb = c["fill"].get("body") if isinstance(c["fill"], dict) else c["fill"]
                    if not isinstance(fb, str) or not fb.strip():
                        errors.append(f"{label} fill 必须是非空字符串或含非空 body 的对象")

                if c.get("quiz"):
                    _check_quiz(c["quiz"], label + ".quiz", errors)
                    stats["quiz"] += 1

        exs = s.get("exams") or []
        if not isinstance(exs, list):
            errors.append(f"{sw} exams 必须是数组")
            exs = []
        for ei, ex in enumerate(exs):
            ew = f"{sw} 模考 exams[{ei}]"
            if not isinstance(ex, dict):
                errors.append(f"{ew} 必须是对象")
                continue
            dur = ex.get("duration", 0) or 0
            if isinstance(dur, bool) or not isinstance(dur, (int, float)) or dur < 0:
                errors.append(f"{ew} duration 必须是不小于 0 的数字（单位：分钟；0 表示不限时）")
            qs = ex.get("questions")
            if not isinstance(qs, list) or not qs:
                errors.append(f"{ew} questions 必须是非空数组")
                continue
            for qi, q in enumerate(qs):
                qw = f"{ew} 第 {qi + 1} 题"
                _check_quiz(q, qw, errors, allow_score=True)
            stats["exams"] += 1

    return errors, warnings, stats


def load_json(path):
    raw = Path(path).read_text(encoding="utf-8-sig")
    stripped = raw.strip()
    if stripped.startswith("```"):
        raise ValueError("文件内容以 ``` 开头：请把 AI 回复最外层的 ```json 和 ``` 代码块标记删掉，只保留纯 JSON")
    return json.loads(raw)


def main():
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "content.json"
    if not p.exists():
        print(f"[错误] 找不到文件：{p}")
        return 1
    try:
        data = load_json(p)
    except json.JSONDecodeError as e:
        print(f"[错误] JSON 语法错误：第 {e.lineno} 行第 {e.colno} 列附近 —— {e.msg}")
        lines = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        for ln in range(max(1, e.lineno - 1), min(len(lines), e.lineno + 1) + 1):
            print(f"  {ln:4d}: {lines[ln - 1][:120]}")
        print("  常见原因：① 用了中文逗号「，」而不是英文「,」 ② 最后一项后面多了逗号（尾随逗号） ③ 字符串里没转义英文双引号 ④ 括号没闭合")
        return 1
    except ValueError as e:
        print(f"[错误] {e}")
        return 1

    errors, warnings, stats = validate(data)
    for w in warnings:
        print(f"[提醒] {w}")
    if errors:
        print(f"[未通过] 共 {len(errors)} 处错误，请逐项修改：")
        for i, e in enumerate(errors, 1):
            print(f"  {i}. {e}")
        return 1
    print(f"[OK] {p.name} 校验通过：{stats['subjects']} 个学科，{stats['cards']} 张背诵卡，"
          f"{stats['lectures']} 张讲解卡，{stats['quiz']} 道随堂练习，{stats['exams']} 套模考"
          + (f"（另有 {len(warnings)} 条非阻塞提醒）" if warnings else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
