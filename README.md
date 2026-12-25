# 期末复习 / 自学复习站生成器（final-review-site）

把课件照片、手写笔记或提纲交给 AI，生成一个**单文件、能背能练能分享**的复习网站。只要替换一个 `content.json`，不会写代码也能拥有。

- **在线演示（通用公开示例数据）**：https://xww25.github.io/final-review-site/
- **零后端、零注册、零外部运行时依赖**：生成的是一个 HTML 文件，GitHub Pages 直接托管；公式用 Unicode 排版，不引 MathJax / CDN。
- **进度只存在使用者自己的浏览器里**（localStorage），不上传任何服务器；支持导出 / 导入 JSON 换设备。
- **写错 JSON 不会弄坏线上站**：构建前先做字段级校验，有错就拒绝覆盖旧页面，并用中文说明错在哪一项。

| 桌面端 | 手机端（390px） |
|---|---|
| ![桌面端效果](assets/screenshot-desktop.png) | ![手机端效果](assets/screenshot-mobile.png) |

## 为什么它能真的帮人复习

针对**打开链接复习的人**：

- **今日任务**：一打开不用面对几十上百张卡，直接给出「今天先做这 N 张」；按「待加强 → 到期复习 → 高频新卡」挑选，在 `content.json` 填了 `examDate`（考试日期）后自动按剩余天数倒推每天量。背完「记住了」的卡会自动从清单划掉。
- **待核对汇总，防背错**：AI 整理的内容可能错，所有 `verify: "pending"` 的卡（含讲解卡）会聚合成一条显眼的提醒，一键「只看待核对」集中核对。
- **考前抢分筛选**：「只看高频 ☆☆+」一键只看老师画了星的重点；另有「只看未掌握」「只看待加强」和关键词搜索。
- **完整闭环**：背诵 → 遮挡自测 → 闪卡三档评分 → 练题（选完即判、解析同屏、答错回炉）→ 限时模考（答题卡 / 交卷判分）→ 错题本（重做 / 导出 Markdown）。
- **两种补充材料**：`fill` 教材补全默认折叠、点按钮才展开；`kind: "lecture"` 讲解卡按块折叠，不计入掌握度，专门放定义 / 推导 / 例题。
- **一键分享给同学**：内嵌 SVG 二维码（构建期生成，不联网）、复制链接、保存 560×700 PNG 海报。

## 三步做出你自己的复习站

### 第 1 步：从模板建仓库

点右上角 **Use this template → Create a new repository**，仓库名用英文（例如 `my-review-site`）。

（如果页面上没有「Use this template」按钮，也可以点 **Fork** 把仓库复制到自己账号，或 `git clone` 后把远端改成自己的新仓库。）

模板自带一份通用公开示例数据，建好后你的站点内容就是这份示例，**不含任何原作者的个人课程笔记**。

### 第 2 步：让 AI 把课件照片整理成 `content.json`

在豆包 / 元宝 / ChatGPT 里，上传课件照片，粘贴 `prompts/一键生成-豆包.md` 里的提示词，它会返回一份 JSON；或者在使用 AI 编程工具（WorkBuddy / Claude Code / Trae / Cursor 等）时，用 `prompts/一键生成-WorkBuddy.md`。

懒人版内嵌提示词（可直接复制）：

````text
请把我的课件照片整理成复习网站的数据文件 content.json。
规则：
1. 逐张看清照片再写，看不清的地方标〔……〕并标 "verify":"pending"，不要猜；老师没讲但教材有的补充放进 "fill":{"body":"…","src":"教材"}。
2. 结构严格为 {"siteTitle":"我的复习站","subjects":[{"id":"subject1","badge":"学","name":"科目名","tagline":"副标题","examDate":"","todayCount":5,"chapters":[{"no":"01","title":"章名","cards":[...]}]}]}。
3. 每张普通卡：{"id":"唯一英文编号","title":"考点名（≤20字）","stars":"☆或☆☆☆（老师强调程度，没强调就留空）","src":"来源（课件/教材）","verify":"pending","body":"<p class='txt'>…</p>"}。正文只用 <p class='txt'>、<ul class='rows'><li>、<b>、<p class='note'>、<sup>、<sub>，公式用 Unicode，不要用 MathJax。
4. 卡片可加 "quiz":{"q":"题干","opts":["选项A","选项B","选项C","选项D"],"ans":0,"why":"解析","traps":[2],"onote":{"2":"陷阱提醒"}}。注意 ans 必填且从 0 开始数（第一个选项是 0），单选写数字、多选写数组如 [0,2]。
5. examDate 只有确定考试日期才填 "YYYY-MM-DD"，不确定就写 ""。
6. 只输出一个 ```json 代码块，代码块内只放纯 JSON（不要注释和多余说明）；如需提醒人工核对的地方，放在代码块外面简短列出。
````

拿到回复后，**只复制 ` ```json ` 与 ` ``` ` 之间的内容**（不要复制标记本身，也不要复制代码块后面的核对清单），保存为仓库根目录的 `content.json` 替换原文件。

### 第 3 步：生成网页并发布到 GitHub Pages

默认发布方式是 **分支托管（`main` 分支的 `/docs` 目录）**，不需要配置 Actions 权限，也不依赖 fork 后默认关闭的 Actions。

1. **生成 `docs/index.html`**（二选一）：
   - **用 AI 编程工具**：让 AI 按 `prompts/一键生成-WorkBuddy.md` 执行。它会生成 `content.json`、在本地跑构建生成 `docs/index.html` 并汇报结果；推送前你确认一下文件列表里没有课件照片，再让它 push（或自己 push）。
   - **本机自己跑命令（Python 3.8 以上，零第三方库）**：Windows 用 `python`（或 `py`），macOS / Linux 用 `python3`，在仓库根目录运行：

     ```bash
     python scripts/build.py
     ```

     默认把 `content.json` 生成到 `docs/index.html`（传 `python scripts/build.py content.json` 也是输出到 `docs/index.html`），构建前自动校验字段。然后精确提交这两个文件（**不要图省事 `git add .`**，避免误传课件原图）：

     ```bash
     git add content.json docs/index.html
     git commit -m "update my content"
     git push
     ```

2. **开启 Pages**：打开仓库 `Settings → Pages`：
   - `Build and deployment` → `Source` 选 **Deploy from a branch**
   - `Branch` 选 **main**，右侧目录下拉选 **/docs**，点 **Save**
3. 等 1～2 分钟，打开 `https://<你的用户名>.github.io/<你的仓库名>/` 就能看到。
4. **把页脚和二维码改成你自己的信息**：打开 `content.json` 的 `about`：
   - `siteUrl` 填上面你的 Pages 网址（决定分享二维码和海报指向哪里）；
   - `author` 改成你的昵称（不想署名就留 `""`）；
   - `repo` 改成你自己仓库的地址，`feedback` 改成你仓库的 Issues 地址（不需要这两项链接就都改成 `""`）；
   - 改完重新跑一次 `python scripts/build.py` 并推送（或让 AI 编程工具帮你改完重新生成推送），线上二维码和页脚就都是你的了。

> **更省事：不想装 Python，也不想跑本地命令？**
> 可以用仓库附带的 GitHub Actions 工作流自动完成构建，见下文[「可选：GitHub Actions 自动构建发布」](#可选github-actions-自动构建发布)。

## 目录结构

```
├── content.json                  # 你的站点内容（唯一需要改的数据文件；当前为公开示例）
├── site_builder.py               # 生成器（纯 Python 标准库）
├── styles.css                    # 主题样式（想改配色只改顶部 CSS 变量）
├── docs/
│   ├── index.html                # 生成产物，GitHub Pages 直接托管这里
│   └── 字段说明.md                # content.json 全部字段的详细说明与示例
├── examples/
│   └── minimal.content.json      # 极简起步模板（1 章 2 卡，占位文字，适合照着改）
├── scripts/
│   ├── build.py                  # 构建：先校验再原子写文件（默认 content.json → docs/index.html）
│   ├── check_content.py          # 单独校验 JSON，中文指出错误字段
│   ├── verify_html.py            # 检查 HTML 无占位符残留、卡片数量与 content.json 一致
│   └── selftest.py               # 无需浏览器的自测（用内置测试数据，换了自己的 content.json 也能跑）
├── tests/
│   └── browser_smoke.py          # 可选浏览器冒烟测试（需安装 Playwright + Chromium）
├── prompts/
│   ├── 一键生成-豆包.md           # 对话式 AI 完整提示词（手机/网页即可用）
│   ├── 一键生成-WorkBuddy.md      # AI 编程工具完整工作流提示词
│   └── 图片转录规范.md            # 课件照片逐字转录规范（防编造）
└── workflow/
    └── pages.yml                 # 可选 Actions 工作流（放到 .github/workflows/ 下生效）
```

## content.json 字段速查

| 层级 | 常用字段 | 说明 |
|---|---|---|
| 顶层 | `siteTitle` / `siteWord` | `siteTitle`：分享海报与系统分享标题；`siteWord`：顶栏学科旁的小字后缀与浏览器标签后缀 |
| 顶层 | `about` | `{author, siteUrl, repo, feedback, note}`：页脚署名、源码链接、反馈链接、说明与分享二维码地址（链接只接受 http/https） |
| 学科 `subjects[]` | `id` / `badge` / `name` / `tagline` | 学科 ID（唯一）/ 顶栏徽章字 / 学科名 / 副标题 |
| 学科 | `examDate` / `todayCount` | 可选：`examDate` 格式 `YYYY-MM-DD` 或 `""`（填日期开启倒计时倒推每日量）；`todayCount` 默认每日任务张数（默认 5） |
| 学科 | `chapters` / `exams` / `notes` | 章节数组 / 模考卷数组 / 页末整理说明列表 |
| 卡片 `cards[]` | `id` / `title` / `stars` / `body` | ID（同学科唯一）/ 标题 / `☆`~`☆☆☆` / HTML 正文 |
| 卡片 | `src` / `verify` / `fill` / `quiz` | 来源标签 / `verified` 已复算、`checked` 已核对、`pending` 待核 / 教材补全 / 练习题 |
| 讲解卡 | `kind:"lecture"` + `blocks` + `ts` | `blocks` 为 `[{"h":"块标题","body":"HTML"}]`（标题键是 **h**）；`ts` 可选网课时间点；不计掌握度 |
| 练习题 | `q` / `opts` / `ans` / `why` / `traps` / `onote` | `ans` **必填且从 0 开始**：单选写 `0`，多选写 `[0, 2]`；`traps` 陷阱选项下标；`onote` 按选项键 `"0"` 写批注 |
| 模考卷 | `title` / `duration` / `questions` | `duration` 单位是**分钟**（0 或省略为不限时）；`questions` 可额外带 `score` 分值 |

完整字段示例见 [`docs/字段说明.md`](docs/字段说明.md) 和 [`examples/minimal.content.json`](examples/minimal.content.json)。

## 本地命令与自检

全部脚本只用 Python 标准库（Python 3.8+；下面写 `python`，macOS/Linux 可换成 `python3`）：

```bash
python scripts/check_content.py content.json   # 检查 JSON 字段，中文报错
python scripts/build.py                        # 校验通过后生成 docs/index.html
python scripts/verify_html.py docs/index.html content.json  # 检查生成结果完整
python scripts/selftest.py                     # 自测脚本：内置独立数据，验证坏数据拦截与防覆盖
```

可选浏览器冒烟测试（需安装 Playwright 包并下载它对应的 Chromium 浏览器）：

```bash
python -m pip install playwright
python -m playwright install chromium
python tests/browser_smoke.py docs/index.html   # 输出 BROWSER SMOKE FAILS: none 即通过
```

## 可选：GitHub Actions 自动构建发布

默认的 `main / docs` 分支托管已经足够用；如果你希望**只在 GitHub 网页粘贴 `content.json` 就自动重新发布**，可以启用 Actions。**按下面顺序操作，避免第一次运行失败**：

1. **先切 Pages 来源**：打开 `Settings → Pages`，把 `Source` 从 `Deploy from a branch` 改为 **GitHub Actions**（如果原本还没开启 Pages，同样直接选 GitHub Actions）。
2. **确认 Actions 已启用**：点仓库顶部的 `Actions` 标签页；若页面提示「Workflows aren’t being run on this repository」，点 **I understand my workflows, go ahead and enable them**。
3. **再添加工作流文件**：回到仓库文件列表（`< > Code` 页），点 **Add file → Create new file**，文件名输入 `.github/workflows/pages.yml`；打开仓库里现有的 `workflow/pages.yml` 复制全部内容粘贴进去，点 **Commit changes…** 提交。这次提交就会触发第一次自动部署。
4. **看运行结果**：过 1～2 分钟打开 `Actions` 页看到绿色勾即发布成功；若显示失败，点进失败的那条记录底部点 **Re-run jobs** 重跑一次。

之后每次修改 `content.json` 提交，Actions 都会依次执行「字段校验 → 构建到 `dist/` → 产物自检 → 发布 Pages」。
**若 JSON 写错，Action 会在第一步失败并停止，线上旧网站不会被覆盖或清空**；在 Actions 详情页能看到具体哪一项字段写错。

## 常见问题

| 问题 | 答 |
|---|---|
| 我的复习进度别人看得到吗？ | 看不到。进度只存在各自设备浏览器的 localStorage，不联网、不上传。 |
| 换手机或换浏览器进度没了怎么办？ | 旧设备页脚点「导出进度」保存 JSON，新设备点「导入进度」；同一卡片会保留掌握等级更高 / 复习时间更晚的记录。 |
| 二维码扫出来打不开、或页脚链接跳到模板原作者仓库？ | 在 `content.json` 的 `about` 里把 `siteUrl` 改成你实际的 Pages 网址，把 `repo`/`feedback` 改成你自己仓库地址（或清空为 `""`），重新构建并推送。 |
| 为什么提示缺 `ans` 或 `ans` 超出选项范围？ | 每道练习/模考题都必须写 `ans`（下标从 **0** 开始：第 1 个选项写 0，第 2 个写 1）。单选写整数，不要写 `"A"`。 |
| 怎么只生成一个 HTML 存本地双击看？ | 运行 `python scripts/build.py content.json out.html`（明确传第二个参数 `out.html`），直接用浏览器打开 `out.html` 即可离线使用。 |
| 课件照片会被一起传到公开仓库吗？ | `.gitignore` 已默认忽略 `_photos/`、`_work_transcript.md` 和 `_work/`；另外建议 push 前看一眼提交文件列表，确认没有 `git add` 照片原图。 |
| 想改主题颜色？ | 改 `styles.css` 顶部的 `:root` CSS 变量（如 `--accent`、`--card`），重新运行构建。 |
| 支持打印成小抄吗？ | 页面自带打印样式（自动隐藏按钮、今日任务和弹窗），浏览器直接 Ctrl+P 即可。 |

## License

MIT License（见 [LICENSE](LICENSE)）。生成的复习站归你自己所有，随便用。
