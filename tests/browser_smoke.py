# -*- coding: utf-8 -*-
"""
可选浏览器冒烟测试（需 pip install playwright 且已安装 chromium）：
检查生成的页面在桌面/手机上无报错、无横向溢出，背诵/遮挡/闪卡/今日任务/练题/模考/错题本/分享弹窗可用。
不假设具体考点内容，任何替换后的 content.json 都能跑。
用法: python tests/browser_smoke.py [html路径，默认 docs/index.html]
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
target = Path(sys.argv[1]) if len(sys.argv) > 1 else (ROOT / "docs" / "index.html")

from playwright.sync_api import sync_playwright


def main():
    fails = []
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        for name, w, h in (("desktop", 1280, 900), ("m390", 390, 844), ("m360", 360, 640)):
            ctx = b.new_context(viewport={"width": w, "height": h}, is_mobile=(w < 600), has_touch=(w < 600))
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("dialog", lambda d: d.accept())
            pg.goto(target.resolve().as_uri())
            pg.wait_for_timeout(250)
            ov = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            if ov > 0:
                fails.append(f"{name} 横向溢出 {ov}px")
            pg.click('.seg button[data-mode="mask"]'); pg.wait_for_timeout(60)
            pg.click('.seg button[data-mode="card"]'); pg.wait_for_timeout(80)
            pg.click("#fExit"); pg.wait_for_timeout(60)
            if pg.locator("#segQuiz").is_visible():
                pg.click("#segQuiz"); pg.wait_for_timeout(80)
                pg.click("#qExit"); pg.wait_for_timeout(60)
            if pg.locator("#segExam").is_visible():
                pg.click("#segExam"); pg.wait_for_timeout(80)
                pg.click("#eExit"); pg.wait_for_timeout(60)
            if pg.locator("#segWrong").is_visible():
                pg.click("#segWrong"); pg.wait_for_timeout(80)
                pg.click("#wbExit"); pg.wait_for_timeout(60)
            if pg.get_attribute('.seg button[data-mode="read"]', "class") != "on":
                fails.append(f"{name} 退出全屏模式后未回到背诵模式")
            if not pg.locator("#todayBox").is_visible():
                fails.append(f"{name} 今日任务卡不可见")
            pg.locator(".site-foot .js-share").first.click()
            pg.wait_for_timeout(100)
            if not pg.locator("#shareMask").is_visible():
                fails.append(f"{name} 分享弹窗打不开")
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(60)
            if pg.locator("#shareMask").is_visible():
                fails.append(f"{name} Esc 关不掉分享弹窗")
            if errs:
                fails.append(f"{name} JS 报错: {errs[:2]}")
            ctx.close()
        b.close()
    print("BROWSER SMOKE FAILS:", ", ".join(fails) if fails else "none")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
