# -*- coding: utf-8 -*-
"""
一键自测（无需联网、无需浏览器、无需第三方库，Python 3.8+）：
使用脚本内置的独立测试数据，不依赖你根目录 content.json 的具体卡片数量或字段，换成自己的资料后仍可随时运行。
验证内容：
1) 仓库自带 examples/minimal.content.json 与根目录 content.json 均能通过字段校验，minimal 能成功构建并通过 HTML 自检；
2) 常见 AI 生成错误（缺 ans、ans 越界、中文逗号、代码块围栏、id 重复、examDate 非法、verify 拼错等）全部能被拦下；
3) 用坏数据跑 build.py 时，原有的好 HTML 文件字节完全不变（不会把线上好站覆盖坏）；
4) 自定义 siteTitle / siteWord 确实写入生成的 HTML。
用法: python scripts/selftest.py
"""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def make_fixture():
    return {
        "siteTitle": "自测专用标题XYZ",
        "siteWord": "自测后缀ABC",
        "subjects": [{
            "id": "s1", "badge": "测", "name": "自测学科",
            "chapters": [{"no": "01", "title": "第一章", "cards": [
                {"id": "k1", "title": "考点一", "stars": "☆☆", "body": "<p class='txt'>内容一</p>",
                 "quiz": {"q": "题一", "opts": ["甲", "乙", "丙"], "ans": 1, "why": "解析"}},
                {"id": "k2", "title": "考点二", "body": "<p class='txt'>内容二</p>"}
            ]}]
        }]
    }


def run(args):
    return subprocess.run([PY] + args, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8")


def main():
    fails = []
    n_ok = 0

    def check(name, cond, extra=""):
        nonlocal n_ok
        if cond:
            n_ok += 1
        else:
            fails.append(name)
            print(f"  [FAIL] {name} {extra}")

    for label, p in (("minimal", ROOT / "examples" / "minimal.content.json"), ("root_content", ROOT / "content.json")):
        r = run(["scripts/check_content.py", str(p)])
        check(f"{label}_check_ok", r.returncode == 0, r.stdout[-300:] + r.stderr[-300:])

    base = make_fixture()

    bad_cases = {}
    d = copy.deepcopy(base); d["subjects"][0]["chapters"][0]["cards"][0]["quiz"]["ans"] = 99
    bad_cases["ans_out_of_range"] = (json.dumps(d, ensure_ascii=False), "超出选项范围")

    d = copy.deepcopy(base); d["subjects"][0]["chapters"][0]["cards"][0]["quiz"].pop("ans")
    bad_cases["missing_ans"] = (json.dumps(d, ensure_ascii=False), '"ans"')

    d = copy.deepcopy(base); d["subjects"][0]["chapters"][0]["cards"][0]["quiz"]["ans"] = "A"
    bad_cases["ans_string_letter"] = (json.dumps(d, ensure_ascii=False), "不是整数")

    d = copy.deepcopy(base); d["subjects"][0]["chapters"][0]["cards"][1]["id"] = "k1"
    bad_cases["duplicate_card_id"] = (json.dumps(d, ensure_ascii=False), "重复")

    d = copy.deepcopy(base); d["subjects"][0]["examDate"] = "2027年1月15日"
    bad_cases["bad_exam_date"] = (json.dumps(d, ensure_ascii=False), "YYYY-MM-DD")

    d = copy.deepcopy(base); d["subjects"][0]["chapters"][0]["cards"][0]["verify"] = "ok"
    bad_cases["bad_verify"] = (json.dumps(d, ensure_ascii=False), "verified")

    bad_cases["cn_comma_colon"] = ('{"siteTitle":"x","subjects"：[]}', None)
    bad_cases["code_fence"] = ("```json\n" + json.dumps(base, ensure_ascii=False) + "\n```", "```")

    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        min_out = tdp / "min.html"
        r = run(["scripts/build.py", "examples/minimal.content.json", str(min_out)])
        check("minimal_build_ok", r.returncode == 0, r.stdout[-200:])
        r = run(["scripts/verify_html.py", str(min_out), "examples/minimal.content.json"])
        check("minimal_verify_ok", r.returncode == 0, r.stdout[-200:])

        # 自定义标题/小字写入 HTML
        sys.path.insert(0, str(ROOT))
        import site_builder
        h = site_builder.build(base)
        check("siteTitle_in_html", "自测专用标题XYZ" in h)
        check("siteWord_in_html", "自测后缀ABC" in h)

        for name, (raw, expect_kw) in bad_cases.items():
            f = tdp / (name + ".json")
            f.write_text(raw, encoding="utf-8")
            r = run(["scripts/check_content.py", str(f)])
            ok = r.returncode == 1 and (expect_kw in r.stdout if expect_kw else True)
            check("reject_" + name, ok, r.stdout[-200:])

        # 坏数据不覆盖已有好 HTML（用缺 ans 的数据测）
        good_out = tdp / "out.html"
        good_out.write_bytes(b"GOOD_PREVIOUS_BUILD")
        bad_f = tdp / "bad.json"
        bad_data = copy.deepcopy(base)
        bad_data["subjects"][0]["chapters"][0]["cards"][0]["quiz"].pop("ans")
        bad_f.write_text(json.dumps(bad_data, ensure_ascii=False), encoding="utf-8")
        r = run(["scripts/build.py", str(bad_f), str(good_out)])
        check("bad_build_exit_1", r.returncode == 1)
        check("good_html_untouched", good_out.read_bytes() == b"GOOD_PREVIOUS_BUILD")

    print(f"SELFTEST: {n_ok} passed, {len(fails)} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
