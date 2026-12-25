# -*- coding: utf-8 -*-
"""
一行构建复习站（先校验 content.json，通过后才原子覆盖输出文件；写错不会弄坏线上旧站）
用法:
  python scripts/build.py                          # 默认 content.json -> docs/index.html
  python scripts/build.py content.json             # 默认输出同样是 docs/index.html
  python scripts/build.py content.json dist/index.html   # 显式指定第二个参数才会写到别的路径
  python scripts/build.py examples/minimal.content.json out.html
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import site_builder  # noqa: E402
from check_content import load_json, validate  # noqa: E402


def build_safe(input_path, output_path):
    input_path, output_path = Path(input_path), Path(output_path)
    data = load_json(input_path)
    errors, warnings, stats = validate(data)
    for w in warnings:
        print(f"[提醒] {w}")
    if errors:
        print(f"[未生成] content.json 有 {len(errors)} 处错误，已保留原有 {output_path} 不变：")
        for i, e in enumerate(errors, 1):
            print(f"  {i}. {e}")
        return 1
    html = site_builder.build(data)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = output_path.with_suffix(output_path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    tmp.replace(output_path)
    print(f"[OK] 已生成 {output_path}（{len(html.encode('utf-8'))} 字节）："
          f"{stats['subjects']} 学科 / {stats['cards']} 背诵卡 / {stats['lectures']} 讲解卡 / "
          f"{stats['quiz']} 练习 / {stats['exams']} 模考")
    return 0


def main():
    a = [Path(x) for x in sys.argv[1:]]
    inp = a[0] if len(a) >= 1 else ROOT / "content.json"
    out = a[1] if len(a) >= 2 else (ROOT / "docs" / "index.html")
    try:
        rc = build_safe(inp, out)
    except ValueError as e:
        print(f"[未生成] JSON 解析失败：{e}（原有输出文件保持不变）")
        return 1
    except Exception as e:
        import json as _j
        print(f"[未生成] 构建失败：{type(e).__name__}: {e}（原有输出文件保持不变）")
        if isinstance(e, _j.JSONDecodeError):
            print(f"  JSON 位置：第 {e.lineno} 行第 {e.colno} 列")
        return 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
