# -*- coding: utf-8 -*-
"""
通用多学科复习站生成器（数据驱动）
用法:  python site_builder.py content.json out.html
输入:  content.json  —— 见 template/content.science.stub.json / 03_内容管线.md / 07、08 规格
输出:  单文件静态 HTML（零外部依赖，可直接 GitHub Pages 托管）
说明:  v1 三模式（00–05）/ v2 练题 + 教材补全（07）/ v3 讲解卡 + 模考 + 错题本 + 可信度标签（08）
       v3.1 首访引导 + 进度导出导入（09）/ v3.2 站点身份 about + 分享二维码海报（10）
       v3.3 今日任务（examDate 倒计时 / todayCount）+ 待核对汇总筛选 + 只看高频 ☆☆+（11）
"""
import html as H
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSS = (HERE / "styles.css").read_text(encoding="utf-8")
EXTRA_CSS = r"""
.subj-sel{height:34px;border-radius:999px;border:1px solid var(--line2);background:var(--card);color:var(--ink);font-size:13.5px;font-weight:600;padding:0 10px;font-family:inherit;max-width:150px}
.subj-sel:focus{outline:2px solid var(--accent);outline-offset:1px}
.subject{display:none}
.subject.on{display:block}
.hero h1 .sub{font-weight:400;font-size:22px;color:var(--muted);margin-left:6px}
.footnote .src{font-family:var(--mono);font-size:11px;color:var(--muted)}
@media (max-width:600px){
  .subj-sel{height:30px;font-size:12px;max-width:110px;padding:0 6px}
  .hero h1 .sub{display:block;margin-left:0;font-size:15px;margin-top:2px}
}
/* ===== v2 增补：来源标签 / 教材补全按钮 / 练题模式（2026-12-25） ===== */
.card-src{font-family:var(--mono);font-size:11px;color:var(--muted);border:1px solid var(--line2);border-radius:999px;padding:0 7px;line-height:1.7;white-space:nowrap}
.fill-wrap{margin-top:8px}
.fill-btn{font-family:inherit;font-size:12.5px;color:var(--accent-ink);background:var(--accent-soft);border:1px dashed rgba(79,95,214,.45);border-radius:8px;padding:4px 10px;line-height:1.6}
.fill-btn:hover{background:rgba(79,95,214,.16)}
.fill-body{margin-top:8px;padding:9px 12px;background:var(--card2);border-left:3px solid var(--accent);border-radius:0 var(--r-s) var(--r-s) 0;font-size:14px;line-height:1.7;color:var(--ink2)}
.fill-body b,.fill-body strong{color:var(--ink)}
.fill-body .txt{margin:0}
.fill-body .rows{display:flex;flex-direction:column;gap:2px}
.fill-src{margin-top:6px;font-family:var(--mono);font-size:11px;color:var(--muted)}
.fill-in-flash{margin-top:12px;padding:8px 10px;border-left:3px solid var(--accent);background:var(--card2);border-radius:0 8px 8px 0;font-size:14px}
body.mode-mask .pt:not(.open) .fill-wrap{filter:blur(6px);opacity:.38;pointer-events:none}
body.mode-mask .pt.open .fill-wrap{filter:none;opacity:1}
.qwrap{display:none;position:fixed;inset:0;z-index:60;background:var(--bg);overflow:hidden}
body.mode-quiz .qwrap{display:block}
body.mode-quiz .topbar,body.mode-quiz .layout{display:none}
.qcard{justify-content:flex-start;cursor:default}
.q-head{display:flex;align-items:center;gap:10px;flex-wrap:wrap;font-family:var(--mono);font-size:12px;color:var(--muted)}
.q-head .ftag{margin:0}
.qstem{margin-top:6px;font-size:16.5px;line-height:1.75;color:var(--ink);font-weight:500}
.qstem p,.qwhy p{margin:0 0 4px}
.qstem b,.qstem strong,.qwhy b,.qwhy strong{color:var(--ink)}
.qstem .note,.qwhy .note{margin-top:8px;font-size:12.5px;line-height:1.65;color:var(--red);background:var(--red-soft);border-left:3px solid var(--red);padding:5px 9px;border-radius:0 5px 5px 0}
.qstem .rows,.qwhy .rows{display:flex;flex-direction:column;gap:2px}
.qopts{margin-top:16px;display:flex;flex-direction:column;gap:9px}
.q-opt{display:flex;align-items:flex-start;gap:10px;text-align:left;width:100%;padding:11px 13px;border-radius:12px;border:1px solid var(--line2);background:var(--card);color:var(--ink);font-size:15px;line-height:1.6;transition:border-color .12s,background .12s}
.q-opt:hover{border-color:var(--accent)}
.q-opt i{font-style:normal;font-family:var(--mono);font-size:12.5px;font-weight:700;color:var(--ink2);background:rgba(31,27,22,.07);border-radius:7px;padding:1px 7px;flex:none;margin-top:1px}
.q-opt.sel{border-color:var(--accent);background:var(--accent-soft)}
.q-opt.sel i{background:var(--accent);color:#fff}
.q-opt.right{border-color:var(--green);background:var(--green-soft)}
.q-opt.right i{background:var(--green);color:#fff}
.q-opt.wrong{border-color:var(--red);background:var(--red-soft)}
.q-opt.wrong i{background:var(--red);color:#fff}
.q-opt[disabled]{cursor:default}
.q-onote{display:block;margin-top:4px;font-style:normal;font-size:12.5px;color:var(--muted)}
.q-submit{margin-top:14px;height:44px;border-radius:11px;border:1px solid var(--ink);background:var(--ink);color:#fff;font-size:15px;font-weight:600;width:100%}
.q-res{margin-top:16px;padding-top:12px;border-top:1px dashed var(--line2)}
.q-verdict{font-weight:700;font-size:15px}
.q-verdict.ok{color:var(--green)}
.q-verdict.no{color:var(--red)}
.qwhy{margin-top:6px;font-size:14.5px;line-height:1.78;color:var(--ink2)}
.qwhy h4{font-size:12px;font-family:var(--mono);color:var(--muted);margin:0 0 2px}
.qscore{font-family:var(--mono);font-size:12px;color:var(--ink2)}
#qCtl .btn{height:46px}
@media (max-width:600px){ .qstem{font-size:15.5px} .q-opt{font-size:14.5px;padding:10px 11px} }
@media (max-width:600px){
  .qwrap .flash-top{font-size:11px;gap:6px}
  .qwrap .flash-top #qChap{display:none}
  .qwrap .flash-top button{height:28px;padding:0 9px;font-size:12px}
}
@media (max-height:520px){ .qstem{margin-top:2px;font-size:15px} .qopts{margin-top:8px;gap:6px} .q-opt{padding:8px 10px} }
/* ===== v3 增补：讲解卡 / 可信度标签 / 整卷模考 / 错题本（2026-12-25） ===== */
.card-verify{font-family:var(--mono);font-size:10.5px;border-radius:999px;padding:0 7px;line-height:1.75;white-space:nowrap;border:1px solid var(--line2);color:var(--ink2);background:var(--card2)}
.card-verify.v-verified{color:var(--green);border-color:rgba(31,110,79,.35);background:var(--green-soft)}
.card-verify.v-checked{color:var(--accent-ink);border-color:rgba(79,95,214,.3);background:var(--accent-soft)}
.card-verify.v-pending{color:var(--amber);border-color:rgba(148,98,0,.3);background:var(--amber-soft)}
.ts{font-family:var(--mono);font-size:11px;color:var(--accent-ink);background:var(--accent-soft);border-radius:6px;padding:0 6px;line-height:1.8;white-space:nowrap}
.lec{display:flex;gap:12px;background:var(--card);border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:var(--r);padding:14px 18px 14px 14px;box-shadow:var(--shadow)}
.lec-tag{flex:none;font-family:var(--mono);font-size:10.5px;font-weight:700;color:#fff;background:var(--accent);border-radius:6px;padding:1px 6px;height:20px;line-height:18px;margin-top:2px;letter-spacing:.04em}
.lec-blocks{margin-top:8px;display:flex;flex-direction:column;gap:6px}
.lec-b{border:1px solid var(--line);border-radius:10px;background:var(--card2)}
.lec-b>summary{cursor:pointer;padding:8px 30px 8px 12px;font-size:14px;font-weight:600;color:var(--ink);list-style:none;position:relative}
.lec-b>summary::-webkit-details-marker{display:none}
.lec-b>summary::after{content:"▾";position:absolute;right:12px;top:9px;font-size:11px;color:var(--muted);transition:transform .15s}
.lec-b[open]>summary::after{transform:rotate(180deg)}
.lec-bd{padding:0 12px 12px;font-size:14.5px;line-height:1.8;color:var(--ink2)}
.lec-bd b,.lec-bd strong{color:var(--ink)}
.lec-bd .txt{margin:0}
.lec-bd .txt+.txt{margin-top:4px}
.lec-bd .rows{margin-top:4px;display:flex;flex-direction:column;gap:2px}
.lec-bd .rows li{position:relative;padding-left:13px}
.lec-bd .rows li::before{content:"";position:absolute;left:2px;top:11px;width:4px;height:4px;border-radius:50%;background:var(--muted)}
.lec-bd .note{margin-top:8px;font-size:12.5px;line-height:1.65;color:var(--red);background:var(--red-soft);border-left:3px solid var(--red);padding:5px 9px;border-radius:0 5px 5px 0}
.lec-bd table{width:100%;border-collapse:collapse;font-size:13.5px;margin:6px 0}
.lec-bd th,.lec-bd td{border:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
.lec-bd th{background:var(--card);font-weight:600;color:var(--ink)}
.lec-bd img{max-width:100%;height:auto;border-radius:8px}
.ewrap,.wbwrap{display:none;position:fixed;inset:0;z-index:60;background:var(--bg);overflow:hidden}
body.mode-exam .ewrap,body.mode-wrong .wbwrap{display:block}
body.mode-exam .topbar,body.mode-exam .layout,body.mode-wrong .topbar,body.mode-wrong .layout{display:none}
.exam-intro{flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:10px;padding:8px 4px}
.exam-intro h2{font-size:24px;font-weight:800;letter-spacing:-.01em}
.exam-meta{font-family:var(--mono);font-size:12.5px;color:var(--ink2)}
.exam-note{font-size:14px;color:var(--ink2);line-height:1.7;max-width:520px}
.exam-intro .q-submit{max-width:320px}
.esel{margin-bottom:2px}
.exam-body{flex:1;min-height:0;display:flex;flex-direction:column}
.esheet{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px;max-height:84px;overflow:auto;flex:none}
.esheet button{width:30px;height:30px;border-radius:8px;border:1px solid var(--line2);background:var(--card);font-family:var(--mono);font-size:12px;color:var(--ink2)}
.esheet button.ans{background:var(--accent-soft);border-color:var(--accent);color:var(--accent-ink)}
.esheet button.on{box-shadow:inset 0 0 0 2px var(--ink)}
.e-nav{display:flex;gap:8px;margin-top:14px}
.e-nav button{flex:1;height:42px;border-radius:10px;border:1px solid var(--line2);background:var(--card);font-size:14px;color:var(--ink2);font-weight:600}
.e-nav button:disabled{opacity:.4}
.e-nav #eSubmit{flex:1.4;background:var(--ink);color:#fff;border-color:var(--ink)}
.exam-result{flex:1;min-height:0;display:flex;flex-direction:column;gap:10px}
.er-head{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;flex:none}
.er-score{font-size:30px;font-weight:800;letter-spacing:-.01em}
.er-score small{font-size:14px;font-weight:500;color:var(--muted);margin-left:4px}
.er-meta{font-family:var(--mono);font-size:12.5px;color:var(--ink2)}
.er-list{flex:1;min-height:0;overflow:auto;display:flex;flex-direction:column;gap:8px;padding-right:2px}
.er-item{flex:none;border:1px solid var(--line);border-radius:11px;background:var(--card);padding:9px 12px}
.er-item>summary{display:flex;align-items:center;gap:8px;cursor:pointer;list-style:none;font-size:14px}
.er-item>summary::-webkit-details-marker{display:none}
.er-badge{font-family:var(--mono);font-size:11px;font-weight:700;border-radius:6px;padding:1px 7px;flex:none}
.er-ok{background:var(--green-soft);color:var(--green)}
.er-no{background:var(--red-soft);color:var(--red)}
.er-na{background:var(--card2);color:var(--muted);border:1px solid var(--line)}
.er-kp{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.er-ans{font-family:var(--mono);font-size:11.5px;color:var(--muted);flex:none}
.er-bd{padding-top:8px;border-top:1px dashed var(--line2);margin-top:8px}
.er-actions{display:flex;gap:8px;flex-wrap:wrap;flex:none}
.er-actions button{height:40px;padding:0 14px;border-radius:10px;border:1px solid var(--line2);background:var(--card);font-size:13.5px;color:var(--ink2)}
.er-actions button.go{background:var(--ink);color:#fff;border-color:var(--ink)}
.qscore.low{color:var(--red)}
.wb-actions{display:flex;gap:8px;margin:2px 0 10px;flex-wrap:wrap;flex:none}
.wb-actions button{height:36px;padding:0 14px;border-radius:9px;border:1px solid var(--line2);background:var(--card);font-size:13px;color:var(--ink2)}
.wb-actions button.go{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
.wb-actions button:disabled{opacity:.45}
.wb-list{flex:1;min-height:0;overflow:auto;display:flex;flex-direction:column;gap:8px;padding-right:2px}
.wb-item{flex:none;border:1px solid var(--line);border-radius:11px;background:var(--card);padding:9px 12px}
.wb-item>summary{display:flex;align-items:center;gap:8px;cursor:pointer;list-style:none;font-size:14px}
.wb-item>summary::-webkit-details-marker{display:none}
.wb-src{font-family:var(--mono);font-size:11px;color:var(--accent-ink);background:var(--accent-soft);border-radius:6px;padding:0 6px;flex:none}
.wb-kp{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:600}
.wb-meta{font-family:var(--mono);font-size:11px;color:var(--muted);flex:none}
.wb-bd{padding-top:8px;margin-top:8px;border-top:1px dashed var(--line2)}
.wb-bd .qstem{font-size:14.5px}
.wb-bd .qwhy{margin-top:8px}
.wb-line{font-size:13.5px;color:var(--ink2);margin-top:6px}
.wb-line b{font-family:var(--mono);font-size:11px;color:var(--muted);font-weight:400;margin-right:4px}
.wrong-an{color:var(--red);font-family:var(--mono)}
.right-an{color:var(--green);font-family:var(--mono)}
.wb-opts{display:flex;flex-direction:column;gap:3px;margin:8px 0;font-size:13px;color:var(--ink2)}
.wb-opt{display:flex;gap:6px}
.wb-opt i{font-style:normal;font-family:var(--mono);font-size:11px;color:var(--muted);flex:none;padding-top:2px}
.wb-opt.right{color:var(--green);font-weight:600}
.wb-item-act{margin-top:10px}
.wb-item-act button{height:34px;padding:0 12px;border-radius:8px;border:1px solid var(--line2);background:var(--card2);font-size:12.5px;color:var(--ink2)}
@media (max-width:600px){
  .seg button{padding:5px 8px;font-size:12.5px}
  .ewrap .flash-top,.wbwrap .flash-top{font-size:11px;gap:6px}
  .ewrap .flash-top #eTitle{display:none}
  .ewrap .flash-top button,.wbwrap .flash-top button{height:28px;padding:0 8px;font-size:12px}
  .wbwrap .flash-top{flex-wrap:wrap}
  .er-score{font-size:24px}
  .exam-intro h2{font-size:20px}
  .lec{padding:12px 12px 12px 11px;gap:9px}
}
@media (max-height:520px){
  .exam-intro h2{font-size:19px}
  .esheet{max-height:36px}
  .er-score{font-size:22px}
}
/* ===== v3.1 增补：首次上手引导 / 进度导出导入（2026-12-25） ===== */
.guide{margin-top:16px;border:1px solid var(--line);border-radius:var(--r);background:var(--card);box-shadow:var(--shadow);padding:14px 16px}
.guide-hd{display:flex;align-items:center;gap:8px}
.guide-hd b{font-size:15px;flex:1}
.guide-x{border:0;background:transparent;color:var(--muted);font-size:14px;line-height:1;padding:4px 7px;border-radius:6px}
.guide-x:hover{background:var(--card2);color:var(--ink)}
.guide-steps{list-style:none;margin:8px 0 0;padding:0;display:flex;flex-direction:column;gap:8px}
.guide-steps li{display:flex;gap:10px;align-items:flex-start}
.g-n{flex:none;width:22px;height:22px;border-radius:50%;background:var(--accent-soft);color:var(--accent-ink);font-family:var(--mono);font-size:12px;font-weight:700;display:grid;place-items:center;margin-top:2px}
.g-tx{flex:1;min-width:0;font-size:13.5px;line-height:1.7;color:var(--ink2)}
.g-tx b{color:var(--ink);font-weight:600}
.g-btn{flex:none;height:32px;padding:0 13px;border-radius:8px;border:1px solid var(--accent);background:var(--accent);color:#fff;font-size:12.5px;font-weight:600;white-space:nowrap}
.g-btn:hover{filter:brightness(1.05)}
.guide-tip{margin-top:9px;padding-top:8px;border-top:1px dashed var(--line2);font-size:12px;color:var(--muted);line-height:1.65}
.g-io{display:inline-flex;gap:6px;margin-left:6px;flex-wrap:wrap;vertical-align:middle}
.g-io button{height:27px;padding:0 9px;border-radius:7px;border:1px solid var(--line2);background:var(--card2);font-size:12px;color:var(--ink2)}
.side-io{display:flex;gap:6px;margin-top:8px}
.side-io button{flex:1;height:30px;border-radius:var(--r-s);border:1px solid var(--line2);background:transparent;color:var(--ink2);font-size:12px}
.side-io button:hover{background:var(--card2);color:var(--ink)}
.site-foot{margin-top:30px;padding:14px 4px 0;border-top:1px dashed var(--line2);font-size:12px;color:var(--muted);line-height:1.9;display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center}
.site-foot .sf-tx{flex:1 1 260px;min-width:0}
.site-foot button{height:28px;padding:0 10px;border-radius:7px;border:1px solid var(--line2);background:var(--card);font-size:12px;color:var(--ink2)}
.site-foot button:hover{background:var(--card2);color:var(--ink)}
@media (max-width:600px){
  .guide{padding:12px 12px}
  .guide-steps li{flex-wrap:wrap}
  .g-btn{margin-left:32px}
  .g-io{margin-left:0}
  .site-foot{padding-top:12px}
}
@media print{ .guide,.site-foot,.side-io{display:none!important} }
/* ===== v3.2 增补：站点身份 / 分享弹窗（2026-12-25） ===== */
.sf-about{flex:1 1 100%;font-size:12px;color:var(--muted);line-height:1.8}
.sf-about a{color:var(--accent-ink);text-decoration:underline;text-underline-offset:2px}
.sf-about .sep{margin:0 7px;color:var(--line2)}
.share-mask{position:fixed;inset:0;z-index:80;background:rgba(31,27,22,.46);display:grid;place-items:center;padding:16px}
.share-mask[hidden]{display:none}
.share-box{width:min(380px,100%);max-height:calc(100vh - 32px);overflow:auto;border:1px solid var(--line);border-radius:14px;background:var(--card);box-shadow:0 18px 48px rgba(31,27,22,.22);padding:18px 18px 16px}
.share-hd{display:flex;align-items:center;gap:8px}
.share-hd b{font-size:16px;flex:1}
.share-qr{display:grid;place-items:center;margin:14px auto 8px;width:216px;height:216px;padding:10px;border:1px solid var(--line2);border-radius:10px;background:#fff}
.share-qr svg{width:100%;height:100%;display:block}
.share-qr .qr-none{font-size:12px;color:var(--muted);text-align:center;line-height:1.7;padding:0 8px}
.share-tip{text-align:center;font-size:12px;color:var(--muted);margin:0 0 12px}
.share-row{display:flex;gap:6px;align-items:center}
.share-row input{flex:1;min-width:0;height:34px;padding:0 9px;border:1px solid var(--line2);border-radius:8px;background:var(--card2);color:var(--ink2);font-size:12px;font-family:var(--mono)}
.share-btns{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap}
.share-btns button{flex:1 1 100px;height:36px;border-radius:8px;border:1px solid var(--line2);background:var(--card2);color:var(--ink);font-size:13px;font-weight:600}
.share-btns button.primary{border-color:var(--accent);background:var(--accent);color:#fff}
.share-btns button:hover{filter:brightness(1.04)}
@media print{ .share-mask{display:none!important} }

/* v3.3 今日任务 / 待核对 / 只看高频 */
.today{margin-top:14px;border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:12px;background:var(--card);box-shadow:var(--shadow);padding:12px 14px 13px}
.today-hd{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.today-hd b{font-size:15px}
.today-dday{font-size:11.5px;font-weight:600;color:var(--accent-ink);background:var(--accent-soft,rgba(178,102,54,.1));border-radius:999px;padding:2px 9px}
.today-sub{margin:5px 0 8px;font-size:12px;color:var(--muted);line-height:1.6}
.today-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px}
.today-chips button{max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;border:1px solid var(--line2);background:var(--card2);color:var(--ink2);border-radius:8px;padding:4px 9px;font-size:12.5px;text-align:left}
.today-chips button:hover{border-color:var(--accent)}
.today-chips button .tn{font-family:var(--mono);font-size:11px;color:var(--accent-ink);margin-right:4px}
.today-btns{display:flex;gap:8px;flex-wrap:wrap}
.today-btns button{height:34px;padding:0 12px;border-radius:8px;border:1px solid var(--line2);background:var(--card2);color:var(--ink);font-size:12.5px;font-weight:600}
.today-btns button.primary{background:var(--accent);border-color:var(--accent);color:#fff}
.today-done{font-size:12.5px;color:var(--muted);margin:2px 0 8px}
.pend-bar{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:10px 0 0;padding:8px 11px;border-radius:9px;border:1px dashed #c8923a;background:rgba(200,146,58,.08);font-size:12px;color:var(--ink2);line-height:1.5}
.pend-bar[hidden]{display:none}
.pend-bar span{flex:1;min-width:180px}
.pend-bar button{flex:none;height:28px;padding:0 10px;border-radius:7px;border:1px solid #c8923a;background:var(--card);color:#8a5a12;font-size:12px;font-weight:600}
.filters{flex-wrap:wrap}
.chk.star{color:var(--ink2)}
.chk.pend{color:#8a5a12}
.chk.pend input:disabled{cursor:not-allowed}
article.t-jump{border-color:var(--accent);box-shadow:0 0 0 3px rgba(178,102,54,.2)}
@media print{ .today,.pend-bar{display:none!important} }
"""

# ===== v3.2：零依赖 QR 编码器（byte mode / ECC M / v1–v10）=====
# 与 qrcode PyPI 包在 byte 模式下逐位一致（8/8 样例核对，见 10_站点身份与分享_v32.md）
QR_RS_M = {
    1: [(1, 26, 16)], 2: [(1, 44, 28)], 3: [(1, 70, 44)], 4: [(2, 50, 32)],
    5: [(2, 67, 43)], 6: [(4, 43, 27)], 7: [(4, 49, 31)], 8: [(2, 60, 38), (2, 61, 39)],
    9: [(3, 58, 36), (2, 59, 37)], 10: [(4, 69, 43), (1, 70, 44)],
}
QR_ALIGN = {
    1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30],
    6: [6, 34], 7: [6, 22, 38], 8: [6, 24, 42], 9: [6, 26, 46], 10: [6, 28, 50],
}
_QR_EXP = [0] * 512
_QR_LOG = [0] * 256
_x = 1
for _i in range(255):
    _QR_EXP[_i] = _x
    _QR_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _QR_EXP[_i] = _QR_EXP[_i - 255]


def _qr_mul(a, b):
    return 0 if (a == 0 or b == 0) else _QR_EXP[_QR_LOG[a] + _QR_LOG[b]]


def _qr_rs_ecc(data, n):
    g = [1]
    for i in range(n):
        ng = [0] * (len(g) + 1)
        for j, c in enumerate(g):
            ng[j] ^= c
            ng[j + 1] ^= _qr_mul(c, _QR_EXP[i])
        g = ng
    rem = list(data) + [0] * n
    for i in range(len(data)):
        f = rem[i]
        if f:
            for j in range(1, len(g)):
                rem[i + j] ^= _qr_mul(g[j], f)
    return rem[len(data):]


def qr_matrix(text):
    """返回 (n, rows)；n=边长，rows[y][x]∈{0,1}。仅 byte 模式、ECC M。"""
    raw = text.encode("utf-8")
    v = None
    for cand in range(1, 11):
        cbits = 8 if cand <= 9 else 16
        need = 4 + cbits + 8 * len(raw)
        cap = sum(cnt * dat for cnt, tot, dat in QR_RS_M[cand]) * 8
        if need <= cap:
            v = cand
            break
    if v is None:
        raise ValueError("QR too long for v1-10/M: %d bytes" % len(raw))
    dcw = sum(cnt * dat for cnt, tot, dat in QR_RS_M[v])
    cbits = 8 if v <= 9 else 16
    bits = []

    def put(val, n):
        for i in range(n - 1, -1, -1):
            bits.append((val >> i) & 1)

    put(0b0100, 4)
    put(len(raw), cbits)
    for b in raw:
        put(b, 8)
    for _ in range(4):
        bits.append(0)
    while len(bits) % 8:
        bits.append(0)
    data = [int("".join(str(b) for b in bits[i:i + 8]), 2) for i in range(0, len(bits), 8)]
    pad = [0xEC, 0x11]
    k = 0
    while len(data) < dcw:
        data.append(pad[k % 2])
        k += 1
    blocks, ecs, pos = [], [], 0
    for cnt, tot, dat in QR_RS_M[v]:
        for _ in range(cnt):
            blk = data[pos:pos + dat]
            pos += dat
            blocks.append(blk)
            ecs.append(_qr_rs_ecc(blk, tot - dat))
    stream = []
    for i in range(max(len(b) for b in blocks)):
        for b in blocks:
            if i < len(b):
                stream.append(b[i])
    for i in range(len(ecs[0])):
        for e in ecs:
            stream.append(e[i])
    n = 17 + 4 * v
    M = [[0] * n for _ in range(n)]
    F = [[False] * n for _ in range(n)]

    def setf(x, y, val):
        if 0 <= x < n and 0 <= y < n:
            M[y][x] = 1 if val else 0
            F[y][x] = True

    for i in range(n):
        setf(6, i, i % 2 == 0)
        setf(i, 6, i % 2 == 0)
    for cx, cy in ((3, 3), (n - 4, 3), (3, n - 4)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                d = max(abs(dx), abs(dy))
                setf(cx + dx, cy + dy, d != 2 and d != 4)
    ap, last = QR_ALIGN[v], len(QR_ALIGN[v]) - 1
    for i, ay in enumerate(ap):
        for j, ax in enumerate(ap):
            if (i == 0 and j == 0) or (i == 0 and j == last) or (i == last and j == 0):
                continue
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    setf(ax + dx, ay + dy, max(abs(dx), abs(dy)) != 1)
    for i in range(9):
        if i != 6:
            setf(8, i, 0)
            setf(i, 8, 0)
    for i in range(8):
        setf(n - 1 - i, 8, 0)
    for i in range(7):
        setf(8, n - 1 - i, 0)
    setf(8, n - 8, 1)
    if v >= 7:
        rem = v
        for _ in range(12):
            rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
        vb = (v << 12) | rem
        for i in range(18):
            bit = (vb >> i) & 1
            a, b = n - 11 + i % 3, i // 3
            setf(a, b, bit)
            setf(b, a, bit)
    bit_i, total_bits = 0, len(stream) * 8
    right = n - 1
    while right > 0:
        cur = right - 1 if right <= 6 else right  # skip timing column 6 without shifting stride
        for vert in range(n):
            for j in range(2):
                x = cur - j
                upward = ((right + 1) & 2) == 0
                y = (n - 1 - vert) if upward else vert
                if not F[y][x] and bit_i < total_bits:
                    M[y][x] = (stream[bit_i >> 3] >> (7 - (bit_i & 7))) & 1
                    bit_i += 1
        right -= 2
    mask_fn = [
        lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0,
        lambda x, y: x % 3 == 0, lambda x, y: (x + y) % 3 == 0,
        lambda x, y: (x // 3 + y // 2) % 2 == 0, lambda x, y: (x * y) % 2 + (x * y) % 3 == 0,
        lambda x, y: ((x * y) % 2 + (x * y) % 3) % 2 == 0,
        lambda x, y: ((x + y) % 2 + (x * y) % 3) % 2 == 0,
    ]

    def draw_format(mat, mask):
        d = mask  # ECC M = 0
        rem = d
        for _ in range(10):
            rem = (rem << 1) ^ ((rem >> 9) * 0x537)
        fb = ((d << 10) | rem) ^ 0x5412
        for i in range(6):
            mat[i][8] = (fb >> i) & 1
        mat[7][8] = (fb >> 6) & 1
        mat[8][8] = (fb >> 7) & 1
        mat[8][7] = (fb >> 8) & 1
        for i in range(9, 15):
            mat[8][14 - i] = (fb >> i) & 1
        for i in range(8):
            mat[8][n - 1 - i] = (fb >> i) & 1
        for i in range(8, 15):
            mat[n - 15 + i][8] = (fb >> i) & 1
        mat[n - 8][8] = 1

    def penalty(mat):
        p = 0
        for r in range(n):
            run = 1
            for c in range(1, n):
                if mat[r][c] == mat[r][c - 1]:
                    run += 1
                else:
                    if run >= 5:
                        p += run - 2
                    run = 1
            if run >= 5:
                p += run - 2
        for c in range(n):
            run = 1
            for r in range(1, n):
                if mat[r][c] == mat[r - 1][c]:
                    run += 1
                else:
                    if run >= 5:
                        p += run - 2
                    run = 1
            if run >= 5:
                p += run - 2
        for r in range(n - 1):
            for c in range(n - 1):
                v0 = mat[r][c]
                if v0 == mat[r][c + 1] == mat[r + 1][c] == mat[r + 1][c + 1]:
                    p += 3
        pat1 = [1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0]
        pat2 = [0, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1]
        for r in range(n):
            row = mat[r]
            for c in range(n - 10):
                seg = row[c:c + 11]
                if seg == pat1 or seg == pat2:
                    p += 40
        for c in range(n):
            col = [mat[r][c] for r in range(n)]
            for r in range(n - 10):
                seg = col[r:r + 11]
                if seg == pat1 or seg == pat2:
                    p += 40
        dark = sum(sum(row) for row in mat)
        p += int(abs(dark * 100.0 / (n * n) - 50) // 5) * 10
        return p

    best, best_p, best_mat = 0, None, None
    for mk in range(8):
        mat = [row[:] for row in M]
        fn = mask_fn[mk]
        for y in range(n):
            for x in range(n):
                if not F[y][x] and fn(x, y):
                    mat[y][x] ^= 1
        draw_format(mat, mk)
        sc = penalty(mat)
        if best_p is None or sc < best_p:
            best, best_p, best_mat = mk, sc, mat
    return n, best_mat


def qr_svg(text, quiet=4, color="#1f1b16"):
    n, mat = qr_matrix(text)
    size = n + quiet * 2
    parts = []
    for y in range(n):
        row = mat[y]
        x = 0
        while x < n:
            if row[x]:
                x0 = x
                while x < n and row[x]:
                    x += 1
                parts.append("M%d %dh%dv1h-%dz" % (x0 + quiet, y + quiet, x - x0, x - x0))
            else:
                x += 1
    return ('<svg class="qrsvg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
            'shape-rendering="crispEdges" role="img" aria-label="站点二维码"><path d="%s" fill="%s"/></svg>'
            % (size, size, "".join(parts), color))


def qr_rows_str(text):
    """0/1 行串（'/' 分隔），供 canvas 海报绘制。"""
    _, mat = qr_matrix(text)
    return "/".join("".join("1" if v else "0" for v in row) for row in mat)


def safe_url(u):
    """仅放行 http(s) 链接，避免 javascript: 注入。"""
    u = str(u or "").strip()
    return u if u.lower().startswith(("http://", "https://")) else ""


VERIFY = {
    "verified": ("已复算", "答案按独立复算核对过，可计入成绩"),
    "checked": ("已核对", "已对照课件 / 教材原文核对"),
    "pending": ("待核", "尚未核对：教材补全或 AI 整理，使用时自行把关"),
}


def verify_badge(c):
    v = (c.get("verify") or "").strip()
    if v not in VERIFY:
        return ""
    lab, tip = VERIFY[v]
    return f'<span class="card-verify v-{v}" title="{H.escape(tip)}">{lab}</span>'


def norm_quiz(q, ref="", kp="", chap="", score=None, stars=""):
    """把 quiz 字段规范化: opts/ans/why/traps/onote + ref/kp/chap/stars/score。ans 可为 int 或 list。"""
    ans = q.get("ans", 0)
    if not isinstance(ans, (list, tuple)):
        ans = [ans]
    ans = sorted({int(x) for x in ans})
    traps = [int(x) for x in (q.get("traps") or [])]
    onote = {str(int(k)): str(v) for k, v in (q.get("onote") or {}).items()}
    out = {
        "q": q.get("q", ""),
        "opts": [str(x) for x in (q.get("opts") or [])],
        "ans": ans,
        "multi": len(ans) > 1,
        "why": q.get("why", ""),
        "traps": traps,
        "onote": onote,
        "ref": ref,
        "kp": kp,
        "chap": chap,
        "stars": stars,
    }
    if score is not None:
        out["score"] = round(float(score), 2)
    return out


PAGE_JS = r"""
var SUBJECTS = __SUBJECTS__;
var QUIZ = __QUIZ__;
var EXAMS = __EXAMS__;
var SHARE_URL = __SITE_URL__;
var QR_ROWS = __QR_ROWS__;
var SITE_TITLE = __SITE_TITLE__;
var SITE_WORD = __SITE_WORD__;
var SITE_AUTHOR = __SITE_AUTHOR__;
(function(){
  var KEY = 'study-site-srs-v1';
  var AK = 'study-site-active-subject';
  var WKEY = 'study-site-wrong-v1';
  var FKEY = 'study-site-fill-v1';
  var DAY = 86400000;
  var IV = [3 * DAY, 7 * DAY, 15 * DAY, 30 * DAY, 60 * DAY];
  var $ = function(id){ return document.getElementById(id); };
  var seg = Array.prototype.slice.call(document.querySelectorAll('.seg button'));
  var toc = $('toc'), chips = $('chips'), q = $('q'), onlyTodo = $('onlyTodo'), onlyWeak = $('onlyWeak'), onlyStar = $('onlyStar'), onlyPending = $('onlyPending'), resultN = $('resultN'), empty = $('empty');
  var todayPicksCache = [];
  var subjSel = $('subjSel');
  var segQuiz = $('segQuiz'), segExam = $('segExam'), segWrong = $('segWrong');

  var store = {};
  try { store = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch(e){ store = {}; }
  function save(){ try { localStorage.setItem(KEY, JSON.stringify(store)); } catch(e){} }
  function st(){ if (!store[active]) store[active] = {}; return store[active]; }

  var wrongStore = {};
  try { wrongStore = JSON.parse(localStorage.getItem(WKEY) || '{}') || {}; } catch(e){ wrongStore = {}; }
  function saveWrong(){ try { localStorage.setItem(WKEY, JSON.stringify(wrongStore)); } catch(e){} }
  function wcur(){ if (!wrongStore[active]) wrongStore[active] = {}; return wrongStore[active]; }

  var active = '';
  try { active = localStorage.getItem(AK) || ''; } catch(e){}
  if (!SUBJECTS.some(function(s){ return s.id === active; })) active = SUBJECTS[0].id;

  function subjEl(){ return document.querySelector('.subject[data-subject="' + active + '"]'); }
  function subjMeta(){ var r = SUBJECTS.filter(function(x){ return x.id === active; })[0]; return r || SUBJECTS[0]; }
  function ALL(){ return Array.prototype.slice.call(subjEl().querySelectorAll('.pt')); }
  function CHS(){ return Array.prototype.slice.call(subjEl().querySelectorAll('.chapter')); }
  function Q(ref){ return QUIZ[active + '|' + ref] || null; }
  function cardOf(ref){
    if (ref.slice(0, 5) !== 'quiz|') return null;
    var id = ref.slice(5), ps = ALL();
    for (var i = 0; i < ps.length; i++) if (ps[i].dataset.id === id) return ps[i];
    return null;
  }
  function rec(p){ return st()[p.dataset.id] || null; }
  function isDone(p){ var r = rec(p); return !!(r && r.lv > 0); }
  function isWeak(p){ var r = rec(p); return !!(r && r.weak); }
  function markKnown(p){ var r = rec(p) || {}; var lv = Math.min((r.lv || 0) + 1, 5); st()[p.dataset.id] = { lv: lv, due: Date.now() + IV[lv - 1], weak: 0 }; p.classList.add('done'); }
  function markWeak(p){ st()[p.dataset.id] = { lv: 0, due: 0, weak: 1 }; p.classList.remove('done'); }
  function clearRec(p){ delete st()[p.dataset.id]; p.classList.remove('done'); }
  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return c === '&' ? '&amp;' : (c === '<' ? '&lt;' : (c === '>' ? '&gt;' : '&quot;')); }); }
  function fmtNum(x){ x = Number(x) || 0; return String(Math.round(x * 100) / 100); }
  function fmtSec(s){ s = Math.max(0, Math.round(s)); var m = Math.floor(s / 60), r = s % 60; return (m < 10 ? '0' : '') + m + ':' + (r < 10 ? '0' : '') + r; }
  function fmtDate(t){ var d = new Date(t || Date.now()); function p(n){ return (n < 10 ? '0' : '') + n; } return (d.getMonth() + 1) + '-' + d.getDate() + ' ' + p(d.getHours()) + ':' + p(d.getMinutes()); }
  function letters(arr){ return (arr || []).map(function(i){ return String.fromCharCode(65 + i); }).join(' '); }
  function htmlToText(h){ var d = document.createElement('div'); d.innerHTML = h || ''; return (d.textContent || '').replace(/\s+/g, ' ').trim(); }

  var mode = 'read', prevScroll = 0, lstScroll = 0;
  var todayOnly = false, todayIds = null, todayOffset = 0;
  function starN(p){ var m = (p.dataset.stars || '').match(/[☆★]/g); return m ? Math.min(3, m.length) : 0; }
  function jump(y){ try { window.scrollTo({ top: y, left: 0, behavior: 'instant' }); } catch(e){ window.scrollTo(0, y); } }
  function fullMode(x){ return x === 'card' || x === 'quiz' || x === 'exam' || x === 'wrong'; }

  function cardVisible(p){
    var kw = q.value.trim().toLowerCase();
    if (kw && (p.dataset.title + ' ' + p.textContent).toLowerCase().indexOf(kw) === -1) return false;
    var lec = p.classList.contains('lec');
    if (onlyTodo.checked && (lec || isDone(p))) return false;
    if (onlyWeak.checked && (lec || !isWeak(p))) return false;
    if (onlyStar.checked && starN(p) < 2) return false;
    if (onlyPending.checked && p.dataset.verify !== 'pending') return false;
    if (todayOnly && (!todayIds || todayIds.indexOf(p.dataset.id) === -1)) return false;
    return true;
  }
  function computeVisible(){
    var total = 0;
    CHS().forEach(function(ch){
      var shown = 0;
      Array.prototype.slice.call(ch.querySelectorAll('.pt, .lec')).forEach(function(p){
        var ok = cardVisible(p); p.style.display = ok ? '' : 'none'; if (ok) shown++;
      });
      ch.style.display = shown ? '' : 'none'; total += shown;
    });
    return total;
  }
  function renderProgress(){
    var now = Date.now(), done = 0, due = 0, weak = 0, all = ALL();
    all.forEach(function(p){
      var r = rec(p), d = !!(r && r.lv > 0), w = !!(r && r.weak);
      if (d) done++; if (d && r.due && r.due <= now) due++; if (w && !d) weak++;
      p.classList.toggle('done', d);
      p.querySelector('.dot').setAttribute('aria-pressed', d ? 'true' : 'false');
    });
    var total = all.length, pct = total ? Math.round(done / total * 100) : 0;
    $('topDone').textContent = done; $('doneN').textContent = done; $('topAll').textContent = total; $('allN').textContent = total;
    $('ringPct').textContent = pct + '%'; $('ring').style.setProperty('--p', pct);
    $('dueN').textContent = due; $('weakN').textContent = weak;
    CHS().forEach(function(ch){
      var ps = ch.querySelectorAll('.pt'), n = ps.length, dn = ch.querySelectorAll('.pt.done').length;
      ch.querySelector('.ch-prog').textContent = dn + '/' + n;
      ch.querySelector('.ch-bar i').style.width = (n ? Math.round(dn / n * 100) : 0) + '%';
      Array.prototype.forEach.call(document.querySelectorAll('[data-go="' + ch.id + '"]'), function(a){
        var c = a.querySelector('.c'); if (c) c.textContent = dn + '/' + n; a.classList.toggle('full', n && dn === n);
      });
    });
    renderToday();
  }
  function toggle(p){ if (isDone(p)) clearRec(p); else markKnown(p); save(); renderProgress(); applyFilter(); }

  function buildNav(){
    var t = '', c = '';
    CHS().forEach(function(ch){
      var no = ch.dataset.no, title = ch.dataset.title;
      t += '<a href="#' + ch.id + '" data-go="' + ch.id + '"><span class="no">' + no + '</span><span class="nm">' + esc(title) + '</span><span class="c">0/0</span></a>';
      c += '<a href="#' + ch.id + '" data-go="' + ch.id + '">' + esc(title) + '<span class="c">0/0</span></a>';
    });
    toc.innerHTML = t; chips.innerHTML = c;
    if (observer) observer.disconnect();
    if ('IntersectionObserver' in window) {
      observer = new IntersectionObserver(function(entries){
        entries.forEach(function(en){
          if (en.isIntersecting) Array.prototype.forEach.call(toc.querySelectorAll('a'), function(l){ l.classList.toggle('on', l.getAttribute('href') === '#' + en.target.id); });
        });
      }, { rootMargin: '-12% 0px -70% 0px' });
      CHS().forEach(function(ch){ observer.observe(ch); });
    }
  }
  var observer = null;
  function applyFilter(){
    var n = computeVisible();
    document.body.classList.toggle('no-result', n === 0);
    var on = q.value.trim() || onlyTodo.checked || onlyWeak.checked || onlyStar.checked || onlyPending.checked || todayOnly;
    resultN.textContent = on ? ('筛出 ' + n + ' 条') : '';
    return n;
  }
  var fillStore = {};
  try { fillStore = JSON.parse(localStorage.getItem(FKEY) || '{}') || {}; } catch(e){ fillStore = {}; }
  function fkey(p){ return active + '|' + p.dataset.id; }
  function applyFill(p){
    var fb = p.querySelector('.fill-btn'); if (!fb) return;
    var on = !!fillStore[fkey(p)];
    var bd = p.querySelector('.fill-body');
    p.classList.toggle('filled', on);
    fb.setAttribute('aria-expanded', on ? 'true' : 'false');
    fb.textContent = on ? '收起教材补全 ▴' : '按教材补全 ▾';
    if (bd) bd.hidden = !on;
  }
  ALL().forEach(function(p){
    p.querySelector('.dot').addEventListener('click', function(e){ e.stopPropagation(); toggle(p); });
    p.querySelector('.body').addEventListener('click', function(){ if (mode === 'mask') p.classList.toggle('open'); });
    var fb = p.querySelector('.fill-btn');
    if (fb) fb.addEventListener('click', function(e){
      e.stopPropagation();
      var k = fkey(p); if (fillStore[k]) delete fillStore[k]; else fillStore[k] = 1;
      try { localStorage.setItem(FKEY, JSON.stringify(fillStore)); } catch(err){}
      applyFill(p);
    });
    applyFill(p);
  });
  $('resetBtn').addEventListener('click', function(){
    if (!Object.keys(st()).length) return;
    if (!confirm('清空当前学科的所有掌握与待加强记录？')) return;
    store[active] = {}; save(); ALL().forEach(function(p){ p.classList.remove('done', 'open'); }); renderProgress(); applyFilter();
  });
  q.addEventListener('input', applyFilter);
  onlyTodo.addEventListener('change', applyFilter);
  onlyWeak.addEventListener('change', applyFilter);
  onlyStar.addEventListener('change', applyFilter);
  onlyPending.addEventListener('change', applyFilter);

  function setMode(m, arg){
    var leaving = (fullMode(mode) && !fullMode(m));
    if (fullMode(m) && !fullMode(mode)) prevScroll = (mode === 'read' || mode === 'mask') ? (lstScroll || window.scrollY || 0) : (window.scrollY || 0);
    if (mode === 'exam' && m !== 'exam') stopTimer();
    mode = m;
    var scrolled = document.body.classList.contains('scrolled');
    document.body.className = 'mode-' + m + (scrolled ? ' scrolled' : '');
    seg.forEach(function(b){ b.classList.toggle('on', b.dataset.mode === m); });
    if (m !== 'mask') ALL().forEach(function(p){ p.classList.remove('open'); });
    if (m === 'card') { startCards(false, arg || null); return; }
    if (m === 'quiz') { startQuiz(false, arg || null); return; }
    if (m === 'exam') { openExam(); return; }
    if (m === 'wrong') { renderWrong(); return; }
    if (leaving) { var y = prevScroll; requestAnimationFrame(function(){ jump(y); setTimeout(function(){ jump(y); }, 0); }); }
  }
  seg.forEach(function(b){ b.addEventListener('click', function(){ setMode(b.dataset.mode); }); });

  // ===== 闪卡 =====
  var queue = [], qi = 0, flipped = false, used = { known: 0, hard: 0, again: 0 };
  function shuffled(arr){ var a = arr.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function buildQueue(){
    var now = Date.now(), due = [], weak = [], fresh = [], rest = [];
    ALL().forEach(function(p){
      if (!cardVisible(p)) return;
      var r = rec(p);
      if (r && r.lv > 0) (r.due && r.due <= now ? due : rest).push(p);
      else if (r && r.weak) weak.push(p);
      else fresh.push(p);
    });
    return { q: due.concat(weak, fresh, rest), due: due.length, weak: weak.length, fresh: fresh.length, rest: rest.length };
  }
  function startCards(shuffle, fixedIds){
    var built = buildQueue();
    if (fixedIds && fixedIds.length) {
      var byId = {};
      ALL().forEach(function(p){ byId[p.dataset.id] = p; });
      built.q = fixedIds.map(function(id){ return byId[id]; }).filter(Boolean);
    }
    queue = shuffle ? shuffled(built.q) : built.q;
    qi = 0; used = { known: 0, hard: 0, again: 0 };
    $('fDone').hidden = true; $('fCtl').hidden = true; $('fcard').style.display = '';
    var filtered = q.value.trim() || onlyTodo.checked || onlyWeak.checked || onlyStar.checked || onlyPending.checked || todayOnly;
    $('fQueue').textContent = '队列 ' + queue.length + ' 张：待复习 ' + built.due + ' · 待加强 ' + built.weak + ' · 新卡 ' + built.fresh + (built.rest ? ' · 已掌握未到期 ' + built.rest : '') + (filtered ? ' · 已按筛选' : '');
    $('fQueue').hidden = false;
    if (!queue.length) {
      $('fDone').hidden = false; $('fcard').style.display = 'none'; $('fCtl').hidden = true;
      $('fDoneMsg').textContent = filtered ? '当前筛选下没有卡片，换个关键词或取消筛选。' : '没有可背的卡片。';
      $('fRestart').hidden = true; return;
    }
    $('fRestart').hidden = false; showCard();
  }
  function showCard(){
    if (qi >= queue.length) { finishCards(); return; }
    var p = queue[qi]; flipped = false;
    var fc = $('fcard'); fc.classList.remove('flipped'); fc.scrollTop = 0;
    var chEl = document.getElementById(p.dataset.ch);
    $('fIndex').textContent = (qi + 1) + ' / ' + queue.length;
    $('fChap').textContent = chEl.dataset.no + ' · ' + chEl.dataset.title;
    $('fTag').textContent = '第 ' + (qi + 1) + ' 张 · ' + chEl.dataset.no;
    $('fTitle').textContent = p.dataset.title;
    $('fStars').textContent = p.dataset.stars || '';
    var fbHtml = p.querySelector('.ans').innerHTML;
    var fbody = p.querySelector('.fill-body');
    if (fbody) fbHtml += '<div class="fill-in-flash">' + fbody.innerHTML + '</div>';
    $('fBack').innerHTML = fbHtml;
    $('fCtl').hidden = true;
    $('fMeter').style.width = Math.round(qi / queue.length * 100) + '%';
    try { fc.focus({ preventScroll: true }); } catch(e){}
  }
  function flip(){
    if (!queue.length || qi >= queue.length || flipped) return;
    flipped = true; var fc = $('fcard'); fc.classList.add('flipped'); fc.scrollTop = 0; $('fCtl').hidden = false;
  }
  function finishCards(){
    $('fcard').style.display = 'none'; $('fCtl').hidden = true; $('fDone').hidden = false; $('fMeter').style.width = '100%';
    var done = 0, weak = 0; ALL().forEach(function(p){ var r = rec(p); if (r && r.lv > 0) done++; if (r && r.weak) weak++; });
    $('fDoneMsg').textContent = '本轮：记住了 ' + used.known + ' · 模糊 ' + used.hard + ' · 没记住 ' + used.again + '。目前已掌握 ' + done + ' / ' + ALL().length + '，待加强 ' + weak + ' 张。';
  }
  function next(){ qi++; showCard(); }
  $('fcard').addEventListener('click', flip);
  $('fcard').addEventListener('keydown', function(e){ if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); flip(); } });
  $('fKnown').addEventListener('click', function(){ var p = queue[qi]; markKnown(p); used.known++; save(); renderProgress(); next(); });
  $('fHard').addEventListener('click', function(){ var p = queue[qi]; markWeak(p); used.hard++; save(); renderProgress(); next(); });
  $('fAgain').addEventListener('click', function(){ var p = queue[qi]; markWeak(p); used.again++; queue.push(p); save(); renderProgress(); next(); });
  $('fExit').addEventListener('click', function(){ setMode('read'); });
  $('fAll').addEventListener('click', function(){ setMode('read'); });
  $('fRestart').addEventListener('click', function(){ startCards(false); });
  $('fShuffle').addEventListener('click', function(){ startCards(true); });
  document.addEventListener('keydown', function(e){
    if (mode !== 'card' || !queue.length || qi >= queue.length) return;
    if (document.activeElement && document.activeElement.tagName === 'INPUT') return;
    if (e.key === 'Escape') { setMode('read'); return; }
    if (e.key === ' ') { e.preventDefault(); if (!flipped) flip(); return; }
    if (!flipped) return;
    if (e.key === '1') $('fAgain').click(); else if (e.key === '2') $('fHard').click(); else if (e.key === '3') $('fKnown').click();
  });

  // ===== 练题 / 错题重做（v3 起用 ref 队列：quiz|<cardId> 或 exam|<examId>|<qid>）=====
  var qQueue = [], qq = 0, qJudged = false, qSel = [], qRight = 0, qWrong = 0, qRedo = false;
  function buildQuizQueue(){
    var now = Date.now(), due = [], weak = [], fresh = [], rest = [];
    ALL().forEach(function(p){
      if (p.dataset.quiz !== '1' || !cardVisible(p)) return;
      var ref = 'quiz|' + p.dataset.id;
      if (!Q(ref)) return;
      var r = rec(p);
      if (r && r.lv > 0) (r.due && r.due <= now ? due : rest).push(ref);
      else if (r && r.weak) weak.push(ref);
      else fresh.push(ref);
    });
    return { q: due.concat(weak, fresh, rest), due: due.length, weak: weak.length, fresh: fresh.length, rest: rest.length };
  }
  function startQuiz(shuffleFlag, refs){
    qRedo = !!refs;
    var filtered = q.value.trim() || onlyTodo.checked || onlyWeak.checked;
    if (refs) {
      qQueue = shuffleFlag ? shuffled(refs) : refs.slice();
      $('qQueue').textContent = '错题重做 ' + qQueue.length + ' 题：答对就移出错题本';
    } else {
      var built = buildQuizQueue();
      qQueue = shuffleFlag ? shuffled(built.q) : built.q;
      $('qQueue').textContent = '题库 ' + qQueue.length + ' 题：待复习 ' + built.due + ' · 待加强 ' + built.weak + ' · 新题 ' + built.fresh + (built.rest ? ' · 已掌握未到期 ' + built.rest : '') + (filtered ? ' · 已按筛选' : '');
    }
    qq = 0; qRight = 0; qWrong = 0; qJudged = false;
    $('qDone').hidden = true; $('qCtl').hidden = true; $('qcard').style.display = '';
    $('qQueue').hidden = false;
    $('qScore').textContent = '对 0 · 错 0';
    if (!qQueue.length) {
      $('qDone').hidden = false; $('qcard').style.display = 'none'; $('qCtl').hidden = true;
      $('qDoneMsg').textContent = qRedo ? '错题本里没有可重做的题。' : (filtered ? '当前筛选下没有题。换个关键词或取消筛选。' : '这个学科还没有录入题目（在 content.json 的卡片里加 quiz 字段即可）。');
      $('qRestart').hidden = true; return;
    }
    $('qRestart').hidden = false; showQuiz();
  }
  function showQuiz(){
    if (qq >= qQueue.length) { finishQuiz(); return; }
    var ref = qQueue[qq], qz = Q(ref);
    if (!qz || !qz.opts || !qz.opts.length) { qq++; showQuiz(); return; }
    qJudged = false; qSel = [];
    $('qIndex').textContent = (qq + 1) + ' / ' + qQueue.length;
    $('qChap').textContent = qz.chap || '';
    $('qTag').textContent = (qRedo ? '错题重做 · ' : '') + '第 ' + (qq + 1) + ' 题' + (qz.multi ? ' · 多选' : '');
    $('qKp').textContent = '考点：' + (qz.kp || '') + (qz.stars ? ' ' + qz.stars : '');
    $('qStem').innerHTML = qz.q;
    var oh = '';
    qz.opts.forEach(function(o, i){
      oh += '<button type="button" class="q-opt" data-i="' + i + '"><i>' + String.fromCharCode(65 + i) + '</i><span>' + o + '</span></button>';
    });
    $('qOpts').innerHTML = oh;
    $('qRes').hidden = true; $('qWhy').innerHTML = ''; $('qVerdict').textContent = '';
    $('qSubmit').hidden = !qz.multi;
    $('qCtl').hidden = true;
    $('qMeter').style.width = Math.round(qq / qQueue.length * 100) + '%';
    $('qcard').scrollTop = 0;
    $('qScore').textContent = '对 ' + qRight + ' · 错 ' + qWrong;
  }
  function judgeQuiz(){
    if (qJudged) return;
    var ref = qQueue[qq], qz = Q(ref);
    if (!qz) return;
    qJudged = true;
    var ok = qSel.length === qz.ans.length && qSel.every(function(x){ return qz.ans.indexOf(x) >= 0; });
    Array.prototype.forEach.call($('qOpts').children, function(b, i){
      b.disabled = true;
      if (qz.ans.indexOf(i) >= 0) b.classList.add('right');
      else if (qSel.indexOf(i) >= 0) b.classList.add('wrong');
      b.classList.remove('sel');
      if (qz.onote && qz.onote[String(i)]) {
        var em = document.createElement('em'); em.className = 'q-onote';
        em.textContent = (qz.traps.indexOf(i) >= 0 ? '⚠ 陷阱：' : '') + qz.onote[String(i)];
        b.appendChild(em);
      }
    });
    var p = cardOf(ref);
    if (ok) {
      qRight++;
      if (p) markKnown(p);
      dropWrong(ref);
    } else {
      qWrong++;
      if (p) markWeak(p);
      addWrong(ref, qSel);
      qQueue.push(ref);
    }
    save(); renderProgress(); applyFilter();
    $('qVerdict').textContent = ok ? '✓ 答对了' : '✗ 答错了 · 已排到本轮最后，再做一次';
    $('qVerdict').className = 'q-verdict ' + (ok ? 'ok' : 'no');
    $('qWhy').innerHTML = '<h4>解析</h4>' + (qz.why || '');
    $('qRes').hidden = false; $('qSubmit').hidden = true; $('qCtl').hidden = false;
    $('qScore').textContent = '对 ' + qRight + ' · 错 ' + qWrong;
    try { $('qcard').scrollTop = Math.max(0, $('qRes').offsetTop - 12); } catch(e){}
  }
  function finishQuiz(){
    $('qcard').style.display = 'none'; $('qCtl').hidden = true; $('qDone').hidden = false; $('qMeter').style.width = '100%';
    var done = 0, weak = 0; ALL().forEach(function(p){ var r = rec(p); if (r && r.lv > 0) done++; if (r && r.weak) weak++; });
    $('qDoneMsg').textContent = '本轮：答对 ' + qRight + ' · 答错 ' + qWrong + '。' + (qRedo ? '错题本还剩 ' + wrongCount() + ' 题。' : '目前已掌握 ' + done + ' / ' + ALL().length + '，待加强 ' + weak + ' 张。');
  }
  $('qOpts').addEventListener('click', function(e){
    var b = e.target.closest ? e.target.closest('.q-opt') : null;
    if (!b || qJudged || b.disabled) return;
    var i = +b.dataset.i; var ref = qQueue[qq]; var qz = Q(ref);
    if (!qz) return;
    if (qz.multi) {
      var ix = qSel.indexOf(i);
      if (ix >= 0) { qSel.splice(ix, 1); b.classList.remove('sel'); } else { qSel.push(i); b.classList.add('sel'); }
      return;
    }
    qSel = [i]; b.classList.add('sel'); judgeQuiz();
  });
  $('qSubmit').addEventListener('click', function(){ if (!qSel.length) return; judgeQuiz(); });
  $('qNext').addEventListener('click', function(){ qq++; showQuiz(); });
  $('qExit').addEventListener('click', function(){ setMode('read'); });
  $('qAll').addEventListener('click', function(){ setMode('read'); });
  $('qRestart').addEventListener('click', function(){ startQuiz(false); });
  $('qShuffle').addEventListener('click', function(){ startQuiz(true); });
  document.addEventListener('keydown', function(e){
    if (mode !== 'quiz') return;
    if (document.activeElement && document.activeElement.tagName === 'INPUT') return;
    if (e.key === 'Escape') { setMode('read'); return; }
    if (!qQueue.length || qq >= qQueue.length) return;
    if (e.key === 'Enter') {
      e.preventDefault();
      if (qJudged) { $('qNext').click(); }
      else if (qSel.length && !$('qSubmit').hidden) { judgeQuiz(); }
      return;
    }
    if (qJudged) return;
    var n = e.key.toUpperCase();
    var idx = -1;
    if (n >= 'A' && n <= 'Z') idx = n.charCodeAt(0) - 65;
    else if (e.key >= '1' && e.key <= '9') idx = (+e.key) - 1;
    if (idx >= 0 && idx < $('qOpts').children.length) { $('qOpts').children[idx].click(); }
  });

  // ===== 整卷模考（v3）=====
  var ePick = 0, eExam = null, eRefs = [], eSel = [], eCur = 0, eTimer = null, eStartAt = 0, eLimited = false, eSubmitted = false;
  function examList(){ return EXAMS[active] || []; }
  function stopTimer(){ if (eTimer) { clearInterval(eTimer); eTimer = null; } }
  function openExam(){
    var list = examList();
    if (!list.length) { setMode('read'); return; }
    if (ePick >= list.length) ePick = 0;
    eExam = list[ePick];
    eRefs = eExam.refs.slice();
    eSel = eRefs.map(function(){ return []; });
    eCur = 0; eSubmitted = false;
    stopTimer();
    $('eIntro').hidden = false; $('eBody').hidden = true; $('eResult').hidden = true;
    $('eMeter').style.width = '0%';
    $('eClock').textContent = eExam.duration > 0 ? '限时 ' + eExam.duration + ' 分钟' : '不限时';
    $('eClock').classList.remove('low');
    $('eIndex').textContent = '模考';
    $('eTitle').textContent = eExam.title;
    $('eIntroTitle').textContent = eExam.title;
    $('eIntroMeta').textContent = eExam.count + ' 题 · 满分 ' + fmtNum(eExam.total) + (eExam.duration > 0 ? ' · ' + eExam.duration + ' 分钟' : ' · 不限时');
    $('eIntroNote').textContent = eExam.note || '交卷后自动判分并给出每题解析；答错与未答的题会收进错题本。';
    if (list.length > 1) {
      $('eSelWrap').hidden = false;
      var h = '';
      list.forEach(function(ex, i){ h += '<option value="' + i + '"' + (i === ePick ? ' selected' : '') + '>' + esc(ex.title) + '</option>'; });
      $('eSel').innerHTML = h;
    } else {
      $('eSelWrap').hidden = true;
    }
  }
  function startExam(){
    eSel = eRefs.map(function(){ return []; });
    eCur = 0; eSubmitted = false;
    eLimited = eExam.duration > 0;
    eStartAt = Date.now();
    $('eIntro').hidden = true; $('eResult').hidden = true; $('eBody').hidden = false;
    buildSheet(); showExamQ();
    stopTimer(); eTimer = setInterval(tickExam, 500);
    tickExam();
  }
  function tickExam(){
    var sec = Math.floor((Date.now() - eStartAt) / 1000);
    if (eLimited) {
      var left = eExam.duration * 60 - sec;
      $('eClock').textContent = '剩余 ' + fmtSec(left);
      $('eClock').classList.toggle('low', left <= 60);
      if (left <= 0) { stopTimer(); submitExam(); }
    } else {
      $('eClock').textContent = '用时 ' + fmtSec(sec);
    }
  }
  function buildSheet(){
    var h = '';
    eRefs.forEach(function(ref, i){ h += '<button type="button" data-i="' + i + '">' + (i + 1) + '</button>'; });
    $('eSheet').innerHTML = h;
  }
  function refreshSheet(){
    Array.prototype.forEach.call($('eSheet').children, function(b, i){
      b.classList.toggle('on', i === eCur);
      b.classList.toggle('ans', !!(eSel[i] && eSel[i].length));
    });
    var un = 0; eSel.forEach(function(a){ if (!a.length) un++; });
    $('eSubmit').textContent = un ? '交卷（未答 ' + un + '）' : '交卷';
  }
  function showExamQ(){
    var ref = eRefs[eCur], qz = Q(ref);
    if (!qz) { eCur++; if (eCur < eRefs.length) showExamQ(); return; }
    $('eIndex').textContent = (eCur + 1) + ' / ' + eRefs.length;
    $('eTag').textContent = '第 ' + (eCur + 1) + ' 题' + (qz.multi ? ' · 多选' : ' · 单选');
    $('eKp').textContent = '考点：' + (qz.kp || '') + ' · ' + fmtNum(qz.score || 1) + ' 分';
    $('eStem').innerHTML = qz.q;
    var oh = '', sel = eSel[eCur] || [];
    qz.opts.forEach(function(o, i){
      oh += '<button type="button" class="q-opt' + (sel.indexOf(i) >= 0 ? ' sel' : '') + '" data-i="' + i + '"><i>' + String.fromCharCode(65 + i) + '</i><span>' + o + '</span></button>';
    });
    $('eOpts').innerHTML = oh;
    $('eCard').scrollTop = 0;
    $('ePrev').disabled = eCur === 0;
    $('eNext').disabled = eCur === eRefs.length - 1;
    $('eMeter').style.width = Math.round(eCur / eRefs.length * 100) + '%';
    refreshSheet();
  }
  function examOK(arr, qz){
    var sel = (arr || []).slice().sort(function(a, b){ return a - b; });
    return sel.length === qz.ans.length && sel.every(function(x){ return qz.ans.indexOf(x) >= 0; });
  }
  function submitExam(){
    if (eSubmitted) return;
    eSubmitted = true; stopTimer();
    var sec = Math.floor((Date.now() - eStartAt) / 1000);
    var got = 0, total = 0, nOk = 0, nNo = 0, nNa = 0, rows = '';
    eRefs.forEach(function(ref, i){
      var qz = Q(ref), sel = eSel[i] || [];
      total += qz.score || 1;
      var ok = examOK(sel, qz), na = !sel.length;
      if (ok) { got += qz.score || 1; nOk++; dropWrong(ref); }
      else { if (na) nNa++; else nNo++; addWrong(ref, sel); }
      rows += '<details class="er-item" data-i="' + i + '"><summary>' +
        '<span class="er-badge ' + (ok ? 'er-ok' : (na ? 'er-na' : 'er-no')) + '">' + (ok ? '✓ 对' : (na ? '未答' : '✗ 错')) + '</span>' +
        '<span class="er-kp">' + (i + 1) + '. ' + esc(qz.kp || '') + '</span>' +
        '<span class="er-ans">' + (ok ? '得 ' + fmtNum(qz.score) + ' 分' : '0 分') + '</span></summary>' +
        '<div class="er-bd"><div class="qstem">' + qz.q + '</div>' +
        '<div class="wb-opts">' + qz.opts.map(function(o, j){ return '<div class="wb-opt' + (qz.ans.indexOf(j) >= 0 ? ' right' : '') + '"><i>' + String.fromCharCode(65 + j) + '</i><span>' + o + '</span></div>'; }).join('') + '</div>' +
        '<div class="wb-line"><b>你的答案</b> <span class="' + (ok ? 'right-an' : 'wrong-an') + '">' + (na ? '未作答' : letters(sel)) + '</span>　<b>正确答案</b> <span class="right-an">' + letters(qz.ans) + '</span></div>' +
        '<div class="qwhy"><h4>解析</h4>' + (qz.why || '') + '</div></div></details>';
    });
    $('eBody').hidden = true;
    $('eResult').hidden = false;
    $('eMeter').style.width = '100%';
    $('eClock').textContent = '用时 ' + fmtSec(sec);
    $('eClock').classList.remove('low');
    $('eIndex').textContent = '成绩';
    $('erScore').innerHTML = fmtNum(got) + '<small>/ ' + fmtNum(total) + ' 分</small>';
    $('erMeta').textContent = '对 ' + nOk + ' · 错 ' + nNo + ' · 未答 ' + nNa + ' · 用时 ' + fmtSec(sec) + (eLimited ? ' / ' + eExam.duration + ' 分钟' : '');
    $('erList').innerHTML = rows;
    $('erRedoWrong').hidden = (nOk === eRefs.length);
    $('erAgain').hidden = false;
  }
  function abandonExam(){
    if (!eSubmitted && !$('eBody').hidden) {
      var any = eSel.some(function(a){ return a && a.length; });
      if (any && !window.confirm('还没交卷，退出将清空本次作答。确定退出？')) return;
    }
    stopTimer(); setMode('read');
  }
  $('eStart').addEventListener('click', startExam);
  $('eExit').addEventListener('click', abandonExam);
  $('eSel').addEventListener('change', function(){ ePick = +$('eSel').value || 0; openExam(); });
  $('eOpts').addEventListener('click', function(e){
    if (eSubmitted) return;
    var b = e.target.closest ? e.target.closest('.q-opt') : null;
    if (!b) return;
    var i = +b.dataset.i, qz = Q(eRefs[eCur]), sel = eSel[eCur];
    if (!qz) return;
    if (qz.multi) {
      var ix = sel.indexOf(i);
      if (ix >= 0) sel.splice(ix, 1); else sel.push(i);
    } else {
      eSel[eCur] = [i];
    }
    Array.prototype.forEach.call($('eOpts').children, function(x, j){ x.classList.toggle('sel', eSel[eCur].indexOf(j) >= 0); });
    refreshSheet();
  });
  $('eSheet').addEventListener('click', function(e){
    if (eSubmitted) return;
    var b = e.target.closest ? e.target.closest('button') : null;
    if (!b) return;
    eCur = +b.dataset.i; showExamQ();
  });
  $('ePrev').addEventListener('click', function(){ if (eCur > 0) { eCur--; showExamQ(); } });
  $('eNext').addEventListener('click', function(){ if (eCur < eRefs.length - 1) { eCur++; showExamQ(); } });
  $('eSubmit').addEventListener('click', submitExam);
  $('erAgain').addEventListener('click', startExam);
  $('erRedoWrong').addEventListener('click', function(){
    var refs = [];
    eRefs.forEach(function(ref, i){ if (!examOK(eSel[i] || [], Q(ref))) refs.push(ref); });
    if (!refs.length) return;
    setMode('quiz', refs);
  });
  $('erWrong').addEventListener('click', function(){ setMode('wrong'); });
  $('erAll').addEventListener('click', function(){ setMode('read'); });

  // ===== 错题本（v3）=====
  function wrongItems(){
    var w = wcur(), out = [];
    Object.keys(w).forEach(function(ref){
      var qz = Q(ref); if (!qz) return;
      out.push({ ref: ref, rec: w[ref], qz: qz, kind: ref.slice(0, 4) === 'exam' ? 'exam' : 'quiz' });
    });
    out.sort(function(a, b){ return (b.rec.t || 0) - (a.rec.t || 0); });
    return out;
  }
  function wrongCount(){ return wrongItems().length; }
  function addWrong(ref, chosen){
    if (!Q(ref)) return;
    var w = wcur(), e = w[ref] || { n: 0, t: 0, last: [] };
    e.n = (e.n || 0) + 1; e.t = Date.now(); e.last = (chosen || []).slice();
    w[ref] = e; saveWrong();
    if (mode === 'wrong') renderWrong();
  }
  function dropWrong(ref){
    var w = wcur();
    if (!w[ref]) return false;
    delete w[ref]; saveWrong();
    if (mode === 'wrong') renderWrong();
    return true;
  }
  function renderWrong(){
    var items = wrongItems(), list = $('wbList');
    if (!list) return;
    $('wbCount').textContent = '错题本 · ' + items.length + ' 题';
    $('wbRedo').textContent = '重做错题（' + items.length + '）';
    $('wbRedo').disabled = !items.length;
    $('wbClear').disabled = !items.length;
    $('wbEmpty').hidden = items.length > 0;
    list.hidden = !items.length;
    list.innerHTML = items.map(function(it){
      var qz = it.qz;
      var mine = (it.rec.last && it.rec.last.length) ? letters(it.rec.last) : '未作答';
      return '<details class="wb-item" data-ref="' + it.ref + '">' +
        '<summary><span class="wb-src">' + (it.kind === 'exam' ? '模考' : '练题') + '</span>' +
        '<span class="wb-kp">' + esc(qz.kp || '') + '</span>' +
        '<span class="wb-meta">错 ' + (it.rec.n || 1) + ' 次 · ' + fmtDate(it.rec.t) + '</span></summary>' +
        '<div class="wb-bd">' +
        '<div class="qstem">' + qz.q + '</div>' +
        '<div class="wb-opts">' + qz.opts.map(function(o, i){ return '<div class="wb-opt' + (qz.ans.indexOf(i) >= 0 ? ' right' : '') + '"><i>' + String.fromCharCode(65 + i) + '</i><span>' + o + '</span></div>'; }).join('') + '</div>' +
        '<div class="wb-line"><b>你的答案</b> <span class="wrong-an">' + mine + '</span>　<b>正确答案</b> <span class="right-an">' + letters(qz.ans) + '</span></div>' +
        '<div class="qwhy"><h4>解析</h4>' + (qz.why || '') + '</div>' +
        '<div class="wb-item-act"><button type="button" class="wb-del" data-ref="' + it.ref + '">已掌握，移出错题本</button></div>' +
        '</div></details>';
    }).join('');
  }
  function wrongExportObj(){
    var m = subjMeta();
    return {
      subject: active, subjectName: m.name, exportedAt: new Date().toISOString(),
      total: wrongCount(),
      items: wrongItems().map(function(it){
        var qz = it.qz;
        return {
          ref: it.ref, from: it.kind === 'exam' ? 'exam' : 'quiz', kp: qz.kp || '',
          question: htmlToText(qz.q),
          options: qz.opts.map(htmlToText),
          answer: qz.ans.map(function(i){ return String.fromCharCode(65 + i); }),
          myAnswer: (it.rec.last || []).map(function(i){ return String.fromCharCode(65 + i); }),
          times: it.rec.n || 1, at: new Date(it.rec.t || Date.now()).toISOString(),
          why: htmlToText(qz.why)
        };
      })
    };
  }
  function wrongMarkdown(){
    var m = subjMeta(), items = wrongItems(), out = [];
    out.push('# ' + (m.name || '学习') + ' · 错题本（' + items.length + ' 题）');
    out.push(''); out.push('> 导出于 ' + fmtDate(Date.now()) + ' · 我的答案 / 正确答案 / 解析');
    items.forEach(function(it, i){
      var qz = it.qz;
      out.push(''); out.push('## ' + (i + 1) + '. ' + htmlToText(qz.kp || ('第 ' + (i + 1) + ' 题')));
      out.push(''); out.push('- 来源：' + (it.kind === 'exam' ? '模考' : '练题') + ' · 错 ' + (it.rec.n || 1) + ' 次');
      out.push(''); out.push(htmlToText(qz.q));
      out.push(''); qz.opts.forEach(function(o, j){ out.push('- ' + String.fromCharCode(65 + j) + '. ' + htmlToText(o)); });
      out.push(''); out.push('**我的答案**：' + ((it.rec.last && it.rec.last.length) ? letters(it.rec.last) : '未作答') + '　**正确答案**：' + letters(qz.ans));
      out.push(''); out.push('**解析**：' + htmlToText(qz.why));
    });
    return out.join('\n') + '\n';
  }
  function dl(name, text, mime){
    var blob = new Blob([text], { type: mime || 'application/octet-stream' });
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click();
    setTimeout(function(){ URL.revokeObjectURL(a.href); if (a.parentNode) a.parentNode.removeChild(a); }, 1000);
  }
  $('wbExport').addEventListener('click', function(){ dl('错题本-' + active + '.json', JSON.stringify(wrongExportObj(), null, 1), 'application/json'); });
  $('wbMd').addEventListener('click', function(){ dl('错题本-' + active + '.md', wrongMarkdown(), 'text/markdown'); });
  $('wbExit').addEventListener('click', function(){ setMode('read'); });
  $('wbClear').addEventListener('click', function(){
    if (!wrongCount()) return;
    if (!confirm('清空当前学科的错题本？')) return;
    wrongStore[active] = {}; saveWrong(); renderWrong();
  });
  $('wbRedo').addEventListener('click', function(){
    var refs = wrongItems().map(function(it){ return it.ref; });
    if (!refs.length) return;
    setMode('quiz', refs);
  });
  $('wbList').addEventListener('click', function(e){
    var b = e.target.closest ? e.target.closest('.wb-del') : null;
    if (!b) return;
    dropWrong(b.getAttribute('data-ref'));
  });

  // ===== 首次上手引导 + 进度导出/导入（v3.1）=====
  var GKEY = 'study-site-guide-v1';
  var guideOff = false;
  try { guideOff = localStorage.getItem(GKEY) === '1'; } catch(e){}
  function guideDismiss(){
    guideOff = true;
    try { localStorage.setItem(GKEY, '1'); } catch(e){}
    var g = $('guide'); if (g) g.hidden = true;
  }
  function applyGuide(){
    var g = $('guide'); if (!g) return;
    g.hidden = guideOff;
    if (guideOff) return;
    var lec = subjEl().querySelector('.lec');
    var qn = 0; ALL().forEach(function(p){ if (p.dataset.quiz === '1') qn++; });
    $('gLec').textContent = lec ? '看讲解' : '遮挡自测';
    $('gQuiz').textContent = qn ? '去练题' : '刷闪卡';
    $('guideStep1').innerHTML = lec
      ? '<b>先看懂这一章</b>：打开第一张「讲解卡」看两分钟，定义 / 推导 / 例题按块折叠，点标题展开。'
      : '<b>先看一张</b>：点「遮挡自测」，答案会被糊住，想好了再点一下核对。';
    $('guideStep2').innerHTML = qn
      ? '<b>再做几道题</b>：点「练题」，选完立刻判对错、解析就在题下；答错的题会自动进错题本。'
      : '<b>再刷几张</b>：点「闪卡」，一张张过，按「没记住 / 模糊 / 记住了」评分，系统会排复习。';
    var vis = seg.filter(function(b){ return !b.hidden; }).map(function(b){ return b.textContent; }).join(' / ');
    $('guideTip').textContent = '手机上也能用：直接打开这个链接。顶部「' + vis + '」就是全部用法。';
  }
  $('guideX').addEventListener('click', guideDismiss);
  $('gLec').addEventListener('click', function(){
    var lec = subjEl().querySelector('.lec');
    guideDismiss();
    if (lec) {
      if (mode !== 'read') setMode('read');
      try { lec.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch(e){ lec.scrollIntoView(); }
    } else { setMode('mask'); }
  });
  $('gQuiz').addEventListener('click', function(){
    var qn = 0; ALL().forEach(function(p){ if (p.dataset.quiz === '1') qn++; });
    guideDismiss();
    setMode(qn ? 'quiz' : 'card');
  });

  // ===== v3.3 今日任务 / 待核对汇总 =====
  function resetFilters(){
    q.value = ''; onlyTodo.checked = false; onlyWeak.checked = false;
    onlyStar.checked = false; onlyPending.checked = false;
    todayOnly = false; document.body.classList.remove('no-result');
  }
  function todayCandidates(){
    var now = Date.now(), weak = [], due = [], fresh = [];
    ALL().forEach(function(p){
      var r = rec(p);
      if (r && r.lv > 0) { if (r.due && r.due <= now) due.push(p); }
      else if (r && r.weak) weak.push(p);
      else fresh.push(p);
    });
    function byStar(a, b){ return starN(b) - starN(a); }
    weak.sort(byStar); due.sort(byStar); fresh.sort(byStar);
    return { all: weak.concat(due, fresh), weak: weak.length, due: due.length };
  }
  function computeToday(){
    var c = todayCandidates(), all = c.all, m = subjMeta();
    var baseN = parseInt(m.todayCount, 10);
    if (!(baseN >= 1 && baseN <= 50)) baseN = 5;
    var dday = '', daysLeft = null, ds = String(m.examDate || '').trim();
    if (/^\d{4}-\d{2}-\d{2}$/.test(ds)) {
      var parts = ds.split('-').map(Number);
      var examD = new Date(parts[0], parts[1] - 1, parts[2]);
      if (!isNaN(examD.getTime())) {
        var nowD = new Date(), mid = new Date(nowD.getFullYear(), nowD.getMonth(), nowD.getDate());
        daysLeft = Math.round((examD.getTime() - mid.getTime()) / DAY);
        dday = daysLeft > 0 ? ('距考试还有 ' + daysLeft + ' 天') : (daysLeft === 0 ? '今天考试' : '');
      }
    }
    var unmastered = 0; ALL().forEach(function(p){ if (!isDone(p)) unmastered++; });
    var n = Math.min(baseN, all.length);
    if (daysLeft !== null && daysLeft >= 1 && unmastered > 0) {
      n = Math.min(Math.min(20, Math.max(1, Math.ceil(unmastered / daysLeft))), all.length);
    }
    var offset = all.length ? (todayOffset % all.length) : 0, picks = [];
    for (var i = 0; i < Math.min(n, all.length); i++) picks.push(all[(offset + i) % all.length]);
    return { picks: picks, dday: dday, totalCand: all.length, weak: c.weak, due: c.due };
  }
  function byIdEl(id){
    var all = ALL();
    for (var i = 0; i < all.length; i++) if (all[i].dataset.id === id) return all[i];
    return null;
  }
  function renderToday(){
    var box = $('todayBox'); if (!box) return;
    var pendEls = subjEl().querySelectorAll('.pt[data-verify="pending"], .lec[data-verify="pending"]');
    var pendN = pendEls.length;
    onlyPending.disabled = pendN === 0;
    if (pendN === 0 && onlyPending.checked) onlyPending.checked = false;
    $('onlyPendingTx').textContent = pendN ? ('只看待核对 ' + pendN) : '只看待核对';
    $('onlyPendingWrap').title = pendN ? '只看 verify 标为 pending 的卡片（含讲解卡）' : '当前学科没有标记 pending 的待核对卡片';
    $('pendBar').hidden = !(pendN > 0 && !onlyPending.checked);
    if (pendN > 0) {
      $('pendBarTx').textContent = '有 ' + pendN + ' 张考点标了「待核对」（整理后还没对照教材最终确认），背之前建议先看一眼原课件或教材。';
      $('pendOnlyBtn').textContent = '只看这 ' + pendN + ' 张';
    }

    var m = subjMeta();
    $('todayDday').textContent = (computeToday().dday) || '今日任务';
    var subEl = $('todaySub'), chipsEl = $('todayChips'), startB = $('todayStart'), listB = $('todayList'), refB = $('todayRefresh');
    if (todayOnly && todayIds) {
      var left = todayIds.filter(function(id){ var p = byIdEl(id); return p && !isDone(p); }).length;
      $('todaySub').textContent = left
        ? ('当前锁定今日 ' + todayIds.length + ' 张清单，还有 ' + left + ' 张没掌握（已掌握会自动划掉）。')
        : ('今日 ' + todayIds.length + ' 张已全部掌握，去「练题 / 模考」检验一下吧。');
      chipsEl.innerHTML = '';
      todayIds.forEach(function(id, i){
        var p = byIdEl(id); if (!p) return;
        var b = document.createElement('button'); b.type = 'button'; b.setAttribute('data-tid', id);
        b.innerHTML = '<span class="tn">' + (i + 1) + '</span>' + (isDone(p) ? '✓ ' : '') + esc(p.dataset.title);
        chipsEl.appendChild(b);
      });
      var remIds = todayIds.filter(function(id){ var p = byIdEl(id); return p && !isDone(p); });
      startB.hidden = false; startB.textContent = remIds.length ? ('继续今日闪卡（剩 ' + remIds.length + ' 张）') : '再刷一遍这 ' + todayIds.length + ' 张';
      listB.textContent = '退出今日筛选'; listB.classList.add('primary');
      refB.hidden = true;
      return;
    }
    listB.classList.remove('primary');
    var tp = computeToday();
    todayPicksCache = tp.picks.map(function(p){ return p.dataset.id; });
    if (!tp.picks.length) {
      $('todaySub').textContent = '这个学科没有可背的卡片。';
      chipsEl.innerHTML = ''; startB.hidden = true; listB.hidden = true; refB.hidden = true;
      return;
    }
    $('todayDday').textContent = tp.dday || ('今天先做这 ' + tp.picks.length + ' 张');
    $('todaySub').textContent = (tp.totalCand <= tp.picks.length && tp.totalCand > 0)
      ? ('当前可背 ' + tp.totalCand + ' 张（待加强 ' + tp.weak + ' · 到期复习 ' + tp.due + '），点标题直达卡片，背完自动划掉。')
      : ('从 ' + tp.totalCand + ' 张待背卡里按「待加强 → 到期复习 → 高频」挑了 ' + tp.picks.length + ' 张，背完会自动从这里划掉。');
    chipsEl.innerHTML = '';
    tp.picks.forEach(function(p, i){
      var b = document.createElement('button'); b.type = 'button'; b.setAttribute('data-tid', p.dataset.id);
      b.title = '跳到这张卡';
      b.innerHTML = '<span class="tn">' + (i + 1) + '</span>' + esc(p.dataset.title) + (p.dataset.stars ? ' ' + esc(p.dataset.stars) : '');
      chipsEl.appendChild(b);
    });
    startB.hidden = false; startB.textContent = '闪卡过这 ' + tp.picks.length + ' 张';
    listB.hidden = false; listB.textContent = '在列表里只看这 ' + tp.picks.length + ' 张';
    refB.hidden = tp.totalCand <= tp.picks.length;
  }
  function startTodayFlash(){
    var ids = (todayOnly && todayIds) ? todayIds.slice() : todayPicksCache.slice();
    if (!ids.length) return;
    var rem = ids.filter(function(id){ var p = byIdEl(id); return p && !isDone(p); });
    todayOnly = true; todayIds = ids;
    q.value = ''; onlyTodo.checked = false; onlyWeak.checked = false; onlyStar.checked = false; onlyPending.checked = false;
    applyFilter(); renderToday();
    setMode('card', rem.length ? rem : ids);
  }
  $('todayStart').addEventListener('click', startTodayFlash);
  $('todayRefresh').addEventListener('click', function(){ todayOffset += Math.max(1, todayPicksCache.length); renderToday(); });
  $('todayList').addEventListener('click', function(){
    if (todayOnly) {
      todayOnly = false; todayIds = null; applyFilter(); renderToday();
      return;
    }
    if (!todayPicksCache.length) return;
    todayIds = todayPicksCache.slice(); todayOnly = true;
    q.value = ''; onlyTodo.checked = false; onlyWeak.checked = false; onlyStar.checked = false; onlyPending.checked = false;
    applyFilter(); renderToday();
    if (mode !== 'read' && mode !== 'mask') setMode('read');
    var first = byIdEl(todayIds[0]);
    if (first) { try { first.scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch(e){ first.scrollIntoView(); } }
  });
  $('todayChips').addEventListener('click', function(e){
    var b = e.target.closest ? e.target.closest('button[data-tid]') : null;
    if (!b) return;
    var p = byIdEl(b.getAttribute('data-tid')); if (!p) return;
    resetFilters(); todayIds = null; applyFilter();
    if (mode !== 'read') setMode('read');
    try { p.scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch(err){ p.scrollIntoView(); }
    p.classList.add('t-jump'); setTimeout(function(){ p.classList.remove('t-jump'); }, 1800);
  });
  $('pendOnlyBtn').addEventListener('click', function(){
    resetFilters(); todayIds = null; onlyPending.checked = true;
    applyFilter(); renderToday();
    if (mode !== 'read') setMode('read');
    try { $('siteFoot') && document.querySelector('.filters').scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch(e){}
  });
  function exportState(){
    return { app: 'study-site', v: 1, exportedAt: new Date().toISOString(), subject: active,
             srs: store, wrong: wrongStore, fill: fillStore };
  }
  function importState(obj){
    if (!obj || typeof obj !== 'object') return 0;
    var n = 0;
    if (obj.srs && typeof obj.srs === 'object') {
      Object.keys(obj.srs).forEach(function(sid){
        var src = obj.srs[sid] || {};
        if (!store[sid]) store[sid] = {};
        Object.keys(src).forEach(function(cid){
          var a = store[sid][cid], b = src[cid];
          if (!b) return;
          var bl = b.lv || 0, al = a ? (a.lv || 0) : 0;
          if (!a || bl > al || (bl === al && (b.due || 0) > (a.due || 0))) { store[sid][cid] = b; n++; }
          else if (b.weak && !a.weak) { a.weak = 1; n++; }
        });
      });
      save();
    }
    if (obj.wrong && typeof obj.wrong === 'object') {
      Object.keys(obj.wrong).forEach(function(sid){
        var src = obj.wrong[sid] || {};
        if (!wrongStore[sid]) wrongStore[sid] = {};
        Object.keys(src).forEach(function(ref){
          var a = wrongStore[sid][ref], b = src[ref];
          if (!b) return;
          if (!a || (b.t || 0) > (a.t || 0)) {
            wrongStore[sid][ref] = { n: Math.max((a && a.n) || 0, b.n || 1), t: b.t || Date.now(), last: b.last || [] };
            n++;
          }
        });
      });
      saveWrong();
    }
    if (obj.fill && typeof obj.fill === 'object') {
      Object.keys(obj.fill).forEach(function(k){ if (obj.fill[k]) { fillStore[k] = 1; n++; } });
      try { localStorage.setItem(FKEY, JSON.stringify(fillStore)); } catch(e){}
      ALL().forEach(applyFill);
    }
    return n;
  }
  document.addEventListener('click', function(e){
    var t = e.target.closest ? e.target.closest('button') : null;
    if (!t) return;
    if (t.classList.contains('js-exp')) {
      dl('学习进度-' + active + '.json', JSON.stringify(exportState(), null, 1), 'application/json');
    } else if (t.classList.contains('js-imp')) {
      $('impFile').value = ''; $('impFile').click();
    } else if (t.classList.contains('js-guide')) {
      guideOff = false;
      try { localStorage.removeItem(GKEY); } catch(err){}
      applyGuide();
      try { window.scrollTo({ top: 0, behavior: 'smooth' }); } catch(err){ window.scrollTo(0, 0); }
    } else if (t.classList.contains('js-share') || t.id === 'shareX') {
      if (t.id === 'shareX') closeShare(); else openShare();
    } else if (t.id === 'shareCopy') {
      copyShare();
    } else if (t.id === 'sharePoster') {
      drawPoster();
    } else if (t.id === 'shareNative') {
      nativeShare();
    }
  });
  $('impFile').addEventListener('change', function(){
    var f = $('impFile').files && $('impFile').files[0]; if (!f) return;
    var rd = new FileReader();
    rd.onload = function(){
      var ok = false, n = 0;
      try { n = importState(JSON.parse(String(rd.result))); ok = true; } catch(err){ ok = false; }
      renderProgress(); applyFilter(); renderWrong(); applyGuide();
      alert(ok ? ('已导入：合并了 ' + n + ' 条记录（同一条取进度更高的）。') : '这个文件不是学习进度 JSON，没有导入。');
    };
    rd.readAsText(f, 'utf-8');
  });

  // ===== 站点身份 + 分享：二维码 / 复制链接 / 海报（v3.2）=====
  var shareMask = $('shareMask');
  function shareLink(){ return SHARE_URL || (location.href.split('#')[0] || ''); }
  function openShare(){
    if (!shareMask) return;
    $('shareUrl').value = shareLink();
    shareMask.hidden = false;
    var nat = $('shareNative');
    if (nat) nat.hidden = !navigator.share;
    try { $('shareUrl').select(); } catch(e){}
  }
  function closeShare(){ if (shareMask) shareMask.hidden = true; }
  function fallbackCopy(u){
    var ta = document.createElement('textarea');
    ta.value = u; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); } catch(e){}
    document.body.removeChild(ta);
  }
  function copyShare(){
    var u = shareLink(), btn = $('shareCopy');
    function done(){
      var old = btn.textContent;
      btn.textContent = '已复制链接';
      setTimeout(function(){ btn.textContent = old; }, 1600);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(u).then(done, function(){ fallbackCopy(u); done(); });
    } else { fallbackCopy(u); done(); }
  }
  function nativeShare(){
    if (!navigator.share) return;
    navigator.share({ title: (SITE_TITLE || '复习站') + ' · ' + subjMeta().name, url: shareLink() }).catch(function(){});
  }
  function drawPoster(){
    var W = 560, H = 700, cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    var c = cv.getContext('2d');
    function rrect(x, y, w, h, r){
      c.beginPath();
      c.moveTo(x + r, y); c.lineTo(x + w - r, y); c.quadraticCurveTo(x + w, y, x + w, y + r);
      c.lineTo(x + w, y + h - r); c.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
      c.lineTo(x + r, y + h); c.quadraticCurveTo(x, y + h, x, y + h - r);
      c.lineTo(x, y + r); c.quadraticCurveTo(x, y, x + r, y); c.closePath();
    }
    c.fillStyle = '#f6f3ec'; c.fillRect(0, 0, W, H);
    c.fillStyle = '#fffdf8'; c.strokeStyle = '#e2dacb'; c.lineWidth = 2;
    rrect(24, 24, W - 48, H - 48, 18); c.fill(); c.stroke();
    c.fillStyle = '#8a7f70'; c.font = '600 15px system-ui, sans-serif'; c.textAlign = 'center';
    c.fillText(SITE_TITLE || '复习站', W / 2, 86);
    c.fillStyle = '#1f1b16'; c.font = '700 30px system-ui, sans-serif';
    c.fillText(subjMeta().name + ' · 复习站', W / 2, 132);
    c.fillStyle = '#9c9182'; c.font = '14px system-ui, sans-serif';
    c.fillText('扫码打开 · 手机电脑都能用', W / 2, 166);
    if (QR_ROWS) {
      var rows = QR_ROWS.split('/'), n = rows.length, quiet = 4, box = Math.floor(300 / (n + quiet * 2));
      var size = box * (n + quiet * 2), ox = Math.round((W - size) / 2), oy = 192;
      c.fillStyle = '#ffffff'; c.fillRect(ox, oy, size, size);
      c.fillStyle = '#1f1b16';
      for (var ry = 0; ry < n; ry++) {
        var row = rows[ry];
        for (var rx = 0; rx < n; rx++) {
          if (row.charAt(rx) === '1') c.fillRect(ox + (rx + quiet) * box, oy + (ry + quiet) * box, box, box);
        }
      }
    } else {
      c.fillStyle = '#f3eee4'; rrect(192, 220, 176, 176, 10); c.fill();
      c.fillStyle = '#8a7f70'; c.font = '13px system-ui, sans-serif';
      c.fillText('请在 content.json 填', W / 2, 300);
      c.fillText('about.siteUrl 生成二维码', W / 2, 322);
    }
    c.fillStyle = '#8a7f70'; c.font = '600 14px system-ui, sans-serif';
    c.fillText(shareLink(), W / 2, 564);
    c.strokeStyle = '#e2dacb'; c.lineWidth = 1;
    c.beginPath(); c.moveTo(70, 596); c.lineTo(W - 70, 596); c.stroke();
    c.fillStyle = '#9c9182'; c.font = '13px system-ui, sans-serif';
    c.fillText('进度只存在本机浏览器 · 不上传、不注册', W / 2, 626);
    if (SITE_AUTHOR) c.fillText(SITE_AUTHOR, W / 2, 650);
    try {
      var a = document.createElement('a');
      a.href = cv.toDataURL('image/png');
      a.download = '复习站-分享海报.png';
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
    } catch(err){ alert('海报生成失败，请改用「复制链接」。'); }
  }
  if (shareMask) {
    shareMask.addEventListener('click', function(e){ if (e.target === shareMask) closeShare(); });
  }
  document.addEventListener('keydown', function(e){
    if (e.key === 'Escape' && shareMask && !shareMask.hidden) closeShare();
  });

  // 学科切换
  function setSubject(id){
    if (!SUBJECTS.some(function(s){ return s.id === id; })) return;
    active = id;
    try { localStorage.setItem(AK, id); } catch(e){}
    Array.prototype.forEach.call(document.querySelectorAll('.subject'), function(el){ el.classList.toggle('on', el.dataset.subject === id); });
    var meta = subjMeta();
    $('brandBadge').textContent = meta.badge;
    $('brandName').innerHTML = esc(meta.name) + ' <small>' + esc(SITE_WORD || '复习') + '</small>';
    $('heroName').textContent = meta.name;
    $('heroTag').textContent = meta.tagline || '';
    document.title = meta.name + ' · ' + (SITE_WORD || '复习');
    if (subjSel) subjSel.value = id;
    if (fullMode(mode)) setMode('read');
    ALL().forEach(function(p){ p.classList.remove('open'); applyFill(p); });
    resetFilters(); todayIds = null; todayOffset = 0;
    var chs = CHS(), n = ALL().length, qn = 0, exN = examList().length;
    ALL().forEach(function(p){ if (p.dataset.quiz === '1') qn++; });
    var lecN = subjEl().querySelectorAll('.lec').length;
    if (segQuiz) segQuiz.hidden = qn === 0;
    if (segExam) segExam.hidden = exN === 0;
    if (segWrong) segWrong.hidden = !(qn || exN);
    renderWrong();
    applyGuide();
    var txt = n + ' 个必背考点，按 ' + chs.length + ' 章整理。';
    if (lecN) txt += '另有 ' + lecN + ' 张讲解卡（定义 / 推导 / 例题），先看讲解再背。';
    txt += qn ? '四种用法：背诵看全貌；遮挡自测盖住答案点一下核对；闪卡一张张过并按「没记住 / 模糊 / 记住了」评分；练题 ' + qn + ' 题，选完即判、解析紧跟，答错排到本轮最后重做。' : '三种用法：背诵看全貌；遮挡自测盖住答案点一下核对；闪卡一张张过并按「没记住 / 模糊 / 记住了」评分。';
    if (exN) txt += '模考 ' + exN + ' 套：限时作答、交卷判分、错题自动进错题本。';
    txt += '点卡片左侧圆点记「已掌握」。';
    $('lede').textContent = txt;
    buildNav(); renderProgress(); applyFilter();
  }
  if (subjSel) subjSel.addEventListener('change', function(){ setSubject(subjSel.value); window.scrollTo(0, 0); });

  var topBtn = $('topBtn');
  window.addEventListener('scroll', function(){ if (!fullMode(mode)) lstScroll = window.scrollY || 0; document.body.classList.toggle('scrolled', window.scrollY > 600); }, { passive: true });
  topBtn.addEventListener('click', function(){ window.scrollTo({ top: 0, behavior: 'smooth' }); });

  setSubject(active);
  setMode('read');
})();
"""


def render_lecture(c, idx):
    """讲解卡（kind: lecture）：不参与掌握度 / 闪卡 / 练题，只做阅读。blocks 渲染成可折叠块。"""
    lid = H.escape(str(c.get("id") or f"lec-{idx}"))
    stars = c.get("stars", "") or ""
    star = f'<span class="star" title="{H.escape(c.get("starTitle", ""))}">{H.escape(stars)}</span>' if stars else ""
    src = (c.get("src") or "").strip()
    src_tag = f'<span class="card-src">{H.escape(src)}</span>' if src else ""
    ts = c.get("ts")
    ts_html = f'<span class="ts" title="网课回看时间点">{H.escape(str(ts))}</span>' if ts else ""
    blocks = c.get("blocks") or ([{"h": "", "body": c.get("body", "")}] if c.get("body") else [])
    bh = []
    for i, b in enumerate(blocks):
        h = b.get("h", "")
        op = " open" if i == 0 else ""
        label = H.escape(h) if h else "展开"
        bh.append(f'<details class="lec-b"{op}><summary>{label}</summary><div class="lec-bd">{b.get("body", "")}</div></details>')
    return (
        f'<article class="lec" data-id="{lid}" data-ch="{{CH}}" data-title="{H.escape(c["title"])}" data-kind="lecture" data-verify="{H.escape(c.get("verify", "") if c.get("verify") in VERIFY else "")}" data-stars="{H.escape(stars)}">'
        f'<div class="lec-tag">讲解</div>'
        f'<div class="body"><div class="pt-top"><h3>{H.escape(c["title"])}</h3>{star}{verify_badge(c)}{src_tag}{ts_html}</div>'
        f'<div class="lec-blocks">{"".join(bh)}</div></div></article>'
    )


def render_card(c):
    stars = c.get("stars", "") or ""
    star = f'<span class="star" title="{c.get("starTitle", "")}">{H.escape(stars)}</span>' if stars else ""
    src = (c.get("src") or "").strip()
    src_tag = f'<span class="card-src">{H.escape(src)}</span>' if src else ""
    has_quiz = "1" if c.get("quiz") else "0"
    fill = c.get("fill")
    fill_html = ""
    if fill:
        if isinstance(fill, dict):
            fb, fsrc = fill.get("body", ""), fill.get("src", "")
        else:
            fb, fsrc = str(fill), ""
        fs = f'<p class="fill-src">教材补全 · {H.escape(fsrc)}</p>' if fsrc else '<p class="fill-src">教材补全</p>'
        fill_html = (
            '<div class="fill-wrap">'
            '<button type="button" class="fill-btn" aria-expanded="false">按教材补全 ▾</button>'
            f'<div class="fill-body" hidden>{fb}{fs}</div></div>'
        )
    return (
        f'<article class="pt" data-id="{H.escape(c["id"])}" data-ch="{{CH}}" data-title="{H.escape(c["title"])}" data-stars="{H.escape(stars)}" data-quiz="{has_quiz}" data-verify="{H.escape(c.get("verify", "") if c.get("verify") in VERIFY else "")}">'
        f'<button class="dot" type="button" aria-label="标记已掌握" aria-pressed="false"></button>'
        f'<div class="body"><div class="pt-top"><h3>{c["title"]}</h3>{star}{verify_badge(c)}{src_tag}</div>'
        f'<div class="ans">{c["body"]}</div>{fill_html}'
        f'<span class="mask-hint">点击显示答案</span></div></article>'
    )


def _j(o):
    return json.dumps(o, ensure_ascii=False).replace("</", "<\\/")


def build(content: dict) -> str:
    subs = content["subjects"]
    assert subs, "subjects 不能为空"
    subj_blocks, sel_opts, meta = [], [], []
    quiz_map, exams_map = {}, {}
    total_cards = 0
    for s in subs:
        sid = s["id"]
        secs = []
        n_cards = 0
        for ci, ch in enumerate(s["chapters"]):
            cid = f"{sid}-ch{ci}"
            cards_html = []
            chap_label = f'{ch.get("no", "")} · {ch["title"]}'.strip(" ·")
            n_back = 0
            li = 0
            for cd in ch["cards"]:
                if cd.get("kind") == "lecture":
                    li += 1
                    cards_html.append(render_lecture(cd, li).replace("{CH}", cid))
                    continue
                cards_html.append(render_card(cd).replace("{CH}", cid))
                if cd.get("quiz"):
                    quiz_map[f'{sid}|quiz|{cd["id"]}'] = norm_quiz(
                        cd["quiz"], ref=f'quiz|{cd["id"]}', kp=cd["title"], chap=chap_label, stars=cd.get("stars", ""))
                n_back += 1
            n_cards += n_back
            secs.append(
                f'<section class="chapter" id="{cid}" data-no="{H.escape(str(ch.get("no", "")))}" data-title="{H.escape(ch["title"])}">'
                f'<div class="ch-head"><span class="ch-badge">{H.escape(str(ch.get("no", "")))}</span><h2>{H.escape(ch["title"])}</h2><span class="ch-prog">0/{n_back}</span></div>'
                f'<div class="ch-bar"><i></i></div><div class="pts">{"".join(cards_html)}</div></section>'
            )
        ex_meta = []
        for ei, ex in enumerate(s.get("exams") or []):
            eid = str(ex.get("id") or f"e{ei + 1}")
            e_title = ex.get("title", "模拟卷")
            refs, total = [], 0.0
            for qi, q in enumerate(ex.get("questions") or []):
                qid = str(q.get("id") or f"q{qi + 1}")
                ref = f"exam|{eid}|{qid}"
                sc = q.get("score")
                sc = 1.0 if sc is None else float(sc)
                quiz_map[f"{sid}|{ref}"] = norm_quiz(q, ref=ref, kp=q.get("kp") or e_title, chap=e_title, score=sc)
                refs.append(ref)
                total += sc
            if not refs:
                continue
            dur = ex.get("duration") or 0
            dur = int(dur) if float(dur).is_integer() else float(dur)
            tot = round(total, 2)
            ex_meta.append({
                "id": eid, "title": e_title, "duration": dur, "note": ex.get("note", ""),
                "total": int(tot) if float(tot).is_integer() else tot,
                "count": len(refs), "refs": refs,
            })
        if ex_meta:
            exams_map[sid] = ex_meta
        notes_html = ""
        if s.get("notes"):
            lis = "".join(f"<li>{x}</li>" for x in s["notes"])
            notes_html = f'<h4>{H.escape(s.get("notesTitle", "整理说明"))}</h4><ul>{lis}</ul>'
        subj_blocks.append(
            f'<div class="subject" data-subject="{H.escape(sid)}" data-name="{H.escape(s["name"])}" data-tagline="{H.escape(s.get("tagline", ""))}" data-badge="{H.escape(s.get("badge", "学"))}">'
            f'{"".join(secs)}'
            f'<div class="footnote">{notes_html}</div></div>'
        )
        sel_opts.append(f'<option value="{H.escape(sid)}">{H.escape(s.get("badge", "学"))} · {H.escape(s["name"])}</option>')
        meta.append({"id": sid, "badge": s.get("badge", "学"), "name": s["name"], "tagline": s.get("tagline", ""),
                     "examDate": s.get("examDate", "") or "", "todayCount": s.get("todayCount", 5)})
        total_cards += n_cards

    sel_html = (
        f'<select class="subj-sel" id="subjSel" aria-label="切换学科">{"".join(sel_opts)}</select>'
        if len(subs) > 1 else ""
    )
    word = content.get("siteWord") or "期末复习"
    site_title = content.get("siteTitle") or word
    about = content.get("about") if isinstance(content.get("about"), dict) else {}
    site_url = safe_url(about.get("siteUrl") or content.get("siteUrl"))
    author = str(about.get("author") or "").strip()
    repo = safe_url(about.get("repo"))
    feedback = safe_url(about.get("feedback"))
    note = str(about.get("note") or "").strip()
    try:
        qr_svg_html = qr_svg(site_url) if site_url else ""
        qr_rows = qr_rows_str(site_url) if site_url else ""
    except ValueError:
        qr_svg_html, qr_rows = "", ""
    js = (PAGE_JS.replace("__SUBJECTS__", _j(meta)).replace("__QUIZ__", _j(quiz_map))
          .replace("__EXAMS__", _j(exams_map)).replace("__SITE_URL__", _j(site_url))
          .replace("__QR_ROWS__", _j(qr_rows)).replace("__SITE_TITLE__", _j(site_title))
          .replace("__SITE_WORD__", _j(word)).replace("__SITE_AUTHOR__", _j(author)))
    about_bits = []
    if author:
        about_bits.append(f'<span>作者：{H.escape(author)}</span>')
    if repo:
        about_bits.append(f'<a href="{H.escape(repo)}" target="_blank" rel="noopener noreferrer">源码仓库</a>')
    if feedback:
        about_bits.append(f'<a href="{H.escape(feedback)}" target="_blank" rel="noopener noreferrer">反馈 / 纠错</a>')
    if note:
        about_bits.append(f'<span>{H.escape(note)}</span>')
    about_html = ('<div class="sf-about">' + '<span class="sep">·</span>'.join(about_bits) + '</div>') if about_bits else ""
    desc = note or f'{word}：背诵、遮挡自测、闪卡、练题、模考与错题本，进度只存在本机浏览器。'
    qr_box = qr_svg_html or '<span class="qr-none">未配置站点地址<br>请在 content.json 填 about.siteUrl</span>'

    return f"""<!DOCTYPE html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f6f3ec">
<meta name="description" content="{H.escape(desc)}">
<title>{H.escape(subs[0]['name'])} · {H.escape(word)}</title>
<style>
{CSS}
{EXTRA_CSS}
</style>
</head>
<body class="mode-read">
<header class="topbar">
  <div class="topbar-in">
    <div class="tb-brand"><i id="brandBadge">{H.escape(subs[0].get('badge', '学'))}</i><span id="brandName">{H.escape(subs[0]['name'])} <small>{H.escape(word)}</small></span></div>
    {sel_html}
    <div class="seg" role="tablist" aria-label="复习模式">
      <button type="button" data-mode="read" class="on" role="tab">背诵</button>
      <button type="button" data-mode="mask" role="tab">遮挡自测</button>
      <button type="button" data-mode="card" role="tab">闪卡</button>
      <button type="button" data-mode="quiz" role="tab" id="segQuiz" hidden>练题</button>
      <button type="button" data-mode="exam" role="tab" id="segExam" hidden>模考</button>
      <button type="button" data-mode="wrong" role="tab" id="segWrong" hidden>错题本</button>
    </div>
    <div class="tb-prog"><b id="topDone">0</b>/<span id="topAll">{total_cards}</span> 已掌握</div>
  </div>
</header>
<div class="layout">
  <aside class="side">
    <div class="ring-card">
      <div class="ring-row">
        <div class="ring" id="ring"><b id="ringPct">0%</b></div>
        <div class="ring-meta"><b><span id="doneN">0</span> / <span id="allN">{total_cards}</span></b><span>个考点 · 已掌握</span></div>
      </div>
      <div class="due-row">今日待复习 <b id="dueN">0</b> · <span class="warn">待加强 <b id="weakN">0</b></span></div>
      <button class="btn-reset" id="resetBtn" type="button">清空进度</button>
      <div class="side-io"><button type="button" class="js-exp">导出进度</button><button type="button" class="js-imp">导入进度</button></div>
    </div>
    <nav class="toc" id="toc" aria-label="章节"></nav>
    <div class="side-foot">先看讲解卡 → 背一遍 →「遮挡自测」盖住答案回想 →「闪卡」三档评分 →「练题」判对错 →「模考」计时交卷，错题自动进错题本。<br>进度存在本机浏览器。<br><button type="button" class="js-guide" style="margin-top:6px;height:26px;padding:0 8px;border-radius:7px;border:1px solid var(--line2);background:var(--card);font-size:12px;color:var(--ink2)">使用说明</button></div>
  </aside>
  <main class="main">
    <section class="hero">
      <h1><span id="heroName">{H.escape(subs[0]['name'])}</span><span class="sub" id="heroTag">{H.escape(subs[0].get('tagline', ''))}</span></h1>
      <p class="lede" id="lede"></p>
      <section class="guide" id="guide" aria-label="第一次来怎么用" hidden>
        <div class="guide-hd"><b>第一次来？三步开始</b><button type="button" class="guide-x" id="guideX" aria-label="收起引导">✕</button></div>
        <ol class="guide-steps">
          <li><span class="g-n">1</span><span class="g-tx" id="guideStep1"></span><button type="button" class="g-btn" id="gLec"></button></li>
          <li><span class="g-n">2</span><span class="g-tx" id="guideStep2"></span><button type="button" class="g-btn" id="gQuiz"></button></li>
          <li><span class="g-n">3</span><span class="g-tx">明天回来：进度只存在这台设备的浏览器里（不上传、不注册）。换设备 / 备份用
            <span class="g-io"><button type="button" class="js-exp">导出进度</button><button type="button" class="js-imp">导入进度</button></span></span></li>
        </ol>
        <p class="guide-tip" id="guideTip"></p>
      </section>
      <section class="today" id="todayBox" aria-label="今日任务">
        <div class="today-hd"><b>今日任务</b><span class="today-dday" id="todayDday"></span></div>
        <p class="today-sub" id="todaySub"></p>
        <div class="today-chips" id="todayChips"></div>
        <div class="today-btns">
          <button type="button" class="primary" id="todayStart">开始今日闪卡</button>
          <button type="button" id="todayList">在列表里只看</button>
          <button type="button" id="todayRefresh">换一批</button>
        </div>
      </section>
      <p class="pend-bar" id="pendBar" hidden><span id="pendBarTx"></span><button type="button" id="pendOnlyBtn">只看待核对</button></p>
      <div class="filters">
        <input class="search" id="q" type="search" placeholder="搜考点，如：关键词" aria-label="搜索考点">
        <label class="chk"><input type="checkbox" id="onlyTodo"> 只看未掌握</label>
        <label class="chk weak"><input type="checkbox" id="onlyWeak"> 只看待加强</label>
        <label class="chk star" title="只显示 ☆☆ / ☆☆☆ 重点"><input type="checkbox" id="onlyStar"> 只看高频 ☆☆+</label>
        <label class="chk pend" id="onlyPendingWrap"><input type="checkbox" id="onlyPending"> <span id="onlyPendingTx">只看待核对</span></label>
        <span class="result" id="resultN"></span>
      </div>
      <div class="chips" id="chips"></div>
    </section>
    <div id="sections">
{"".join(subj_blocks)}
    </div>
    <p class="empty" id="empty">没有匹配的考点，换个词试试。</p>
    <footer class="site-foot" id="siteFoot">
      <span class="sf-tx">进度只存在这台设备的浏览器里（不上传、不注册）。换设备：导出进度 → 在新设备导入。</span>
      <button type="button" class="js-exp">导出进度</button>
      <button type="button" class="js-imp">导入进度</button>
      <button type="button" class="js-guide">使用说明</button>
      <button type="button" class="js-share">分享给同学</button>
      {about_html}
    </footer>
    <input type="file" id="impFile" accept=".json,application/json" hidden>
  </main>
</div>
<button class="top-btn" id="topBtn" type="button" aria-label="回到顶部">↑</button>

<div class="share-mask" id="shareMask" hidden>
  <div class="share-box" role="dialog" aria-modal="true" aria-label="分享给同学">
    <div class="share-hd"><b>分享给同学</b><button type="button" class="guide-x" id="shareX" aria-label="关闭分享">✕</button></div>
    <div class="share-qr" id="shareQr">{qr_box}</div>
    <p class="share-tip">同学扫码就能用，无需注册、无需安装</p>
    <div class="share-row"><input id="shareUrl" type="text" readonly aria-label="站点链接"></div>
    <div class="share-btns">
      <button type="button" class="primary" id="shareCopy">复制链接</button>
      <button type="button" id="sharePoster">保存海报</button>
      <button type="button" id="shareNative" hidden>系统分享</button>
    </div>
  </div>
</div>

<div class="flash" id="flash" aria-hidden="true">
  <div class="flash-in">
    <div class="flash-top">
      <span id="fIndex">1 / 1</span>
      <span id="fChap"></span>
      <span class="sp"></span>
      <button type="button" id="fShuffle">打乱顺序</button>
      <button type="button" id="fExit">退出闪卡</button>
    </div>
    <div class="flash-bar"><i id="fMeter"></i></div>
    <p class="fq" id="fQueue"></p>
    <div class="fcard" id="fcard" tabindex="0" role="button" aria-label="点击揭晓答案">
      <div class="f-front">
        <span class="ftag" id="fTag"></span>
        <h2 id="fTitle"></h2>
        <div class="stars" id="fStars"></div>
        <p class="fhint" id="fHint">点击卡片或按空格键揭晓答案 · 评分：1 没记住 / 2 模糊 / 3 记住了</p>
      </div>
      <div class="f-back ans2" id="fBack"></div>
    </div>
    <div class="flash-ctl" id="fCtl" hidden>
      <button type="button" class="btn bad" id="fAgain" title="按 1">没记住</button>
      <button type="button" class="btn mid" id="fHard" title="按 2">模糊</button>
      <button type="button" class="btn good" id="fKnown" title="按 3">记住了 ✓</button>
    </div>
    <div class="flash-done" id="fDone" hidden>
      <h3>这一轮过完了</h3>
      <p id="fDoneMsg"></p>
      <div>
        <button type="button" id="fAll">回到列表</button>
        <button type="button" id="fRestart" class="go">再刷一轮</button>
      </div>
    </div>
  </div>
</div>

<div class="qwrap" id="quiz" aria-hidden="true">
  <div class="flash-in">
    <div class="flash-top">
      <span id="qIndex">1 / 1</span>
      <span id="qChap"></span>
      <span class="sp"></span>
      <span class="qscore" id="qScore"></span>
      <button type="button" id="qShuffle">打乱顺序</button>
      <button type="button" id="qExit">退出练题</button>
    </div>
    <div class="flash-bar"><i id="qMeter"></i></div>
    <p class="fq" id="qQueue"></p>
    <div class="fcard qcard" id="qcard">
      <div class="q-head"><span class="ftag" id="qTag"></span><span id="qKp"></span></div>
      <div class="qstem" id="qStem"></div>
      <div class="qopts" id="qOpts"></div>
      <button type="button" class="q-submit" id="qSubmit" hidden>提交答案</button>
      <div class="q-res" id="qRes" hidden>
        <div class="q-verdict" id="qVerdict"></div>
        <div class="qwhy" id="qWhy"></div>
      </div>
    </div>
    <div class="flash-ctl" id="qCtl" hidden>
      <button type="button" class="btn good" id="qNext">下一题 →</button>
    </div>
    <div class="flash-done" id="qDone" hidden>
      <h3>这一轮做完了</h3>
      <p id="qDoneMsg"></p>
      <div>
        <button type="button" id="qAll">回到列表</button>
        <button type="button" id="qRestart" class="go">再练一轮</button>
      </div>
    </div>
  </div>
</div>

<div class="ewrap" id="exam" aria-hidden="true">
  <div class="flash-in">
    <div class="flash-top">
      <span id="eIndex">模考</span>
      <span id="eTitle"></span>
      <span class="sp"></span>
      <span class="qscore" id="eClock"></span>
      <button type="button" id="eExit">退出模考</button>
    </div>
    <div class="flash-bar"><i id="eMeter"></i></div>
    <div class="exam-intro" id="eIntro">
      <div class="esel" id="eSelWrap" hidden><select class="subj-sel" id="eSel" aria-label="选择试卷"></select></div>
      <h2 id="eIntroTitle"></h2>
      <p class="exam-meta" id="eIntroMeta"></p>
      <p class="exam-note" id="eIntroNote"></p>
      <button type="button" class="q-submit" id="eStart">开始计时考试</button>
    </div>
    <div class="exam-body" id="eBody" hidden>
      <div class="esheet" id="eSheet"></div>
      <div class="fcard qcard" id="eCard">
        <div class="q-head"><span class="ftag" id="eTag"></span><span id="eKp"></span></div>
        <div class="qstem" id="eStem"></div>
        <div class="qopts" id="eOpts"></div>
        <div class="e-nav">
          <button type="button" id="ePrev">← 上一题</button>
          <button type="button" id="eNext">下一题 →</button>
          <button type="button" id="eSubmit">交卷</button>
        </div>
      </div>
    </div>
    <div class="exam-result" id="eResult" hidden>
      <div class="er-head"><span class="er-score" id="erScore"></span><span class="er-meta" id="erMeta"></span></div>
      <div class="er-list" id="erList"></div>
      <div class="er-actions">
        <button type="button" id="erAgain">再考一次</button>
        <button type="button" id="erRedoWrong">重做错题</button>
        <button type="button" id="erWrong">错题本</button>
        <button type="button" id="erAll" class="go">回到列表</button>
      </div>
    </div>
  </div>
</div>

<div class="wbwrap" id="wrong" aria-hidden="true">
  <div class="flash-in">
    <div class="flash-top">
      <span id="wbCount">错题本</span>
      <span class="sp"></span>
      <button type="button" id="wbExport">导出 JSON</button>
      <button type="button" id="wbMd">导出 Markdown</button>
      <button type="button" id="wbExit">退出</button>
    </div>
    <div class="wb-actions">
      <button type="button" class="go" id="wbRedo">重做错题（0）</button>
      <button type="button" id="wbClear">清空错题本</button>
    </div>
    <div class="wb-list" id="wbList"></div>
    <div class="flash-done" id="wbEmpty" hidden>
      <h3>错题本是空的</h3>
      <p>在「练题」或「模考」里答错的题会自动收进这里；答对一次就移出。</p>
    </div>
  </div>
</div>

<script>
{js}
</script>
</body>
</html>
"""


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    content = json.loads(src.read_text(encoding="utf-8"))
    html = build(content)
    dst.write_text(html, encoding="utf-8")
    subs = content["subjects"]
    print("WROTE", dst, len(html), "chars;", len(subs), "subject(s),",
          sum(len(c["cards"]) for s in subs for c in s["chapters"]), "cards")


if __name__ == "__main__":
    main()
