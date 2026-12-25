# 一键生成提示词 · AI 编程工具（WorkBuddy / Claude Code / Trae / Cursor / Codex）

适用场景：你已经 **Use this template** 建好了仓库，并且用 AI 编程工具打开了这个仓库的本地副本。

**推荐做法**：把课件/笔记照片放在**仓库外面**的文件夹（例如 `D:/复习资料/概率论` 或桌面某个文件夹），避免和仓库文件混在一起。如果把照片放进了仓库里的 `_photos/` 文件夹，也没关系——仓库自带的 `.gitignore` 已经忽略了 `_photos/`、`_work_transcript.md` 和 `_work/`。

## 复制这段发给 AI

````text
请把这个复习站模板填成我的复习站，只改内容和必要配置，不改生成器与校验脚本。

1. 先读根目录的 README.md 和 docs/字段说明.md，并参考 examples/minimal.content.json 的结构。
2. 逐张打开并放大查看我指定照片目录里的课件/手写/提纲照片（照片在仓库外时我直接给你绝对路径；在仓库内时放在 `_photos/`，这个目录已被 .gitignore 忽略）：
   - 先写一份 `_work_transcript.md` 逐字记录辨认结果（保留原编号，看不清的写〔……〕）。这个文件名已被 .gitignore 忽略，不要提交它。
   - 手写笔记与老师提纲/打印件冲突时，以老师提纲为准，并在 notes 里记录冲突点。
   - 老师提纲里「自行翻阅」「略」但没展开、而教材明确有的内容，写进该卡的 fill:{body,src}（教材补全），正文仍按老师口径写。
3. 据此生成/替换根目录 content.json，遵守这些硬规则：
   - 只输出纯 JSON 数据文件（UTF-8，不带 Markdown 代码块围栏标记）。
   - 一考点一张普通卡（id 同学科唯一），title ≤ 20 字，body 用 <p class='txt'>、<ul class='rows'><li>、<b>、<p class='note'>、<sup>/<sub>；公式用 Unicode，不引 MathJax 或任何外部库。
   - 老师强调的考点标 stars（☆/☆☆/☆☆☆），没强调的不乱加星。
   - 每张卡写 src 来源；verify 默认 pending，只有对照教材或可靠复算确认后才写 checked / verified。
   - 重点章节配讲解卡 kind:"lecture"（blocks:[{"h":"标题","body":"HTML"}]，注意标题键是 h，不要写 quiz）。
   - 每个重点考点尽量配一道 quiz：ans 必填且从 0 开始（第一个选项为 0），单选写数字、多选写数组，键名只能是 ans（不是 answer），写清 why 解析和 traps/onote 陷阱批注。
   - 按主要题型出一套模考 exams（duration 单位分钟，questions 带 score 分值，每题也必须带 ans）。
   - 如果我问过或告诉过你考试日期，填该学科的 examDate（YYYY-MM-DD）；没确切日期就保持空字符串 ""。
   - about 不要保留模板原作者的信息：author 改成我指定的昵称（我没指定就留 ""）；siteUrl 若已上线填我的 Pages 地址，没上线先留 ""；repo 和 feedback 如果当前 git origin 指向我自己的新仓库（不是模板仓库）就填 origin 及 origin/issues，否则都清空为 ""。
4. 依次运行（Windows 通常用 python 或 py，macOS/Linux 用 python3）：
   - python scripts/check_content.py content.json
   - python scripts/build.py content.json docs/index.html
   - python scripts/verify_html.py docs/index.html content.json
   任何一个报错都必须按中文提示修好 content.json 后重跑，不许为了通过测试去改 scripts/ 或 site_builder.py。
5. 如果环境里能运行 Playwright：先确认已安装（缺则运行 python -m pip install playwright 和 python -m playwright install chromium），再运行 python tests/browser_smoke.py docs/index.html，确认输出 BROWSER SMOKE FAILS: none；如果环境装不了浏览器，就用系统默认浏览器打开 docs/index.html 检查背诵/遮挡/练题/模考和今日任务能否正常使用，并把「未跑浏览器自动化」如实告诉我。
6. 最后向我汇报：
   - 生成了多少章、多少张背诵卡、讲解卡、练习和模考题；
   - 「待我人工核对」的 pending 卡清单和照片里看不清的位置；
   - 我下一步需要做的两件事（① 在 Settings → Pages 选 main 分支 /docs 目录发布；② 上线后把网址填回 about.siteUrl 再跑一次构建）。
7. 关于提交 git（严格遵守）：
   - 绝不执行 `git add .` 或 `git add -A`；只精确执行 `git add content.json docs/index.html`（若改了 styles.css 才加 styles.css）。
   - 执行前用 `git status --short` 检查暂存区里没有照片、没有 `_work_transcript.md` 和任何我不想公开的个人资料。
   - 经我确认后再执行 git commit 和 git push（我没确认就先停在本地构建好这一步，不要擅自推到公网）。
````

## 给使用者的一句话提醒

- **仓库公开 = 里面的文件全网可见**：哪怕后来删文件，历史 commit 里也可能留着。所以尽量把照片放仓库外的文件夹，`.gitignore` 只是兜底保险。
