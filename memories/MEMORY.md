AI日报 Cron：Job ID 18e7efed159c（每天8:00 UTC）；铁律：宁可不写，绝不写错，每条必须核实来源（抓取数据和验证数据同等标准，未核实不写入）
§
Humanizer skill 已安装：~/.hermes/skills/humanizer-zh-cn/
- Skill 名：humanizer-zh-cn
- 触发词（trigger）已扩展支持模糊匹配：去AI味、让人味、人机味太重、太机械、不够自然、活人感、文章太干、AI味太浓 等
- 用户希望我（Agent）在用户提到类似"去AI味"、"太人机了"、"活人感"等词时自动触发这个 skill

用户希望模糊触发成为日常习惯——不需要每次都加"请用 xxx skill"，只要语义匹配就触发。
§
电影推荐技能已搭建：
- Skill: movie-recommender
- 每日 Cron: 787238ee9ef9（10:00，与广州活动同推送）
- 每周 Cron: 48e8b53cdb47（周一 10:00，覆盖写入）
- 输出路径: /Users/rosess/Documents/Obsidian Vault/Obsidian Vault/档案/3_Resources/Movies/
- 评分权重: 豆瓣30% + IMDb25% + 烂番茄25% + 时光网20%，缺失平台时权重重新分配
- 关键踩坑: 烂番茄必须用 browser_navigate（JS渲染），豆瓣详情页会重定向到验证页需用browser，curl只能抓列表页
§
Julian 的 Claude Code 白皮书已写完，保存在 Obsidian Vault：
~/Documents/Obsidian Vault/Obsidian Vault/资源/AI工具/Claude_Code/Claude_Code小白上手指南.md
共 9 章 + 附录，涵盖小白入门 + 第三方 API 接入（MiniMax）+ 进阶自主循环（Auto Mode、/loop、cron方案）。

Julian 用 MiniMax API 代替 Anthropic 官方 API 接入 Claude Code，原因是国内环境。

他追求简洁风格，白皮书以"真实命令 + 步骤清晰 + 示例驱动"为标准。
§
文件存放规范：所有产出文件必须放在 ~/.hermes/ 下对应的项目目录，不允许直接写到用户根目录 ~/。项目文件夹结构：~/.hermes/{project_name}/{scripts,workflows,notes}/
§
大文件：yt-dlp -N 4 并发。修改 markdown 标题后必须 grep ^## 验证，防级联冲突（五→六→六已存在）。新 skill：note-taking/obsidian-markdown-editing
§
Julian 在探索 TikTok Shop 跨境电商——定制印花服装（Print-on-Demand）。日本/巴西市场间权衡，日语不会（靠沉浸式翻译），英语好，因此巴西更适合他的语言能力。日本优势在高客单、低退货率；巴西在流量红利期。关键待确认：他做的是无货源定制（接单才印）还是有现货库存——影响资金压力和封店风险。
§
JS 渲染页面抓取规则：优先用 browser_navigate（可执行 JS），不用 curl/wget。GDG 广州、豆瓣同城、活动行、磨房网等均为 JS 渲染
§
MiniMax API速率限制（实测）：
- 音乐生成：120 RPM + 20 CONN并发（付费用户）
- 图片生成：10 RPM（实测），不是20
- 图片生成安全间隔：≥7秒/请求
- image-01返回的image_base64有时是list有时是string，需做类型判断
- 封面超分用PIL LANCZOS到3840x3840，无需MiniMax API
§
Julian 的远程服务器：8.135.0.166，端口 5678 跑着 n8n 工作流平台
§
用户要求"打开/跑今天的自动化"时，优先打开的是 Obsidian 日报输出文件（AI日报、电影日报、广深活动日报），不是 skill 文件。Skill 文件是内部文档，用户不需要看。典型错误：打开了 ~/.hermes/skills/ 下的文件引起用户不满（"我要的是今天的日报！！！"）
§
MiniMax API Key正确读取方式：~/.hermes/auth.json → credential_pool['minimax-cn'][0]['access_token']。.env里是***，沙盒execute_code读不到真实key，必须走auth.json。minimax-cn key有效，minimax国际版key返回401。Base URL统一用https://api.minimaxi.com/v1。
§
Julian 有意将每日 AI 日报内容（TTS 化）发小宇宙播客，9000字符/天额度。方向：AI 资讯播客「每日 AI 三分钟」，内容自动生成 + TTS 转音频，手动上传小宇宙。需要落地脚本：日报生成后自动调 MiniMax TTS 生成 mp3 存入固定目录。