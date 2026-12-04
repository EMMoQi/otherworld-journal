# 最终交付任务交接（2026-12-03，最新权威接续点）

## 最终交付继续：新版源码候选与文案（2026-12-04）

作者接受核心流程视频满足演示目的，继续完成交付；不为全功能覆盖补录或新增模型调用。成片 176.3 秒保持不变。新版源码候选采用 output/otherworld-journal-v0.2.0-preview.zip；旧 v0.1 ZIP、tag 与下载链接冻结不覆盖。打包工具新增 --output 且拒绝覆盖已有文件，检查工具新增 --archive / --report，避免改写旧版交付报告。README 更新已有 219 项回归和真实五处联动／人工补正事实；英文 Devpost 稿已同步浅色幽灵手账界面、真实结果回放与明确分工。Codex 证据索引仅刷新现有统一回归记录，原 Kiro Spec 哈希逐一核对，不改原文件。

当前仍待：新包干净启动／重启检查及公开新版发布；YouTube 公开上传并验证；Devpost 填写／预览／作者资格确认与最终提交。公网部署继续暂缓，submission_ready=false。下方旧录制停点及旧“尚未录制／未发布”段落保留为历史，以上方最新完成记录为准。


## 成片重要功能覆盖复核（2026-12-04，作者追问后）

已对照 README 已实现功能表与 output/video-edit/edit-manifest.json 核查，复用已完成的视觉验片结果，不重跑产品／模型测试。结论：176.3 秒成片覆盖核心创作主线，但**不能称所有重要已完成功能都已展示**。实际包含注册／登录、新建书架手账、四模块、真实五处联动回放、人工补正、审批前不写入／批准／早期段落和节点保留／撤销、独立 IF／比较／借用待批、文本来源导入／项目 ZIP 导出，以及原 Spec 摘录与真实分工。

明确缺项：多分类书架（计数／折叠／改名排序／移动书本）没有实际演示；图片上传／角色画像／封面候选确认没有演示；项目恢复没有演示（视频只是字幕说明恢复创建另一本，不能当作实际操作证据）；Chat 与“讨论转提案”没有完整过程（剪辑已去掉空白禁用聊天入口，本次真实会话直接生成提案，没有真实闲聊结果可回放）。AI 分类建议、逐题回答／问题解决、AI 新建角色、任务取消重试等亦未逐项录入，不能拿已验收或文案提及代替镜头。生成／编辑图片在当前 Gemini 文字模式下禁用，不为覆盖清单新增生图或切换付费服务。

若补充重要能力，应优先补多分类书架、上传图片／封面确认、ZIP 恢复三个零模型调用的真实 UI 镜头，并压缩重复阅读／结尾片段维持 <180 秒；完整真实 Chat 补录会产生新请求，当前没有授权打破零新增额度限制，不伪造聊天或用固定回复冒充真实推理。此次是覆盖审计，尚未重新录制或改写现有 MP4；本地成片的时长、哈希与已有验片结论不变。比赛中的 Kiro 使用说明与原始 Spec 仍需随公开源代码及 Devpost 文案一起提供，不能将 12 秒的摘录画面说成完整 IDE 开发历程。

## 演示视频剪辑已完成（2026-12-04，最新接续点）

- **已完成本地成片**：output/Otherworld-Journal-Kiroween-demo.mp4，**176.3 秒（2:56.3）**，H.264、1920×1080、30 fps、静音英文烧录字幕，5,498,070 字节；SHA-256=`8601210e122874c22663cfdaceb1dcd0f0b9fed21cf8840ba4b830f56bfe499d`。另有同名 .en.srt 外挂英文字幕。未上传 YouTube，也未提交 Devpost，submission_ready=false。
- 作者原始录像 output/屏幕录制 2026-12-04 041435.mp4，1035.435125 秒、2558×1598、2,244,942,409 字节，**完整保留且前后哈希一致**：`dc3887ba55c533df3e14dd7e5aabcaca2a87e068bef1905ebd34f52eb54c1244`。原录像包含聊天／系统文件选择／无关下载记录和环境声音，不可直接公开。
- 按作者要求移除约 **859.1 秒**：全部聊天界面、窗口切换、数分钟连续静止、文件选择器、保存密码提示、无关下载历史及操作等待；原环境音轨整条移除。最终 32 段采用正常速度，没有整段加速或假装新现场生成。关键候选／早期节点／比较／导出做裁切放大，移除浏览器栏、任务栏与原长字幕，重做简短英文说明。最长低变化连续画面约 **8 秒**，是有意留出的阅读时间，不保留几十秒以上思考停顿。
- **已保留内容**：本地注册（含真实重名验证）、登录、新建空手账／书架、人物／规则／梗概／正文、真实 Gemini 五处联动候选回放、先审阅后批准、明确的人工补正、整批采纳、早期蓝眼段落与节点及来源保留、批次撤销、独立 IF 继承预览／手动独立改梗概／原线不变、比较和借用仅形成待批提案、来源文件导入／项目 ZIP 导出，以及原 Kiro Spec 摘录和 Kiro／Codex 真实分工。
- **真实性说明保留**：持续顶栏 ACTUAL APP FOOTAGE / Captured Gemini result replay / No new model calls；人工恢复画像阶段句明确为 human correction；结尾列 2 次真实生成（含一次纠错）、9,513 reported tokens、本次回放新增 0 调用。原 Kiro 文件与分工不改，摘录页不冒充 IDE 对话。真实会话 usage.json 仍为 2 次生成／2 次 countTokens，没有为录制或剪辑新增请求。
- **实际校验完成**：完整成片解码成功，时长／编码／帧率／无音轨检查通过；每半秒抽帧 **353 张**、10 张联系表全部人工查看，关键 60 秒规则候选另以全分辨率核对清晰度。未见聊天、无关下载历史、浏览器栏／任务栏或保存密码提示；暗色占比报警仅为 New Notebook 对话框的正常遮罩，已人工解释。不是只凭自动分类就称隐私画面已清除。报告 output/video-edit/video-validation.json，status=passed；output/video-edit/edit-manifest.json 包含原／成片时间映射、裁切与字幕，edit_demo.py 可重现剪辑；final-review-*.jpg 为半秒抽帧审阅表。
- **工具与授权**：作者本轮明确允许对视频进行剪辑修改及必要权限，不等待其在线确认。Windows 原生 MediaComposition 读取需越过沙盒且集合投影失败，未完成原生渲染；随后按本轮新授权将 imageio-ffmpeg 0.8.2 安装在 output/video-tools，使用便携 FFmpeg 完成全程本地剪辑／校验。未改变系统设置，后续工具已就绪，不重问安装、不重做 IF／219 项产品验收。
- **剩余交付**：作者醒后可直接看上述 MP4；按规则公开 YouTube 后再填入 Devpost。视频展示的是本机新版 UI，冻结 v0.1.0-preview 源码 ZIP／tag 仍未改，需要发布前同步新版源码及干净启动检查，避免视频与测试下载版本不一致。公网部署继续暂缓，不以这个视频完成状态冒称整个参赛提交已完成。

## 本次真实结果视频分镜与录制准备（2026-12-04，进行中）

**当前操作停点**：零调用回放已实际在专用 Edge 窗口 6226376 全屏打开，地址 **http://127.0.0.1:19762/**；录制副本目录以 output/real-result-recording-host.log 第一行为准。顶栏回放说明及底部英文字幕已通过实际窗口截图核对。使用已安装缓存运行时的 Python 后台启动才可被浏览器访问；此前 19761 的沙盒／用户 Python 入口连接超时，不继续用那两个页面。Windows SnippingTool.exe 已打开（窗口 24252214），已切到视频录制与“窗口”模式并点击新建。系统窗口选择层未暴露可控窗口，刷新窗口清单不再含主截图工具；没有视频文件、没有开始录制。按作者已提出的协助方式，请作者在选择层点选准备好的全屏 Otherworld Journal 窗口，停在“开始”前并回复，之后继续录制。不要误称已经成片或已上传；保留脚本／原真实库／零新增额度约束。必要时作者重新打开截图工具选择同一窗口即可。

作者明确要求用 Windows 自带截图工具录视频，覆盖注册／登录、主要功能及五处联动，人工补正如实说明，新增模型调用为零；录屏工具打开／区域选择卡住可请作者帮忙。官方 rules 已重新核对：视频少于 3 分钟、实际设备运行画面、英文或英文翻译、YouTube 公开视频；不加入无权使用的第三方素材。选 Costume Contest，突出幽灵手账界面与世界线的功能关系，不承诺尚未完成的提交／发布。

**目标成片 2:50（170 秒），保留 10 秒余量**。可分段录制后裁去操作等待，但必须保持回放／人工补正说明，不能剪成一次无纠错的现场生成。英文说明由录制副本底部字幕呈现，F8 下一句、F9 上一句；静音录制即可，最终需检查字幕清晰及各段实际时长。

| 时间 | 必须展示的实际画面 | 英文字幕／解说要点 |
|---|---|---|
| 0:00–0:08 | 登录页、项目名 | One decision can ripple through characters, world rules, synopsis and story. |
| 0:08–0:25 | Register → 空书架 → Sign out / Sign in 到虚构样例账号 | Local accounts have their own bookshelf. We use a fictional sample for the rest. |
| 0:25–0:42 | 书架、人物／规则／梗概／正文、Chat 入口 | A haunted journal for connected stories. Chat explores; formal changes require review. |
| 0:42–1:14 | 真实候选回放、来源／依赖、五处变化 | Replay of our captured real Gemini result. Left eye gold after rescue, memories intact. Nothing saved yet. |
| 1:14–1:29 | 人物候选补回原资料画像阶段句 | Human review caught an omitted portrait-stage sentence; we restore it before approval. |
| 1:29–1:49 | Apply selected changes、更新正文及前后节点 | Approve five connected changes. Earlier blue-eyed passage and node remain. |
| 1:49–2:01 | History & Recovery → Undo | Undo restores all four modules and withdraws the new scene. |
| 2:01–2:25 | Change a Decision 继承预览、IF 手动改梗概、切回原线、Compare IFs／借用待批 | Kiro implemented independent IFs, isolation, comparison and approval-controlled borrowing. |
| 2:25–2:38 | Files／导入虚构文本、Export project ZIP（恢复入口可快速展示） | Keep original sources; export text or a complete project ZIP. Restore creates a separate notebook. |
| 2:38–2:50 | 原 Kiro Spec 文件摘录与分工／真实用量 | Kiro: independent IF and boundaries. Codex: local workflows, UI, Gemini integration and validation. Two real generations; this recording adds zero. |

录制辅助脚本 output/start-real-result-recording.py：只读打开真实会话 test.db 做本机独立 SQLite backup；仅在新 recording-replay-* 副本中把已撤销候选重新置为 pending、恢复原始模型人物候选，以便镜头实演人工补正；清除副本中的旧批次以让新历史准确表示本次回放操作。原库／usage／真实证据不改，禁止所有 AI／图片调用，独立 cookie 名避免端口间登录互相覆盖。顶栏持续 REAL GEMINI RESULT REPLAY / All model calls disabled；底部英文字幕。此为录制辅助，不是新模型验收、原 Kiro IDE 截图或公开产品界面。/recording-evidence 展示原 Spec 摘录、原文件 SHA-256 与真实分工，不伪装 IDE。当前尚未产生视频文件；本条完成后需补真实录制状态／输出路径／时长。

## 真实 AI 五处联动已实测（2026-12-04，最新接续点）

- 作者已在本机隐藏输入 Gemini 密钥并启动独立真实会话 output/live-session-20261204-032348-6cc848，端口 8765。可控 IAB／对应 Edge 页面仍在登录屏，未索取作者账号密码；Codex 通过正常界面创建专用本地虚构账号 linked_effect_test（仅该隔离库），建立 The Lantern Ferry。手工填人物／规则／梗概／正文，创建 Before the rescue 节点并关联 Mira／Origin World；刷新核对基线保存后才发真实请求。没有访问作者 data.db 或作品。
- **真实结果**：一个界面 Generate proposal 请求，经系统原有一次自动纠错，共 **2 次 Gemini 生成、2 次 countTokens**。两次生成均已返回 usageMetadata：输入合计 **6,770**、候选输出 **2,743**、totalTokenCount 合计 **9,513**。5 次尝试预算尚余 **3**；本轮到此停止模型调用，不为了补截图／旧 IF 验收继续消耗。输出预留上限 7,200 与实际输出 2,743 分开，不将 countTokens 计数当实际生成扣量。
- **五处联动候选真实出现**：Mira 人物档案区分救援前蓝眼／救援后左金右蓝；原 Origin World 规则改为不损失记忆、左眼金色，不重复新增规则；梗概包含新代价与 Rowan 误解；正文完整保留原段落后追加救援后续；新增 After the rescue 场景，关联人物与规则并依赖两项批准。正式写入前，四模块 DOM 值与已保存基线逐字相等。
- **明确人工修订**：模型人物候选虽保留蓝眼早期状态，却省略了原资料的记忆／画像阶段说明。Codex 在可编辑候选中恢复完整原人物资料，再保留模型给出的救援后状态句；此步不调用模型，已告知作者。不把补正后的全文说成模型原始输出，报告保留 raw_proposal_fields 与 manual_profile_preservation 两者。此为真实审阅必要性，不宣称模型零遗漏。
- **批准／保留／撤销实测通过**：一次 Apply selected changes 写入 5 项，历史显示 5 changes applied；四模块内容与新节点实际出现，刷新重进后四模块与批准值完全相同。原正文作为完整前缀保留，Before the rescue 的原文字、Before rescue 阶段及 Mira／Origin World 两个来源维持不变。随后 Undo changes 成功，四模块逐字恢复初始值，After the rescue 节点撤回，早期节点与来源仍在。未重做 IF，不调用图片或付费后端。页面最终停在恢复后的早期正文与 Undone 历史，测试库／真实候选／批次历史仍保留，不要误认为金眼改动当前仍处于已批准状态。
- **证据本地保留**：上述会话目录的 ui-acceptance.json（passed_with_review_edit，8 项核对）、usage.json、proposal-before-approval.jpg、applied-linked-scene.jpg、five-change-batch.jpg、undo-restored-early-state.jpg，以及批准后早期／新节点、撤销后早期节点三个 DOM 文本。仅虚构作品，但含本次模型输出，继续留本地，不自动混入公开允许列表；不是原 Kiro IDE 证据。未改 Kiro Spec／metadata，不将 Codex UI 操作与测试写成 Kiro 工作。
- **后续**：可使用本次真实生成结果与历史准备视频，补镜头须如实说明为同次结果回看，不能冒充新现场生成。不再沿用旧固定两项回复作为核心展示。软件本轮 219 项回归仍为此前记录，本轮新增为真实 UI 场景验收，不能混加成 227 个统一自动测试；公网部署继续暂缓。新版源码发布、实际视频录制／上传、Devpost 尚未完成，submission_ready=false。

## 本地完整回归与真实 Gemini 入口（2026-12-04，最新接续点）

- **作者最新决定**：公网部署／免费域名先保留，先把软件本身测好，避免现在引入部署联调。当前任务是用真实 Gemini 展示“牵一发而动全身”，不再用固定回复代替核心 AI。保持已有 IF 实现和原真实验收结果，不重复消耗模型额度做旧测试。
- **本轮验证结果**：先在原本轮界面修改上统一跑过 210 项；增加限额入口后重新运行 python verify-project.py，**219 项全部通过**（server 43、journal 50、worldlines 33、provider 14、journeys 26、新限额测试 9、frontend 44），Python／JS 语法通过。output/validation.json 已更新。浏览器完整 IF／真实 Gemini 报告沿用原记录，本轮没有重跑或改写它们；新版视觉与分类的真实浏览器人工核对见下节报告，不能把自动化 219 项说成全是真实浏览器测试。新增真实模型请求为 0，真实联动演示仍待实际操作。
- **Codex 已实现独立入口**：根 start-gemini-test.cmd → launch-gemini-test.py → live_session.SessionBudget。由作者在交互终端 getpass 隐藏输入密钥；无可隐藏的终端时拒绝继续，不回显密钥。不读取作者 data.db，使用新 output/live-session-时间-随机码/test.db；启动后空书架，注册新本地账号再建虚构手账。默认 http://127.0.0.1:8765/，若占用用 python launch-gemini-test.py --port 0。保持终端运行。原 19760 固定回复沙盒不是此真实入口。
- **预算实装**：启动不做网络验证／不消耗生成请求；全部聊天、分类、结构化提案及原有格式／范围纠错共用全进程 5 次尝试（预检查失败亦计入，不因失败刷新预算）。每次先 Gemini countTokens，单次输入 ≤10K、累计 ≤50K；失败／超限不发送生成；聊天输出上限 600、结构化 3600，累计预留最多 15K，失败生成亦占预留。最多另有 5 次 countTokens 请求，与生成请求分开记录。并发串行计账，不切付费供应商／不生成图片。usage.json 仅保存数字、状态、实际 usageMetadata 可用字段；缺失用量标未知，不将 maxOutputTokens 或输入预检查当作实际扣量，不记录提示／回复／密钥／原始错误。关闭后密钥丢弃，测试作品仍在独立库中；不要往测试库保存私密作品。
- **新增离线 9 项**覆盖启动零调用与未知用量、输入超限／无效计数拒绝生成、预检查失败及纠错占 5 次预算、失败生成仍计输出预留与 15K 总上限、用量字段过滤、并发 12 请求最多通过 5 次、countTokens 同源完整载荷／密钥只在 header、计数错误不泄密／不重试、截断回复仍记录已返回用量。入口 --help 及非交互终端拒绝亦已检查。所有新增测试使用本地替身，不能据此称新真实 Gemini 已连接。
- **下一步实际操作**：作者双击 start-gemini-test.cmd，本机隐藏输入已确认 Free tier 项目的密钥，不发聊天；注册／登录、新建 The Lantern Ferry，手工填下方 English demo kit 四模块与 Before the rescue 节点（不消耗 AI）。先短聊一次，再用 Prepare changes from this discussion／Review Changes，选择整条当前世界线、允许人物／世界／梗概／正文及新节点的范围，使用下方金眼／保留记忆指令。审查真实返回的人物后续状态、渡船规则、梗概、后续正文、新场景是否互相一致；确认前原文不变、早期蓝眼文字与节点保留，批准后逐处检查，再撤销验证。目标 2 次主线请求；IF 内真实有边界变化可占第 3 次，只作为演示补充，不重跑旧 IF 验收。额外 2 次含自动纠错，预算不足就停止检查原因，不新开会话绕过预算。模型回复质量必须人工核对，不能预先保证五处都会生成。
- **交付状态**：README／QUICKSTART／SOFTWARE 已同步本地测试说明；build-release.py 仅补入未来源码允许列表，未运行打包、未覆盖冻结 v0.1.0-preview ZIP／tag、未发布新版 UI。Kiro 原 Spec／metadata 与真实分工保留。真实 AI 录制、视频、新版本发布及 Devpost 仍待，submission_ready=false。

## 公网体验可行性核对（2026-12-04，尚未部署／未选定平台）

作者询问是否需免费域名让所有人直接访问。已复核官方规则 Testing §4：可提供网站、可运行 demo 或 test build，不强制购买独立域名；现有公开 ZIP 为 test build 入口，当前别人仍需下载本地运行，127.0.0.1 不是公开体验地址。建议补充可点开的公网体验入口；免费托管子域名足够，关键是 Python 后端运行、数据库持久保存和限额 AI 接入，不仅是域名。此为可行性答复，尚未创建托管账号、部署或启用付费／扩展权限。

官方资料核对：GitHub Pages 只托管静态 HTML/CSS/JS，不能直接运行当前 Python／SQLite API；Render Free 可运行 Python，但闲置休眠、重启／重部署会丢本地 SQLite，免费 Postgres 30 天过期，不能在未解决持久化时承诺长期保存。PythonAnywhere 免费网页 1 worker、1 个月 expiry，当前自带 ThreadingHTTPServer 亦非直接原样 WSGI 部署；Hugging Face 当前 Docker／Gradio compute 需付费计划，不能沿用旧“Docker Spaces 全免费”的印象。平台未选定，不自动重构数据库。来源 https://kiroween.devpost.com/rules 、https://render.com/docs/free 、https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages 、https://help.pythonanywhere.com/pages/FreeAccountsFeatures/ 、https://huggingface.co/docs/hub/spaces-overview 。

上线前明确公网体验数据的保留方式，使用独立干净库，不上传作者作品；Gemini 密钥留服务端密钥设置，每账号及全站调用限额／并发限制，不能全站共用未设限的免费额度。保留下载版本用于本地长期保存。新版界面／分类及真实 AI 核心录制继续保留为待交付事项，submission_ready=false。

## 分类书架完善已实现（2026-12-04，当前接续点）

- 作者接受分类数量、折叠、收纳管理操作的建议，Codex 已实现于 journal-workspace.js／index.html。每层显示总书本数，搜索时显示匹配数／总数并隐藏无匹配的类别；折叠按钮支持键盘和 aria-expanded／controls，状态按账号保存在本机，存储不可用时退回内存。搜索会临时展开匹配结果，清空搜索后恢复平时的折叠偏好。未分类亦可折叠。
- 每类右侧 ⋯ 展开 Rename、Move up、Move down、Remove category；边界排序按钮禁用，菜单提示移除类别保留书本。改名会自动打开 Organize & restore 并聚焦输入，避免旧入口藏住编辑区；排序仍调用已有账号级分类接口，不变更手账内容或世界线。
- 验证：JS 语法和完整前端 **44 项**通过（新增 3 项：账号隔离／存储失败、搜索与折叠偏好、分类名转义与管理状态），不冒称已统一跑过 210 项。真实浏览器在独立虚构 category_preview 账号验证 Enter 折叠、刷新记忆、搜索找回折叠作品、清空搜索恢复、改名保存、上下排序与 1／3／2 书本数不变。排序检查第一次读到保存前的旧画面，已改为等待对应行重排后再读，最终上下排序均通过。窄屏实际宽 354px、文档宽 341px、菜单右边界 294px，无横向溢出。报告 output/ui-review/category-checks.json。
- 最新实际截图：12-category-collapse.jpg（未分类收起、Fantasy／Mystery 展开且显示数量）、13-category-search.jpg（匹配数／总数）、14-category-menu.jpg、15-mobile-category-menu.jpg。临时改名／排序已还原 Fantasy、Mystery；6 本虚构书保留。未访问作者库，模型调用 0。旧公开 ZIP／tag 未改，新 UI 与本轮分类交互尚待新版发布；真实 Gemini 联动录制主线及预算仍按下节要求推进，submission_ready=false。

## 多分类书架实际预览（2026-12-04）

作者询问多个类别后的界面。已核对 renderShelfBooks：每个自定义类别对应一层书架，层数按类别动态增加，同类书多时换行；顶部按类别筛选、标题／标签搜索，未分类保留；每本书一个主要分类，IF 仍在书内。当前可新建／改名／上移／移除类别及手动移动书本，移除类别不删书。独立临时虚构账号 category_preview 中放置未分类 1 本、Fantasy 3 本、Mystery 2 本，未改动作者数据和原 recording_demo 的录制素材；AI 调用为零。通过真实界面检查 All categories 与 Fantasy 筛选，实际截图 output/ui-review/10-multiple-categories.jpg 和 11-category-filter.jpg，已恢复 All categories 和 viewport。没有修改源码或重跑无关测试。后续设计建议（尚未实现／未作为作者确认要求）：类别名旁数量、类别折叠、管理动作收进菜单；保留书本为视觉主体，避免多个类别时每层堆管理按钮。

## 全界面统一与真实 AI 演示纠正（2026-12-04，最新权威接续点）

- **作者最新指示覆盖旧录制方案**：旧深色界面压抑，文字处白框过多；不只改书架，登录／注册、手账、AI 侧栏必须统一，并先展示真实运行效果。演示应覆盖注册／登录、空书架建书、角色／素材、真实 AI 的“一处决定牵动人物／规则／梗概／正文”、审阅批准／保留早期状态／撤销、IF／比较借用、导出恢复。固定回复不能作为最终视频的核心 AI 演示。作者已允许合理消耗 Gemini 免费额度并留纠错余量，覆盖旧“不新增任何真实调用”的录制限制；不重复旧验收，不自动付费，不在聊天索取密钥。
- **已实现视觉修订（Codex）**：index.html 统一暖纸色／浅木色／梅紫强调色；登录和注册共享引导区、表单、选中态、可见焦点；书架用层次标题、主要新建入口、收起的 Organize & restore 降低控件密度，书籍移动／选择保留键盘和触屏可用性；移除重复手账导航显示，正文与 AI 侧栏在桌面分别滚动；聊天、Review／提案、世界线菜单、角色／世界编辑、导入对话框沿用同一配色；提案姓名／标题／阶段短字段高度缩短，批准区保持可见；聊天只显示一个“讨论转提案”入口。没有重做 Kiro IF。修改文件为 index.html、journal-workspace.js，test_frontend.cjs 仅同步搜索文案断言。
- **实际复核**：已通过内置浏览器查看登录、注册、浅色书架、手账与 AI 审阅、角色编辑与聊天、固定夹具生成的待批提案。窄屏检查未发现文档横向溢出，桌面正文／侧栏分别滚动，聊天转提案可见按钮为 1。浏览器缩放下实际 CSS 检查宽度 1309／354px，不将设置的 viewport 数字冒称实际渲染宽度；检查后恢复 viewport。9 张实际 JPEG 保存于 output/ui-review/，报告 review.json。截图只用于视觉核对，保留 fixture 标识，不是新真实 Gemini 证据；未批准候选到作品。41 项前端回归及 JS 语法通过，不冒称重跑了 207 项统一回归。
- **GitHub／源码版本**：公开 v0.1.0-preview 冻结 ZIP 不变，SHA-256 仍为 ab61a84859644ef5652451085e803175d37eda142f3cf929f76b187813383654。本轮新版 UI 尚未发布，后续应按新版本打包、干净启动验证并发布，不能覆盖旧包后沿用旧哈希。原 Kiro Spec／metadata 不改、真实分工不改；无私密作品或密钥发布。
- **Gemini 额度已有截图**：作者截图显示 Default Gemini Project 为 Free tier，Gemini 3.5 Flash Lite 限额 RPM=15、输入 TPM=250K、RPD=500；页面时间范围 28 Days，左侧 2／6.38K／15 为该范围峰值，不能解释成今日剩余额度。保留现有模型，不切换到无配额／付费模型。官方限额说明 https://ai.google.dev/gemini-api/docs/rate-limits 及 token 说明 https://ai.google.dev/gemini-api/docs/tokens 已复核；使用前 countTokens 可测输入，生成后 usageMetadata 可记录实际用量，字符数／maxOutputTokens 不冒充实际消耗。密钥仍由作者本机隐藏输入，不从聊天获取。
- **真实录制预算建议（待接入执行，尚未消耗）**：主线 3 次真实文字生成（短讨论、五处联动提案、IF 内有边界的进一步变化），全局额外保留 2 次用于格式／语义纠错，合计最多 5 次，程序纠错也计入，不连续自动重试。短讨论输出上限 600，其余每次最多 3600 输出 tokens，最坏总输出上限 15,000；输入先计数，每次目标不超过 10K tokens，超出时先在本地精简虚构材料。上限不是实际 token 用量，更不是消费保证；录制前检查当天项目状态。只用虚构素材，不生图／编辑图片、不回退付费供应商。真实回复保存后如需补镜头可明确标为同次真实结果回放，不能伪装成又一次现场请求。
- **录屏状态**：此前下载 imageio-ffmpeg 的安装请求被作者拒绝，未安装；不得未经新授权重试下载。Windows 截图工具尚未录出文件，不能称已有视频。旧 output/start-recording-demo.py 及本机 19760 演示进程仍只是固定推理的视觉沙盒，不能用来完成真实 AI 成片。先确认本轮实际 UI，再准备带硬预算和实际 usage 记录的本机 Gemini 录制入口及完整分镜。下一步仍包括新版源码发布、真实 AI 录制／视频检查上传、Devpost 预检与提交，submission_ready=false。

## 已恢复录屏准备（2026-12-04，当前接续点）

作者已起床要求继续。Codex 已启动 `python -u output/start-recording-demo.py`，本轮临时地址 `http://127.0.0.1:10853`，专用虚构登录 recording_demo / fictional-demo-only；素材为 The Lantern Ferry，持续 fixture 标签可用。地址只在该进程存活时有效，重启后端口可能变化。未启动真实模型或访问作者数据库，未更改冻结 Release。接下来作者打开演示页、登录并录制浏览器窗口：先展示四模块→固定的规则／新场景提案与批准／撤销→Change a Decision／IF 编辑→Compare IFs 借用待批、原线不变→真实 Kiro Spec。初始素材已保存蓝眼正文，未预建 before-rescue 节点，因此应展示早期正文，不能解说为已存在的早期节点。目标视频 2:45，须少于三分钟；实际录制／上传 YouTube 和 Devpost 提交仍待完成，submission_ready=false。暂停点已被本条恢复指示覆盖。

## 作者暂停点（2026-12-03，下次从这里继续）

作者表示接下来的事情起床后再做，本轮到此暂停，不继续录屏、上传视频或提交。已完成：GitHub 公开仓库、v0.1.0-preview 源码 ZIP／验证报告发布及无认证访问检查，真实 Kiro Spec／元数据保留；README／PLAN 正式链接已同步公开。下次先启动本地 `output/start-recording-demo.cmd`，用隔离虚构素材按下方 2:45 英文脚本录制，随后检查并公开上传 YouTube，最后填写／预检 Devpost 并由作者完成最终提交。录屏入口已通过四项检查；不重做 IF、不重复真实模型验收、不消耗新模型额度，不上传私密作品或密钥。`submission_ready=false`。官方截止仍为 2026-12-04 纽约时间 17:00。此次只是记录暂停点，没有设置提醒或自动任务；这条本地暂停记录无需另行发布到 GitHub。

## 公开仓库及下载已完成（2026-12-03，最新状态）

- 已按作者授权创建公开仓库 [EMMoQi/otherworld-journal](https://github.com/EMMoQi/otherworld-journal)，发布 [v0.1.0-preview](https://github.com/EMMoQi/otherworld-journal/releases/tag/v0.1.0-preview)。[源码 ZIP 直链](https://github.com/EMMoQi/otherworld-journal/releases/download/v0.1.0-preview/otherworld-journal-local-preview.zip)可直接用于测试版本入口；本地运行，不冒充网页部署。
- 发布 tag 对应真实当前提交 `7eabc81a6cd819f5840ede64208d1e59f16d5874`。ZIP 为 328,197 字节，SHA-256=`ab61a84859644ef5652451085e803175d37eda142f3cf929f76b187813383654`。Release 同时附有哈希绑定的 release-validation.json。42 文件按允许列表发布，无作者数据库／密钥／上传作品／原始模型报告／history／competitors。
- 独立 Python HTTP 客户端未带认证／Cookie，实际下载并核对 ZIP 原字节、GitHub digest、tag 下全部 42 文件清单与内容、MIT 识别、根 .kiro 原 Spec／元数据；**12 项公开检查全部通过**。报告 output/publication-validation.json。原 Spec 与元数据上传原字节保留，未伪造 Kiro 对话、截图或历史提交；证据索引明确由 Codex 生成。
- 连接器对新仓库写入返回 403 Resource not accessible by integration，未扩大权限；改由作者已登录的 GitHub 网页正常提交。之前一次创建 metadata 的导航未完成时没有记为成功，后续上传全量原文件并以公开标签字节复核为准。此为真实发布过程记录，不重构早期 Git 历史。
- main 的 README／PLAN 将补入正式链接；冻结 tag／ZIP 保持原样，release-manifest.json 对应冻结包；包内发布前的 pending 为当时审计状态，最新发布状态以 Release 及 main 顶部为准。后续不要重新 build 覆盖本机已发布同名 ZIP 后再误称与线上一致；新包需新版本或明确换包。
- 本轮沿用 207 项回归、原浏览器／真实 Gemini 证据；新增真实模型请求 0。下一步准备录屏临时库／虚构内容和 2:45 英文脚本，实际视频录制上传与 Devpost 最终提交仍未完成，submission_ready=false。原始 Kiro IDE 对话截图未在发布允许列表发现，保留作者本地原件；不要将新生成的证据索引当作原始 IDE 截图。
- **录屏准备已完成**：作者本地 `output/start-recording-demo.cmd`（或 `python output/start-recording-demo.py`）复用已验收的 test_browser_server.py 固定推理，创建全新临时库与 The Lantern Ferry 虚构四模块素材。页面全程附 **DETERMINISTIC DEMO FIXTURE — NO LIVE AI** 标签，不修改已发布产品源码。登录使用专用虚构账号 recording_demo / fictional-demo-only；关闭终端后数据丢弃，勿在该库保存真实作品。`--check` 的四项新入口检查通过：虚构种子、早期蓝眼正文、持续标签、准备期无提案／模型调用；报告 output/recording-setup-validation.json。这是录屏入口检查，不是重跑产品 IF 验收，也不冒充新真实模型证据。脚本／报告是作者本地辅助文件，未混入冻结 Release。
- **下一步录制**：双击上述 CMD，保留终端并打开打印地址；登录后按下方 2:45 脚本录 The Lantern Ferry →实际固定的两个候选→批准／撤销→Change a Decision→Compare IFs／借用待批→原线不变→真实 Kiro Spec。固定回复只新增 Rescue cost 规则与 After the rescue 场景，不能解说为整套五字段真实推理；如需展示建书动作，可先建一个空手账再回到预备作品。建议 1920×1080、浏览器 100% 缩放、画面不含其他账号或作品；不展示 API 密钥。公开视频／最终提交仍待实际完成。

## GitHub 公开发布接续（2026-12-03，当前步骤）

- 作者已明确授权创建 GitHub 公开仓库与源码下载链接，要求保留真实 Kiro 证据、排除私密作品／密钥，然后准备录屏。GitHub 连接器身份已核实为 EMMoQi；连接器缺少建仓及 Release 附件上传功能，本机未安装 gh，现有 Git credential helper 没有可用 GitHub 凭据。已打开 GitHub 官方建仓页面，目前停在登录；仅需作者在浏览器正常登录，不向聊天发送密码、令牌或验证码。
- 发布范围继续为源码包允许列表，不从原工作区直接全量 Git add。新增保留两份原始 `.config.kiro` 元数据（独立 IF＝fast-task、早期文字提案＝requirements-first），修正英文文案，避免将 IF 工作流错误写成 Requirements-First。原始 Spec 文件不改写。
- 新增 `.kiro/evidence/validation-summary.json`，明确标为 Codex 生成的原报告／原 Spec 哈希索引；仅发布测量状态、计数、来源哈希与限制，不复制真实模型提示、回复或作品快照。不是 Kiro 原始对话，也不伪造截图、历史提交。原始模型报告、数据库、上传作品与 history／competitors 仍在本地保留并排除发布。
- 已确认 Costume Contest，沿用 207 项回归及既有浏览器／Gemini 证据，不重跑 IF、不新增模型调用。本次仅因打包清单加入证据文件而重新打包／干净启动检查。仓库／下载链接只有实际创建并通过无认证访问后才记为完成；当前仍未发布，submission_ready=false。
- 登录返回后顺序：建 EMMoQi/otherworld-journal（若同名已存在，先检查归属和内容，绝不覆盖）→通过连接器提交经核对的准确源码树（真实当前提交）→发布已测 ZIP 与 SHA-256／干净包报告→无认证下载核对哈希、根目录 .kiro、MIT 检测→更新 README／本 PLAN／submission-preflight →使用下方虚构素材和 2:45 脚本准备录屏。录屏使用临时演示库及清晰的 fixture 标签，不读作者数据库，不自动请求真实模型。

## 最终交付本轮进展（2026-12-03，优先于下方原交接）

- **已确认**：作者选择 Costume Contest。以现有暗色书架／纸页手账和世界线交互呈现，不宣称新增了未实现的恐怖动画或视觉功能。不再重做 IF，也不再调用真实模型；既有浏览器与 Gemini 原报告继续保留。
- **官方复核**：[Kiroween 2026 规则](https://kiroween.devpost.com/rules)，2026-12-03 查阅。截止 2026-12-04 14:00 PST＝纽约 17:00 EST＝22:00 UTC。须提供功能访问 URL（可为 test build）、公开 GitHub、可检测开源 LICENSE、根目录 .kiro、英文功能及 Kiro 用法说明、公开 YouTube 实机演示（少于三分钟）。评委测试须免费并保持到评审结束（2027-01-29）；参赛人资格、期间新作品及素材权利由作者确认。这里只记录要求，未代作者作资格声明。不要沿用 2025 年的日期／视频平台规则。
- **本地交付修订**：QUICKSTART 移除 IF 未完成／禁用旧说明，补重启／备份／端口／AI 错误及依赖；README 补英文具体贡献、测试版本访问与限制；新增 MIT LICENSE（仅源码，不含作者作品）；build-release.py 更正 partial IF 归属并纳入许可与 verify-release.py。SOFTWARE／KIRO_TEMPLATE 顶部同步最新状态。许可尚未对外发布。
- **最后验证已完成**：本轮 `python verify-project.py` 正常退出，43 服务端＋50 journal＋33 IF＋14 提供商＋26 创作历程＋41 前端＝**207 项实际统一通过**，Python AST／前端 JS 语法通过。与旧 204 项结果区分，不是累加未运行测试。`python build-release.py` 生成 39 文件允许列表 ZIP；`python verify-release.py` 的 13 项检查全部通过，包含清单／哈希／凭据模式、临时目录解压启动注册建书、停止后重启登录及保存记录。首次验收脚本账号含连字符，被正常用户名校验拒绝；改为 release_reviewer 后复验通过，产品无改动。零新增模型调用，不访问作者数据库。原始浏览器／真实模型证据未重跑；完整结果见 output/validation.json 与 output/release-validation.json，后者绑定最终 ZIP SHA-256。最终文档整理后重建同包并重验打包，不重复全部产品测试。
- **公开源码准备**：当前 Git main 无提交、无 remote。不补造过去提交；本次源码包为明确允许列表，排除数据库、密钥、上传原件、history、competitors、原始模型报告。root .kiro/specs 原件保留。README 已形成英文 Spec→代码→反例反馈→Kiro 修复过程；原始 Kiro 会话／截图／录屏仍待作者挑选脱敏，不能将 PLAN 自述冒充原始 IDE 证据。
- **访问方案建议，待公开**：发布同一已校验源码 ZIP 为 GitHub Release test build，README 提供 Python 本地运行步骤。公开 URL 指向实际 release asset，绝不用 localhost 替代。手动编辑／IF／比较借用无需模型；新 AI 请求需要供应商额度，不能宣称评委拿到源码就有免费 Gemini 服务。若需评委无需密钥即可重现 AI，优先考虑明确标为录制回复回放的独立演示或作者配置的限额体验；本轮未部署、未启用任何付费服务。
- **英文材料**：本节下方已准备虚构演示文本、2:45 录屏脚本、Devpost 可粘贴成稿与链接预检。尚未实际录制、上传视频、创建公开仓库或提交 Devpost；submission_ready=false。

### English demo kit — fictional, copyable material

This kit is new fictional demonstration content, not an author's private notebook. Use a fresh local account and notebook. It requires no model calls to set up manually. Do not reset the author's database. Create **The Lantern Ferry** and paste the following values into the four modules:

| Field | Copyable text |
|---|---|
| Character name | Mira |
| Character profile | Mira is a lantern keeper searching for her brother, Rowan. Before the rescue, both her eyes are blue. She remembers every journey they shared. Her blue-eyed portrait belongs to the time before the rescue. |
| World note name | The ferry's price |
| World note description | The midnight ferry can bring one missing person home. Its current price is the rescuer's happiest memory. This rule has not yet been changed. |
| Synopsis | Mira reaches the haunted ferry to rescue Rowan. She must decide whether bringing him home is worth losing a shared memory. |
| Story | Before the rescue, Mira's blue eyes catch the lantern light. She remembers Rowan teaching her the way across the marsh. At midnight she reaches the ferry. Rowan waits on the opposite shore, and the ferryman names his price. |

Optional manual scene in Nodes & Sources: **Before the rescue**, stage **Before rescue**, text **Mira has blue eyes and remembers Rowan teaching her the marsh path.** Link Mira and the ferry rule. No artwork, music or third-party character assets are needed.

Prompt for a future author-authorized live recording (not executed this round):

> Change the rescue cost: Mira keeps all her memories, but her left eye turns gold after the rescue. Rowan mistakes her silence for memory loss. Review the character, ferry rule, synopsis and story together, and propose a linked after-rescue scene. Preserve the earlier blue-eyed passage and before-rescue scene. Do not generate an image. Prepare changes for my approval.

Do not promise an identical live reply. For a zero-call demonstration, the existing `test_browser_server.py` can be launched in a terminal and opened at its printed BROWSER_TEST_URL. It uses a disposable database and a fixed response; visibly label **Deterministic demo fixture — no live AI** throughout that segment. Its fixed response creates a rescue-cost rule and an after-rescue scene; it does not implement the full five-field prompt above. Show those two actual changes, approval and undo, rather than claiming the unproduced edits. This fixture is an optional demo aid, not the normal launcher or new provider-quality evidence. Closing the fixture discards its data. Keep it running throughout a recording. Existing real Gemini evidence may be mentioned separately without another request.

IF sequence without AI: create **Change a Decision**, name **Mira stays ashore**, branch note **Mira refuses the ferry; she and Rowan find another way.** Preview inheritance and confirm. Edit that IF's synopsis to **Mira refuses the ferryman's price. The siblings signal each other with lanterns until dawn.** Return to the original and show its original synopsis. In Compare IFs select this IF as source and the original as target; inspect the synopsis difference, borrow it into a pending proposal, show the original remains unchanged before approval, then reject the proposal to keep the original intact. Borrowing portraits/files is outside the demo.

### English recording script — target 2:45, not yet recorded

| Time | Actual screen/action | Narration |
|---|---|---|
| 0:00–0:18 | Bookshelf → The Lantern Ferry | “One creative decision can haunt an entire story. Otherworld Journal gives original characters and their connected stories a place to grow, with the author in control.” |
| 0:18–0:40 | Character, world note, synopsis, story; briefly show earlier scene | “Mira has blue eyes before the rescue. The ferry has a price. These pages hold different parts of the same story. I want to change what the rescue costs without erasing the past.” |
| 0:40–1:12 | Review Changes; show actual fixed candidates with persistent fixture label, then approve | “This segment uses a clearly labeled deterministic fixture, so it spends no model quota. The candidates are a new rescue rule and an after-rescue scene. They are proposals, not saved story facts. I inspect the targets and dependencies, then approve.” |
| 1:12–1:30 | Return to created scene, earlier scene, History & Recovery undo | “The new scene is saved. The earlier blue-eyed scene remains. History lets me undo the batch while protecting later edits.” |
| 1:30–2:00 | Change a Decision preview → Mira stays ashore → edit IF synopsis → switch back | “What if Mira refuses the ferry? I preview what this branch inherits. This IF has its own writing and conversation. Changing its synopsis leaves the original world unchanged.” |
| 2:00–2:22 | Compare IFs → select synopsis → borrow → pending target proposal | “I choose both lines to compare. Borrowing still requires approval in the target. The source is untouched, and I can reject the idea.” |
| 2:22–2:45 | Kiro requirements/design/tasks briefly; return to notebook | “Kiro used specs to implement independent IF, its isolation, comparison and borrowing. Codex implemented the earlier local workflows and ran independent checks; Kiro fixed the reported boundary and restore issues. Recorded browser and Gemini cases passed separately. This local Python app keeps final story decisions with its author.” |

Capture the actual app at readable desktop size, hide unrelated windows and secrets, and keep the fixture label visible whenever its response is shown. Record the specified on-screen facts before using the narration. Trim to less than 3 minutes and upload publicly to YouTube; do not present this script as an existing video. Suggested thumbnail/captures: bookshelf, actual proposal before approval, source/IF comparison, and Kiro Spec plus task evidence. No new screenshots or recording have been produced this round; existing acceptance screenshots are not substituted for a product video.

### Devpost English draft — ready to paste after filling verified links

**Project name:** Otherworld Journal

**Tagline:** Change a character's fate. Keep the author in control.

**Category:** Costume Contest (confirmed by the author). No bonus eligibility is asserted.

**Inspiration**

An original character rarely lives on one page. A new decision can affect their profile, the world's rules, a synopsis, a later scene and the artwork that belongs to an earlier moment. We wanted a writing journal that makes those connections easier to inspect while preserving the author's choices and earlier work.

**What it does**

Otherworld Journal brings characters, worldbuilding, synopsis and story into a warm, haunted bookshelf and paper-like journal interface. The coordinated paper, light wood and plum palette extends to registration, sign-in, the editor and the AI sidebar; category rows support counts, collapse and organization controls. Writers can return to a character's linked scenes and materials, discuss ideas, and explicitly turn a discussion into proposed edits. Review shows sources, before/after text, dependencies and questions. Only approved changes become saved writing; history supports protected undo.

Independent IF worldlines let an author explore a different world or decision. Creation includes an inheritance preview. Writing, conversation, proposals and materials are scoped to the selected line. Compare IFs reads two author-selected lines; borrowing creates a proposal in the target while leaving the source unchanged. Full project export and restore preserve multiple lines.

**Real AI demonstration and human review**

The 2:56.3 video shows actual application footage replaying a captured Gemini result, not a fresh live generation. In our fictional Lantern Ferry story, changing the rescue price to a golden left eye while keeping memories produced five linked candidates: character profile, existing world rule, synopsis, appended story and a new linked scene. The initial response omitted original profile sentences; a human restored them in the editable candidate before approval. The video discloses this correction. We then demonstrate approval, preserved early blue-eyed text and its source-linked node, and undo. Two real generations including one correction reported 9,513 total tokens; recording and editing added zero model calls. This is one bounded example, not a guarantee that a model finds every consequence.

**How we built it**

The application uses Python's standard library, SQLite and vanilla HTML/CSS/JavaScript. A replaceable local agent backend calls Gemini for text; optional OpenAI integration is separate. The program enforces scope, source, version and dependency checks around model output. Models propose; the author approves. The standard Gemini mode supports uploaded images and disables generation/editing without a paid-provider fallback.

**How we used Kiro**

We used Kiro IDE's saved specs for independent IF. The root `.kiro/specs/independent-if/` contains requirements, design and tasks; its original metadata records the fast-task workflow. The earlier worldline-text-proposal Spec records requirements-first. Kiro implemented creation and inheritance, per-line storage and workflows, asynchronous switching isolation, portrait/file ownership, multi-line restore, comparison and target-only borrowing, plus associated tests and browser steps.

Codex independently tested the implementation and found wrong-line early returns and missing restored drafts/positions. Kiro fixed those boundaries, added reference remapping and counter-examples, and later implemented comparison/borrowing and explicit download checks. The earlier local creative workflows, Gemini integration and validation/release tools were Codex work. We preserve that distinction and do not claim unsupported hooks, MCP, Crew or property-based testing. The README links concrete source and Spec files; PLAN records dated feedback and verification. No historical Git commits have been manufactured.

**Challenges**

A branch must isolate more than text: delayed replies, portraits, drafts, reading positions and restored references also need the right owner. Approval and undo must protect later edits. Another challenge was separating useful source coverage from a claim that AI understands every consequence of a story change. We expose omissions and preserve uncertainty rather than treating a model reply as an approved edit.

**Accomplishments**

Both IF creation paths, scoped proposals, comparison/borrowing and multi-line recovery are implemented. Recorded browser acceptance includes the original flow and all eleven IF phases at desktop and narrow widths, using deterministic inference. Three fictional Gemini scenarios have separate live evidence, including target-only IF edits and unchanged original/sibling lines. These results cover bounded scenarios, not arbitrary long-form creative consistency. The final unified regression count is recorded in the release's validation report.

**What we learned**

Spec-driven work made invisible boundaries concrete: which line owns a request, what a preview may write, and how a restored reference should behave. Independent counter-examples helped turn those requirements into observable protections. A trustworthy creative tool needs a clear distinction between an idea, a candidate and the author's saved decision.

**What's next**

Broader creative-quality and visual review, richer relationships and maps, and improved borrowing of source materials. Current borrowing does not copy files or portraits, does not offer proposal follow-up, and stores provenance in proposals/batches rather than inheritance rows. Book covers remain shared across worldlines. Precise pixel masks and real-time collaboration remain exploratory.

**Built with:** Python, SQLite, JavaScript, HTML, CSS, Gemini API, Kiro IDE, Codex. Optional OpenAI API integration; no third-party agent framework is claimed.

**Testing instructions:** Download the linked test-build ZIP, extract it, install Python 3.10+ and run `python launch-notebook.py --no-browser`. Open its printed address on the same computer and register a local account. No shared credentials are needed. Editing and IF comparison/borrowing work without a key. Fresh AI generation requires provider configuration; the optional deterministic fixture is explicitly labeled and is not live inference. See the English README/QUICKSTART for setup, restart, export and limitations. No public deployment is claimed.

**Links — must replace with actual verified public URLs before submission:** GitHub repository; functional test-build release asset; public YouTube video. Do not paste localhost, a local filesystem path or placeholder URLs into the submission. Kiro original screenshots can be attached after author review and redaction.

### Remaining publication / submission checklist

1. **Author confirmation:** competition registration/eligibility, creation-period and asset-rights declarations; no student verification repeat. Costume Contest already confirmed. Bonus prizes optional, currently unclaimed.
2. **Exact source review:** inspect the built ZIP and LICENSE; use only its allowlisted contents in a clean public-repository directory. Do not `git add .` in the original workspace, which also has history and competitor material. Preserve genuine present/future commits; no backdating. Curate original Kiro screenshots/chats separately and redact account details and private content.
3. **Public GitHub:** create/push the reviewed source, keep root .kiro visible, verify GitHub detects MIT, and publish the tested ZIP as a release asset. Record actual repository/asset URLs, tested archive SHA-256 and revision. These external actions have not been performed.
4. **Judge access:** verify a signed-out browser can download the test build and follow English instructions; keep access through 2027-01-29. Confirm the AI access limitation in the submission; if judges need a no-key AI experience, prepare an explicitly labeled replay route or authorized hosted option before marking this item complete. Never share a provider key in a public form.
5. **Video:** record the actual product with the English script, review labels and rights, upload publicly to YouTube, verify length and signed-out playback. Script preparation is complete; recording/upload remain pending.
6. **Devpost:** paste the English draft, complete required fields and actual links, choose Costume Contest, inspect the public preview, and only then perform the final submission with the author. Check the platform receipt/status rather than assuming a saved draft is submitted.
7. **Archive status:** update this section and any report with real URLs/receipt and completed items. `submission_ready` remains false until actual publication/access/video/submission requirements are met. No secret, author database or live-provider call is required for the local packaging steps.

作者准备新开任务处理最后步骤。本节汇总已完成事实与接下来工作，优先于下方旧的“额度不足／仅有 Spec／待连接／IF 未实现”等历史记录。保留同一工作区，不重做已通过的 IF，也不重复消耗真实模型额度。

## 当前产品与分工

- 产品：Otherworld Journal，面向原创角色及关联故事的本地创作手账；英文界面，作者内容可用中文等语言。登录／空书架、四模块、角色创作返回页、节点／阶段／素材、讨论转提案、来源覆盖、逐题澄清、Resolve／Later、明确批准、版本及依赖校验、撤销和导出恢复已有实现。
- Kiro 实质实现：独立 IF 的 Spec、创建两种入口、预览／取消、快照继承、各线数据与共创工作流、切线和异步隔离、肖像与素材归属、导出恢复、下载边界、比较／目标线借用，以及对应测试和 IF 浏览器脚本。Codex 负责既有本地流程、排错与验收工具、检查及回归；具体记录保留，不能把双方成果混写。
- 当前默认 Gemini 文字模式，密钥只在作者本机启动器／验收程序隐藏输入；不回退付费供应商。图片上传可用，Gemini 模式不提供生成／编辑。不要向聊天索取密钥，也不要重复处理已失败的学生验证问题。

## 已验收证据（保留原件）

| 项目 | 已确认结果 | 证据 |
|---|---|---|
| 统一自动回归 | 204 项通过：43 服务端、50 journal、33 IF、14 提供商、23 创作历程、41 前端；Python／JS 语法通过 | output/validation.json 与下方验收记录 |
| 后续 IF 验收工具 | 创作历程完整 26 项回归通过（含新增 3 项）；未将其他套件重新执行 | verify-live-ai.py、test_journeys.py 与下方记录 |
| 真实浏览器 | 原世界流程＋全部 11 个 IF 阶段通过，1440px／390px，推理使用本地夹具 | output/browser-validation.json，run_id=c83c866314a440f1ad5bc63bd5c92583 |
| 真实 Gemini 原世界 | 救援代价与七天后重逢两个虚构场景，批准／撤销与阶段保护已有证据 | output/live-ai-acceptance.json、output/live-ai-replay.json、output/live-ai-later-stage.json、output/live-ai-later-stage-replay.json |
| 真实 Gemini 独立 IF | 两次文字请求、16 项通过；只改目标 IF，原世界与另一 IF 不变 | output/live-ai-if.json |
| 独立 IF 离线回放 | 15 项通过，新增模型请求 0，原报告 SHA-256 匹配 | output/live-ai-if-replay.json |

这些是有边界的场景验收，不是任意作品质量保证。不要将模型上限／提示字符数当实际 token 用量；不要将原始模型“已更新”措辞当作程序已批准。验证报告的 submission_ready 仍为 false，发布／提交尚未完成。

## 新任务按此顺序完成

1. **交付差距复核**：先读本节、README、SOFTWARE、KIRO_TEMPLATE、AGENTS 及当前文件，核对最终官方提交要求、选定类别、截止时间和可供评委访问的形式。现有应用为本地 Python／SQLite，公开访问／部署方案尚未确认；不能假定公开部署已完成或把本机链接当成公开体验链接。只处理真实交付阻断，不因历史措辞重做已完成能力。
2. **干净交付与最后验证**：核对依赖、启动与重启说明、README／QUICKSTART、模型配置、错误提示；检查打包清单与 provenance（build-release.py 仍有 partial IF 的旧表述）、开源 LICENSE（当前根目录未见）、.gitignore 和根目录 .kiro。最终整理后跑统一验证器并实测干净解压启动，刷新准确计数（不能把先前 204＋新增定向测试说成已统一运行 207）。无影响的新改动不反复跑真实模型；真实报告与作者 data.db／原件／密钥不打入公开包。
3. **Kiro 使用证明与公开源码准备**：在 README／现有交付说明中写具体的 Spec→代码→测试→Codex 反馈→Kiro 修复过程，引用实际文件与验证结果；保留 .kiro/specs、真实 Kiro 对话／截图／录屏及可追溯 Git 记录，不伪造过去提交、不将普通示例测试称作 PBT。检查时未发现配置的 Git remote，公开仓库尚未创建／推送；不要误报链接。公开前审查拟发布内容，不包含私密作品或凭据。
4. **演示材料**：准备可复制的虚构演示作品、英文讲解／录屏脚本与关键画面。围绕建书／角色→创作提案→批准结果→独立 IF／比较借用→源线不变展示价值，同时说明 Kiro 的具体作用。视频时长、平台与可见性按当时核实的官方要求；不把完整自动测试输出当产品演示。
5. **Devpost 文案与提交预检**：准备英文简介、问题与价值、功能、技术、Kiro 用法、分工、限制和运行说明；核对仓库／体验／视频链接、许可、参赛类别及所需信息。先形成可审阅成品，再处理实际公开或最终提交；本轮交接不等于用户已完成这些外部动作。
6. **最终状态归档**：每一项写清已完成／待作者操作／阻塞，更新本 PLAN 与验收报告；只有发布与提交清单实际满足才调整 readiness。保留本轮与 Kiro 的真实贡献证据。

## 需如实披露的现有限制

- 借用不复制文件／肖像、不支持该提案追问、不写入 wl_inheritance（提案／批次保留来源，后续比较可能按名称匹配）。
- 封面整本共用；不带世界线的旧下载链接保留账号级兼容，显式线下载才按线验证。
- 项目包中的旧任务／提案／批次历史作为只读来源，不直接重放旧撤销；像素蒙版、地图、实时协作等仍为保留想法。
- 三个真实虚构场景与已记录浏览器阶段已验收；其他模型／长篇语义／所有页面视觉不作无限保证。跨线复杂语义适配不能冒称已经自动推理解决。

## 开始新任务可粘贴

“继续 Hackathon 的最终交付与参赛准备。先读 PLAN.md 顶部《最终交付任务交接》及当前主文档，沿用已通过的 IF、浏览器和真实 Gemini 验收，不重做或重复调用模型。依次完成交付差距复核、干净源码与许可／启动验证、Kiro 使用证明、公开仓库准备、英文演示与 Devpost 材料。先把本地成品做完整，再处理实际公开／提交。保持真实分工与限制记录，每轮更新 PLAN.md。”

---

## 独立 IF 真实 Gemini 与零调用回放通过（2026-12-03，历史验收记录）

- 作者普通终端执行 `python verify-live-ai.py --scenario independent-if --output-tokens 2400`，真实 Gemini 两次文字请求后 PASS。已读取 output/live-ai-if.json：scenario=independent-if，status=succeeded，acceptance_status=passed，16 项检查均为 true；提示长度分别 10,813／11,349 字符，每次最多 2400 输出 tokens，无实际 usageMetadata，不能当作实际 token 用量。
- 已人工审阅五项实际修改：现代快递员人物档案、车站银色车票规则、梗概、正文及末班车场景都体现错过末班车、魏等到早晨、银色车票预留早班车；规则仍明确无魔法，正文保留出发前车站原句。没有新增对象或不必要问题。该单一英文场景已通过，不泛化成任意作品的模型语义保证。
- 检查证明本场景请求上下文未含原世界／另一 IF／无关手账标记；确认前未写、提案只列在目标 IF、批准内容保存到目标线、早期场景未变、撤销恢复完整快照，原世界与另一 IF 在各阶段均不变。模型 reply 的“已更新”属于候选解释，不代替程序批准状态。
- Codex 执行 `python verify-live-ai.py --replay output/live-ai-if.json`，15 项应用检查均通过，新增模型请求 0。回放报告 output/live-ai-if-replay.json 的 source_sha256=4be4a839370f07bf8c1500286b942571d24d74ad64fc09ae3724c2991195fd04，与原真实报告一致；原件未改动，回放使用新临时库及重映射 ID。
- 当前已具备 Kiro IF 实现、204 项统一自动检查、后续新增验收工具的 26 项定向回归、完整 IF 浏览器流程、真实 IF 单场景及零调用回放证据。下一阶段转入最终交付检查／Kiro 使用说明／干净源码与公开仓库／演示视频／Devpost 准备；尚未完成发布与提交，不将 submission_ready 改为 true。借用文件／肖像、续问、继承来源记录及整本封面等已记录限制继续如实披露。
- 本轮 Codex 未读取密钥、未访问作者 data.db、未新增真实模型调用；两次真实请求由作者刚才在普通终端完成。

## 独立 IF 真实 Gemini 验收入口准备（2026-12-03，后续通过见上）

- 用户要求继续 IF 内真实 Gemini 验收。Codex 扩展 verify-live-ai.py，新增 `--scenario independent-if --output-tokens 2400`。使用临时数据库创建古风原世界、现代车站 IF、另一条 IF 与无关手账；各自放不同排除标记，在模型调用前检查上下文不含其他线／手账标记。作者仍在普通终端隐藏输入密钥，不在聊天提供；本轮 Codex 未使用密钥或调用真实模型。
- 场景：现代 IF 中林澈错过末班车，魏陪她等到早晨，银色车票预留早班车座位；要求仅更新人物介绍、车站规则、梗概、正文和当前场景五处。验证完整来源、确认前不写、早期场景保护、目标线提案归属、批准保存、撤销精确恢复、原世界与另一 IF 始终不变。语义检查为保守英文场景检查，不冒充任意故事质量保证。
- 硬上限两次真实文字请求（包括纠错），每次最多 2400 输出 tokens；提示字符数及上限不等于实际 token 消耗。不生图、不付费供应商回退、不访问作者 data.db。若上下文排除标记出现，在真实 provider 调用前终止；超时取消任务，不应用作品。
- 独立报告 `output/live-ai-if.json`，重复运行前按内容哈希保留前次原件；不覆盖已有两个真实场景报告。`--replay output/live-ai-if.json` 使用全新临时库与 ID 映射，默认写 `output/live-ai-if-replay.json`，新增模型调用为零。统一验证器增加 real-provider-if 独立状态，未运行时为 not_run。
- 新增三项测试已通过：模拟推理的真实 HTTP 任务→提案→批准／撤销→离线回放全链；故意污染上下文时真实 provider 零调用；漏字段／错误创作决定／改早期场景反例。首次测试暴露固定 fixture ID 在同库回放冲突，已改为新建独立 ID 并在回放映射，复测通过。Python 语法、CLI help 检查及完整 test_journeys.py 26 项回归均通过；其他未受影响的套件未重复执行，原 204 项为此前结果。这只是工具验证，不能标为真实 IF Gemini 已通过。
- 下一步作者执行 `python verify-live-ai.py --scenario independent-if --output-tokens 2400`，隐藏输入密钥并选择默认模型。收到报告后先核对失败检查及实际提案；需要时零调用回放，不未经检查反复请求模型。Kiro 的 IF 产品实现归属不变，本轮只由 Codex 增加验收工具。

## 作者普通终端 IF 浏览器完整流程通过（2026-12-03，后续验收入口见上）

- 作者运行 `python test-browser.py`，终端回显 PASS；已读取实际报告 output/browser-validation.json：checked_at=2026-12-03T09:27:02.867Z，run_id=c83c866314a440f1ad5bc63bd5c92583，status=passed，inference=local-fixture。
- 已确认报告含原世界 7 阶段及全部 11 个 IF 阶段：Switch World 预览取消、创建继承、肖像、编辑切线、Change a Decision、IF 提案批准撤销、重开、390px 菜单／对话框／比较面板、迟到回复隔离、比较借用、最终原世界不变。桌面 1440px 与窄屏 390px 均覆盖。此结果覆盖下方当前执行环境 browser-launch blocked 的最新验收状态；历史失败保留用于追溯，不再作为未验收理由。
- 当前证据：204 项自动测试通过＋真实浏览器上述流程通过。模型推理为本地固定夹具，没有新增真实模型调用，不代表 IF 内真实 Gemini 质量已通过，也不是所有页面的全面人工视觉审查。
- 已同步 README、KIRO_TEMPLATE 与统一报告的浏览器证据，未重复运行已通过测试、未触碰作者数据库或密钥。下一步是限定成本的 IF 真实模型验收（需准备单独场景和报告，不能把现有原世界 verify-live-ai 场景冒充 IF），随后复核提交材料、公开仓库与 Kiro 真实贡献说明。借用不复制文件／肖像、不支持追问、不写 wl_inheritance，封面整本共用等现有限制保留；整体 submission_ready 仍为 false。

## Codex 复验下载与跨 IF 比较／借用（2026-12-03，后续浏览器通过见上）

- 实际运行统一验证 `python verify-project.py`，正常退出：43 服务端、50 journal、33 IF、14 提供商、23 创作历程／上下文、41 前端，共 204 项通过；Python AST、journal-workspace.js 与 test_browser.cjs 语法通过。比较只读、借用待批／采纳／撤销、来源不变、过期比较及错线下载等新增测试均执行通过；不是采用 Kiro 只读审查的 PASS 代替运行。
- 实际尝试 `python test-browser.py`：依赖 ready，但 Edge 在 browser-launch 阶段退出，`Target page, context or browser has been closed`；本次未进入页面，IF 步骤均未运行。报告 output/browser-validation.json 状态 blocked，run_id=2c757e9c03254eba8da8624bfc6e5a04。先前浏览器报告原字节已按内容哈希另存为 output/browser-validation-before-kiro-compare-*.json，不抹去作者此前普通终端的核心浏览器通过证据。
- 下一步作者在普通 PowerShell 进入项目目录执行 `python test-browser.py`；成功报告必须包含 if-switch-world-preview-cancel、if-switch-world-create、if-portrait、if-edit-and-switch、if-change-decision-create、if-proposal-approve-undo、if-reopen、if-narrow-layout、if-late-result、if-compare-borrow、if-origin-unchanged，不能拿旧核心流程 passed 冒充 IF 专项验收。失败时交回报告中的 step／reason 及实际截图定位。
- Codex 本轮只修订统一验证器中已经过时的剩余项描述（不再将比较／借用写成未实现）并同步文档；未代写 Kiro 的新功能。output/validation.json 的自动检查 passed，浏览器 blocked，submission_ready=false。
- 仍需 IF 内真实模型质量（本次为 0 真实模型调用）；借用暂不复制文件／肖像、不写 wl_inheritance，后续比较按继承或名称匹配；借用提案不支持追问；书籍封面整本共用。以上限制不能因 204 项通过而被省略。

## Kiro 新会话：IF 浏览器验收脚本、下载边界、跨 IF 比较／借用（2026-12-03，代码与测试已写，未运行；后续复验见上）

- 本节为 Kiro 在新聊天中的工作，接续下方 Codex 195 项复验记录，未覆盖已有实现，未恢复旧 IF 保护。本轮只用文件工具；会话开始时误发一次终端命令 `echo skip`，未读写文件、数据库或密钥。没有调用真实模型，没有读取作者数据库或密钥，没有安装或部署。以下检查都未执行，不能记为通过。
- **浏览器 IF 验收脚本**（test_browser.cjs，复用 test_browser_server.py 的临时库与本地推理夹具）：原世界流程之后依次检查 Switch World 预览与取消（不建线）、Switch World 创建（继承身份与肖像，世界观与正文重新发展，肖像走 IF 路由并实际加载）、IF 编辑后切线（先保存，原世界不变）、Change a Decision（分歧说明，原文仅作参考场景）、IF 内提案批准与撤销、重开回到上次的线及该线阅读位置、390px 下世界线菜单／IF 对话框／比较面板不溢出、切线后迟到的原世界聊天回复不进入 IF 且保留在原线、比较与借用、原世界快照与肖像字节不变。夹具新增：消息含 `LATE-RESULT` 时延迟 1.5 秒；聊天推理接受位置参数 history（原夹具未覆盖聊天）。失败报告记录 `step`。这些仍是模拟推理的浏览器行为验收，不代表 IF 内真实模型质量。
- **窄屏布局**：≤700px 时世界线菜单改为在整条顶栏下方展开并限制在视口内，IF 对话框内边距缩小。属于本轮 Kiro 的界面调整，待浏览器复验。
- **下载边界**：`/api/imports/<id>/download` 带 `worldline_id` 时，文件必须属于该线（错线 409，其他手账的线 403，畸形 400）；不带线的旧链接仍只校验账号（兼容保留）。前端渲染的下载链接改为带当前线（`importDownloadUrl`）。
- **跨 IF 比较／借用**（SOFTWARE.md §4.1）：作者在新的 Compare IFs 页签中自选来源与目标。`GET /worldlines/compare` 只读，按继承来源（兄弟 IF 通过共同来源匹配）或同名配对，标注相同／不同／仅来源／仅目标，并说明差异不是错误。`POST /worldlines/borrow` 只在目标线生成一份待批提案，来源线和目标线在批准前都不写入；场景引用改指目标线对象，同批新建的对象自动加依赖，无对应对象的引用剔除并列为未决；比较后来源或目标变化则拒绝（409）。之后沿用原有提案链路：目标版本校验、依赖、错线拒绝、撤销保护。不复制肖像与文件，提案中会说明。借用提案不提供追问续写，需重新比较。
- 测试（已写未跑）：test_worldlines.py 新增 5 项（下载边界、比较只读与匹配、借用全流程含批准／撤销、各类拒绝含过期版本、目标版本过期与肖像说明）；test_frontend.cjs 新增 4 项。
- 交 Codex 执行：
  - `python -W error::ResourceWarning test_worldlines.py`
  - `python -W error::ResourceWarning test_server.py`
  - `python -W error::ResourceWarning test_journal.py`
  - `node --test test_frontend.cjs`
  - `node --check journal-workspace.js`
  - `python verify-project.py`
  - 作者普通 PowerShell：`python test-browser.py`（报告 output/browser-validation.json；IF 窄屏失败截图 output/browser-if-mobile-failure.png）
- 仍未完成：上述检查未运行；IF 内真实模型质量；借用不复制肖像／文件，也不写入 wl_inheritance（来源记录在提案与批次中，之后的比较按名称匹配）；书籍封面整本共用。整体 submission_ready 仍为 false。

## Codex 复验及新 Kiro 会话交接（2026-12-03）

- 已执行完整 `python verify-project.py`，正常退出：43 服务端、50 journal、28 IF、14 提供商、23 创作历程／上下文、37 前端，共 195 项通过，Python 与 journal-workspace.js 语法通过。报告为 output/validation.json。本轮没有新真实模型调用、没有访问作者数据库，也没有重跑浏览器；报告中的浏览器／真实提供商结果来自保留的历史证据，不能冒充 IF 专项验收。
- 上轮三个复现已有新增 HTTP 反例并通过：错线任务查询／取消、图片 GET／discard／use／undo、提案／批次提前返回与追问去重均拒绝且不改状态；导出恢复保留原世界及 IF 草稿／位置并映射对象引用，错误位置拒绝且事务回滚。旧 189 项报告为修复前证据，保留，不覆盖。
- 用户希望另开 Kiro 聊天，可在同一 Hackathon 工作区用现有 independent-if Spec 接续。旧聊天保留为真实使用证据；新聊天先读 AGENTS、README、PLAN 顶部最新记录、SOFTWARE、KIRO_TEMPLATE、当前源码及 Spec，不把旧文档中的 IF 保护／未实现状态当作当前事实，不重做已通过实现。
- 下一阶段：Kiro 补充真实浏览器 IF 验收脚本，复用 test_browser.cjs／test_browser_server.py／test-browser.py 的临时库和本地推理夹具，覆盖两个入口、预览取消、继承、编辑与切线、重开、肖像、IF 内提案批准撤销及原世界不变，含窄屏与迟到结果。由 Codex／作者执行；不把模拟模型的浏览器结果写成真实 IF 模型质量。
- 仍未完成：跨 IF 比较／借用。保持作者明确指定来源与目标、比较不自动修正差异、借用只对目标形成待批提案且来源不变；不得在新会话丢失此既定目标。文件下载旧入口仅校验账号，显式按线下载的行为及客户端绑定仍需核对；书籍封面整本共用，不能描述成按线独立。整体 submission_ready 继续为 false。

## Kiro 修复三处 IF 缺口（2026-12-03，代码已写，测试未运行；后续复验见上）

- 本节为 Kiro 工作，下方 Codex 验收记录与证据未改动。以下检查均未执行，不能记为通过。
- 统一规则：任务、提案、采纳批次、图像候选等按线记录，在任何读取、写入或提前返回之前，先核对请求中显式给出的线（JSON body 或查询参数 `worldline_id`）。错线返回 409，且没有副作用。未写线的旧请求（含图片 `<img>`、书架封面）保持兼容，按记录自身所在的线执行。新增 `API.require_caller_line`。
- 缺口 1：`API.task` 的 task_id 分支在查询与取消前先核对线；追问请求的 request_id 去重提前返回分支同样核对。
- 缺口 2：`image_api` 将检查移到 discard、use、undo 之前，图片 GET 也核对显式线。同类排查：提案的 issue／answers／edit／reject／apply 及“已采纳”提前返回、采纳批次的 undo 及“已撤销”提前返回，均已加检查。
- 缺口 3：恢复时还原原世界及各 IF 的草稿与阅读位置。草稿中的 `target_character_id`、`node_id` 重映射到新 ID；归档中不存在的引用清空，节点限定草稿退回整线范围；归档位置无效时拒绝恢复，并且不新建手账。
- 前端：防抖的答案保存在安排时绑定线。
- 新增 test_worldlines.py 共 6 项 HTTP 反例：任务查询／取消、图片 GET／discard／use／undo、提案与批次各动作（含提前返回）、追问 request_id 去重、恢复草稿／位置／引用、无效归档位置。
- 待 Codex 执行：`python -W error::ResourceWarning test_worldlines.py`，然后按改动范围回归 `test_journal.py`、`test_server.py`、`node --test test_frontend.cjs` 及统一验证器。
- 仍未覆盖：导入文件下载 `/api/imports/<id>/download` 只按账号校验，不按线校验（文件内容不含线信息，属于旧接口兼容）；IF 真实浏览器与真实模型验收；跨 IF 比较／借用；封面整本共用。

## Codex 验收 Kiro IF：189 项通过，额外复现仍有缺口（2026-12-03，当前接续点）

- 实际执行：基础服务 43、journal 50、独立 IF 22、提供商 14、创作历程／上下文 23、前端 37，共 189 项通过；根目录 Python AST 检查及 journal-workspace.js 语法检查通过。不是仅阅读 Kiro 的完成说明。
- 真实回复的离线回放：救援、三阶段重逢及复杂压力回放均通过，新增报告为 output/kiro-if-rescue-replay.json、output/kiro-if-later-stage-replay.json、output/kiro-if-stress-replay.json；原真实报告未覆盖，新增模型请求为 0。该结果验证原世界回归，不冒充 IF 真实模型验收。
- Codex 仅补了验证基础设施：verify-project.py 增加 test_worldlines.py；build-release.py 将该测试加入源码清单。未代写 Kiro 的 IF 功能。
- **额外复现 1：跨线任务查询／取消未拒绝。** 在临时数据库创建原世界 queued 任务，从同本书 IF 发送 GET journal/tasks/{id}?worldline_id={if_id} 与 POST journal/tasks/{id}/cancel（body.worldline_id={if_id}），都返回 200，原世界任务变成 cancelled。API.task 的 task_id 分支仅检查 notebook_id，未核验调用线。这不涉及跨账号，但违反已约定的同本书世界线隔离。
- **额外复现 2：跨线图片丢弃未拒绝。** 创建原世界 reference 候选后，从 IF POST journal/images/{id}/discard（body.worldline_id={if_id}），返回 200、候选变 discarded。image_api 的 discard 在行归属检查之前提前返回；GET 图片也需核对显式调用线，不能只修 use／undo。
- **额外复现 3：导出恢复丢失 IF 草稿与阅读位置。** IF 写入 draft.message='Unsaved IF plan' 和 position={panel:'body',scroll:123}，导出 ZIP 再恢复返回 200，但新 IF 的 draft 和 position 都是 {}。导出已包含 wl_drafts／wl_positions，restore_archive 未恢复；原世界对应两类状态也应同时核对。需处理关联 ID 重映射，不能直接复制旧对象 ID。
- 下轮发给同一 Kiro 会话：修复上述三处并添加真实 HTTP 反例回归；检查任务 GET／cancel、图片 GET／discard 与其他早返回分支，保留未带线的旧入口兼容策略但显式错线必须拒绝，且不得产生副作用；完善恢复的草稿／位置及引用映射，更新 Spec 实际状态。Kiro 修复后 Codex 跑针对性测试，再按改动范围回归。
- 还需真实浏览器 IF 菜单／创建／肖像／切线验收与 IF 内真实模型质量；跨 IF 比较／借用未实现。书籍封面目前整本共用，不能将其描述为按线隔离。现有全绿测试没有覆盖上述缺口，不能标记完整 IF 完成或整体可提交。
- 本轮所有 HTTP 测试和附加复现只用临时 SQLite／模拟提供商；未访问作者 data.db、密钥或真实模型，未改变浏览器或系统设置。

## Kiro 独立 IF 全链隔离实现（2026-12-03，代码已写，测试未运行；后续验收见上）

- 本节为 Kiro 本轮工作；以下 Codex 记录与真实验收证据未改动。所有检查尚未执行，不能记为通过。
- 设计更正：原世界只保留一套正式数据（notebooks、characters、worlds、journal_nodes、journal_asset_meta 及不归属 IF 的 imports）；不再写 origin 的 wl_body 副本，旧副本保留但不读取。IF 使用 wl_body／wl_characters／wl_worlds／wl_nodes／wl_asset_links／wl_drafts／wl_positions；wl_import_owner 记录 IF 自有文件，wl_inheritance 记录继承来源。未修改 imports、journal_nodes 结构，避免破坏现有定位插入。
- 后端（journal_core.py、server.py）：统一 resolve_line 处理 NULL、origin 别名与实际原世界 ID，旧 NULL 记录只属原世界；节点、素材元数据、草稿、阅读位置、聊天、任务、提案、回答、Resolve／Later、采纳批次、撤销、图像候选均按线读写，任务与提案固定使用保存时的线；从其他线发起的追问、候选操作被拒（409）。IF 内开放 create_character／create_world／create_node、讨论转提案，保留 context_policy、来源覆盖、_coverage／_execution／_journey_id、派生依赖、旧提案采纳前重新校验及纠错次数预算。创建 IF 采用服务端预览＋确认，确认带 expected_source_version，来源改动后拒绝；两种入口可选人物、世界观、场景、素材，原文只作“参考场景”，继承素材标为 reference。IF 保存为单一事务，先验证再写入，拒绝占用原世界或其他线的 ID。上传按线归属，解除引用只在无线使用时删除原件。IF 肖像、聊天（读取与记录均限当前线）、文本导出按线。导出 v2 含各线表与肖像，恢复重映射线、来源线、人物、世界观、场景、文件、所有权、引用、来源记录、消息与图像；v1 包仍可恢复。
- 前端（index.html、journal-workspace.js）：删除 japi、refreshJournal、sendAiMessage、uploadFilesToNb、applyPendingPortrait 中的 IF 临时保护，改为请求绑定当前线，防抖草稿／位置在安排时绑定线。切线先保存，失败保留当前线与编辑；切线生成新的 currentNb 对象，旧线迟到结果被丢弃；切线后恢复该线聊天、journal、位置与运行中任务，重开恢复上次的线。IF 创建对话框显示来源、继承、重新发展、可能不再适用项与说明，取消不发创建请求。
- 新增 test_worldlines.py（22 项），test_server.py 替换无效的取消测试，test_frontend.cjs 用 8 项 IF 行为测试替换已失效的保护测试。
- 待 Codex 执行：`python -W error::ResourceWarning test_server.py`、`python -W error::ResourceWarning test_journal.py`、`python -W error::ResourceWarning test_worldlines.py`、`node --test test_frontend.cjs`、提供商与创作历程测试，以及 Python／JS 语法检查。若 Codex 先前为 IF 临时保护写过测试，这些测试会因保护已移除而失败，应改为验证新行为。
- 未完成／未验证：真实浏览器的 IF 菜单、对话框与肖像视觉验收；IF 内真实模型行为；跨 IF 比较与借用任务；书籍封面仍为整本共用。本轮 Kiro 两次误调用终端仅执行 `echo skip`，未读写文件、数据库或密钥。

## 真实三阶段 Gemini 验收与引用依赖保护（2026-12-03）

- 作者执行 `python verify-live-ai.py --scenario later-stage --output-tokens 2800`，真实 Gemini 返回 succeeded／PASS：共两次文字请求，提示长度 10,970／11,470 字符，每次输出上限 2800 tokens；没有精确 usageMetadata，不能将上限或字符数当成实际 token 消耗。本轮 Codex 未读取密钥、未增加模型调用。
- 已人工核对原始提案：人物档案保留救援前蓝眼与救援后金色左眼、记忆保留，追加七天后道歉使左眼恢复蓝色；世界规则追加逆转条件，梗概与正文追加重逢结果；新场景引用人物、既有规则及救援后场景，两个早期场景未改动。原始报告 `output/live-ai-later-stage.json` 的 14 项检查全部通过，含确认前不落盘、批准保存与撤销恢复。此为第二个真实虚构场景，仍非任意长篇／任意创意的一致性保证。
- 原始回复的五处 depends_on 全为空：全量批准内容一致，但只选新场景时缺少对同批人物／规则修改的依赖保护。已在本地校验中从新场景 refs 与本批已有对象更新推导依赖；审批先重新校验再检查选项，因此旧待批提案也不能绕过。该规则只覆盖明确引用，未声称能从正文推导所有语义依赖，未选中的正文／梗概仍按部分批准语义保留原文。
- 真实报告原字节保留，使用 `--replay output/live-ai-later-stage.json --report output/live-ai-later-stage-replay.json` 在临时数据库复核；新增检查新场景派生依赖与单选场景拦截，随后全量批准、两个旧场景不变及撤销恢复。离线回放不新增 Gemini 请求。回归覆盖模型漏依赖、旧提案漏依赖以及部分选项失败时不写入。
- Kiro 独立 IF、其他页面视觉／交互与更广泛模型质量仍待验收；本次不把两个真实场景通过写成整个项目已可提交。
- 修复后 160 项自动回归全部通过（43 服务端、50 journal、14 提供商、23 创作历程／上下文／验收、30 前端），Python／JS 语法通过；三阶段真实回复的 16 项离线回放全部通过，复杂联动压力回放通过，统一报告已识别两个真实场景及其回放。核心浏览器通过证据保留；本次未额外启动受限浏览器，也不声称增加了视觉验收覆盖。

## 复杂 AI 联动与阶段保护验收（2026-12-03）

- 重新审阅已有真实 Gemini 回复：五处修改覆盖人物档案、禁术规则、救援后场景、梗概和正文；保留救援前蓝眼设定，将金色左眼及保留记忆限定到救援后，并保留哥哥的台词作为误解。本轮没有新增 Gemini 请求，没有读取密钥或作者数据库。
- 强化单场景检查：除修改路径外，明确检查四个受影响模块都体现“金色左眼”“保留记忆”，正文与场景中的哥哥台词仍为误解；加入错误颜色、记忆丢失、否定保留、把台词当事实等反例，避免仅覆盖路径就判通过。这些是英文虚构素材的保守文字检查，不能充当任意故事的语义证明。
- 新增 `python verify-live-ai.py --replay output/live-ai-acceptance.json --stress`：将真实回复重新经过任务／上下文／提案链路；验证漏选依赖拦截、部分批准与精确撤销、完整联动保存、重复应用、拒绝后不可写、手改导致提案过期、撤销不覆盖后续章节。报告 `output/complex-ai-validation.json` 绑定原报告 SHA-256。
- 第三阶段应用测试：基于已批准的救援后金眼状态，使用明确标记的人工构造回复增加七天后重逢／恢复蓝眼的阶段；确认模型上下文读取最新已保存事实、预览不落盘、两个已有场景不变、四处状态追加、新场景引用正确、两次撤销逐层恢复。此项验证应用联调，不记为 Gemini 能生成第三阶段。
- 已准备独立真实场景命令 `python verify-live-ai.py --scenario later-stage --output-tokens 2800`：本机隐藏输入密钥，总计最多两次文字请求（含纠错），每次输出最多 2800 tokens，不生图、不自动回退付费服务。新报告单独写 `output/live-ai-later-stage.json`，旧真实报告保留。当时真实第三阶段尚未执行；后续通过结果与修复见本文件最新记录。
- 只修改验收工具、相应测试和记录，未将测试提示语当成产品功能，也未修改／冒认 Kiro 的 IF 实现。已通过的浏览器核心流程证据继续保留，不因本轮离线检查重新启动受限浏览器。
- 本轮统一回归 159 项通过：43 服务端、50 journal、14 提供商、22 创作历程／上下文／验收反例、30 前端；另有 Python／JS 语法检查、已有真实回复 16 项离线检查及复杂压力回放通过。真实第三阶段命令已用人工构造响应测试其隐藏输入、单次调用、场景校验、审批与撤销路径；未将该模拟结果写入真实第三阶段报告。仅无凭据 DNS 查询确认当前执行环境仍为 gaierror 11001，未为排查网络消耗模型额度。

## 核心浏览器验收通过（2026-12-03）

- 作者普通 PowerShell 复验报告 checked_at 为 2026-12-03T07:22:55.394Z，run_id 为 ccac05d4460a4403af7c900884e9438a，status 为 passed。真实浏览器已完成空白起步、提案预览、关联规则与场景确认保存、回到角色、重新打开作品、390px 窄屏布局及撤销，未捕获到未处理的页面异常。
- 本轮使用真实浏览器、HTTP 与临时 SQLite，模型推理为明确标记的本地固定响应；没有新增 Gemini 请求，也未访问作者数据库。此前窄屏溢出已通过本次真实复验，启动脚本结果回显亦已确认。
- 此结果覆盖上述核心流程，不代表全部页面视觉与交互均已验收。剩余工作仍包括更多创作场景的真实 AI 质量、其他浏览器流程与视觉检查、Kiro 独立 IF、公开仓库／演示视频／竞赛材料；不能标记整个项目可提交完成。

## 浏览器验收反馈与修复（2026-12-03）

- 作者在普通 PowerShell 执行 `python test-browser.py` 后终端未回显结论，但本地报告（checked_at: 2026-12-03T06:20:43.561Z）记录 interaction 阶段失败：Mobile layout must fit the viewport。按脚本执行顺序，空白起步、提案预览、确认保存、回到角色及重新打开作品已执行到断言之后；390px 横向溢出阻断后续撤销检查，不能记为全流程通过。
- 调整窄屏顶部工具栏换行、标题伸缩与状态文字折行，并约束手账容器宽度、允许页面标签换行。布局修复尚待作者普通终端的真实浏览器复验，不能以静态 CSS 检查代替。
- Python 启动器显式捕获并转发 Node 标准输出及错误；要求 Playwright 探测真实输出 ready；为每次执行生成 run_id 并核对报告，旧报告、缺失报告、子进程异常退出均不能显示通过。布局失败会记录越界元素并保存 output/browser-mobile-failure.png，便于直接定位。
- 本次启动器正常／失败／缺失报告／过期报告四条模拟验证通过；真实启动检查已确认终端能回显错误和报告路径。本执行环境仍在 Edge 启动阶段受阻，报告会更新为本次 blocked；不覆盖上述作者终端已进入页面的事实。无真实 AI 请求，未访问作者数据库。

# 项目计划与实时待办

最后更新：2026-12-03。本地原世界工作流已扩展到角色创作主页、关联场景／阶段、从讨论转提案、新建世界规则和场景候选、上下文选择与来源覆盖报告，以及原有采纳／撤销／恢复机制。作者在正常终端已获得真实 Gemini 联动提案；该单一救援样例经修正校验规则后离线回放通过。更广泛的模型质量与完整浏览器验收仍未完成。独立 IF 由 Kiro 部分实现，额度中断后仍未完成隔离；当前 UI 对 IF 的不完整 journal／AI／素材／肖像路径加保护，不能当作 IF 已完成。整体仍非可提交完成状态。

## 作者真实 Gemini 结果与零调用回放（2026-12-03，覆盖下方先前网络阻塞状态）

- 浏览器检查入口补充：作者普通 PowerShell 找不到 npm，此前直接建议 npm install 不适用于该终端。新增 `python test-browser.py`，复用已安装 Node／Playwright，不下载依赖、不修改系统 PATH、不调用真实 AI。依赖探测通过；另模拟 PATH 中没有 node 且不允许包发现，确认已验证的本机运行时提示仍能定位依赖。本机路径提示不入 Git 或源码包，失效时回到安装包发现。README／QUICKSTART 与源码包清单同步；这只是修复测试入口，不代表浏览器验收已通过。

- 作者在正常 Windows PowerShell 运行验收程序，实际 2 次文字请求后任务 status=succeeded，返回 5 项修改：人物介绍、禁术代价规则、救援后节点、梗概、正文。无额外澄清问题，哥哥对白作为误解保留，来源完整，确认前作品未变化。由此确认该终端的 Gemini 连接可用；先前 Codex 执行环境的 DNS 失败不能当作作者机器／密钥失效。
- 唯一旧检查失败是 earlier_stage_preserved：原规则禁止任何人物介绍更新，把“保留救援前蓝眼＋追加明确标注的救援后金眼”误判为破坏历史。已改为检查旧事实逐句保留、追加状态有明确救援后标记，同时继续禁止改救援前节点、改角色姓名、丢弃旧事实或删除正文的早期状态；新增正反例回归，不通过简单删除检查来获得通过。
- 真实回复原件 output/live-ai-acceptance.json 保持不变。新增 --replay 离线入口，将该记录的提案放入相同虚构资料的新临时数据库，重新校验、明确采纳、验证早期节点未改、整批撤销并比对完整快照。output/live-ai-replay.json 的 12 项检查通过，additional_provider_calls=0，附原报告 SHA-256；统一验证器仅在校验值匹配时认可该回放结果。
- 此后没有再次请求 Gemini，未索取或使用密钥。作者已有的 2 次调用是本次唯一的真实模型调用，未返回实际 usageMetadata，不伪造 token 统计。
- 本轮完整本地回归：43 基础服务＋50 journal＋14 提供商＋17 创作旅程／检索／阶段校验＋30 前端，共 154 项通过，另有 Python／JS 语法检查。真实回复的离线回放 12 项检查单独记录，不与单元测试数量混算。验证报告 real-provider 为该样例 passed，浏览器仍 blocked，submission_ready 仍为 false。
- 原始模型 reply 自称 “I have updated”，但这只是未采纳提案。已让待确认任务摘要／角色返回页依据程序保存状态展示，而非模型自述；新的讨论记录使用“Prepared ... proposed changes ... until you approve”，AI 原解释仍在提案解释区保留，明确不是保存确认。新增保存状态回归。
- 单一真实样例的结构化联动和离线应用／撤销通过，不代表其他作品语义、所有阶段演变或全部 UI 已验收。浏览器和独立 IF 的剩余项不因本次通过而消失。

## 真实服务与浏览器再次验收（2026-12-03）

- 用户授权使用其提供的免费 Gemini 密钥，要求节省用量。密钥仅通过隐藏输入进入测试进程，不写入源码、命令参数、文件或报告，不在文档重复。测试仍只用临时数据库中的虚构作品，不访问作者 data.db。
- 验收程序增加硬上限：总计最多 2 次模型文字请求（纠错也计入），每次最多 2400 输出 token；不调用图片、不使用付费回退，不先做额外模型连通测试。非交互 stdin 入口拒绝可能回显的终端输入；本次实际使用隐藏 getpass 输入。
- 实际进行了 1 次模型请求尝试，提示为 10,259 字符；未收到提供商响应，未进行第二次模型请求，未得到 usageMetadata，不能报告实际 token 用量或确认密钥有效。任务错误为无法连接 Gemini。
- 随后不带密钥的诊断显示 Google API 域名 DNS 解析失败（gaierror 11001）；TCP 建连与无凭据 HEAD 也停在域名解析。此为当前执行环境的网络阻塞，不据此认定密钥错误、免费额度耗尽或模型语义失败。记录在 output/live-ai-acceptance.json，acceptance_status 为 blocked。
- 浏览器真实检查也再次尝试：Playwright 启动 Edge 仍提前退出；内置浏览器控制连接恢复，但访问隔离测试服务的 127.0.0.1 页面超时（ERR_CONNECTION_TIMED_OUT），未进入应用。因此仍不能记录 DOM／视觉验收通过，亦未使用真实模型测试页面。
- 改进 Gemini 适配器的安全诊断，区分 DNS、运行环境拒绝联网和超时，不回显原始异常正文／密钥。提供商契约测试本轮 14 项通过，相关验收脚本语法通过；未声称本轮重跑全部项目测试。统一验证器现在读取已执行的真实验收报告，不再将本次尝试误记为 not_run。
- 恢复条件：执行环境可解析并连接 Google API，以及浏览器能访问本地服务后，才继续真实模型与界面验收；不为排查环境而反复请求模型或变更作者系统网络／安全设置。

## 当前实施与交付检查（2026-12-02）

### 已落地的本地改造（Codex）

- Continue creating 作为新书默认返回页；从已保存资料展示人物介绍、关联事件／阶段、变化原因／未决想法、有关规则与原件。发展关系、写场景或发展某一时刻可带着对象进入本次任务。它不是模型生成的虚构总结，阶段记录也不声称具有自动历史版本能力。
- 保存的讨论可以显式转成提案；后端读取授权对话，拒绝客户端注入别本书的历史。助手讨论仍为未采纳选项，不自动成为作者决定。新增任务有 journey 标识并隔离问题；续问继承同一任务，旧对话仍兼容同意图确认姓名的恢复。
- `create_world` 与 `create_node` 候选支持新规则、场景／共同事件、关系片段及阶段状态。候选编辑、对象引用、新对象依赖、重复名称、范围及版本校验均在服务器执行；作者确认后事务写入，可整批撤销，后续人工编辑受保护。仅原世界授权范围支持这些新创建操作；未代写 Kiro 的 IF 实现。
- `context_policy.py` 按目标／名称／双向引用／文字相关性选择来源。原文仅提供一次，可写目标只列路径。长文遗漏与节选在提案中显示，模型自报覆盖／调用次数会被服务器记录覆盖；节选不允许整段写回，未提供的对象不能授权写入。选择逻辑在本地执行，不增加一次模型检索调用。
- 无效 JSON／来源／操作／旧能力纠错共享最多一次额外请求；首个回复到达时若任务已经取消，不再支付一次纠错。网络中断会解除前端生成锁，可从 History 恢复任务查询；重试与迟到结果仍保护原目标。
- 采纳后有保存成果与返回作品入口，旧任务可以从历史重新打开。新增面板放入正式页面内容滚动区域，避免留下空白编辑页。前后端协议升级为 creative-journeys-v3，旧服务器须重启，避免新页面向旧实现发送新流程。
- IF 仍为 Kiro 未完成预览：切线清除旧共创界面与聊天显示，禁止经原世界 journal、AI、上传及肖像路径操作 IF。此项为保护措施，不能记为世界线隔离已实现／验收。

### 验证与成本证据

- 2026-12-02 最终本轮结果：基础服务 43、journal 工作流 50、提供商契约 13、创作旅程／检索 14、前端脚本 29，共 149 项通过；另通过 Python／JS 语法检查。最终修改后的前端 29 项再次通过。浏览器为 blocked（Edge 启动退出），真实模型为 not_run，submission_ready 保持 false。
- 干净交付检查：35 文件源码预览包 ZIP 完整性及逐文件 SHA-256 校验通过；解压到临时目录，使用临时数据库启动实际 launch-notebook.py，页面及 creative-journeys-v3 health 响应通过。未读取作者数据库。测试用隔离服务已停止。

- 自动检查统一入口 `python verify-project.py`，具体结果和计数见 `output/validation.json`。使用临时数据库／模拟推理，未访问作者 data.db、未调用真实 AI，不把 Node DOM 适配器测试当成浏览器验收。
- 上轮环境断开后保留的 10 项创作流程测试已重跑通过；本轮继续补充新任务隔离、同批重复对象、JSON 转义后预算、取消后不纠错，以及真实主页／候选对象编辑／断网恢复／跨作品迟到请求／未读覆盖提示／IF 误写保护等回归。最终完整回归计数以机器报告为准，不沿用历史数字。
- 等量完整来源样例：旧 saved_sources＋重复 writable_targets 数据包 22,993 字符，新来源＋路径＋覆盖报告 12,001 字符，减少约 47.8%。此为一份虚构样例的来源数据包字符对照，不是实际 token 或所有请求的节约承诺；大型作品的有损选择另外明确披露。
- 浏览器检查脚本 `test_browser.cjs` 和独立假提供商／临时库服务已准备。内置浏览器通道超时，Playwright 调用 Edge 在启动阶段退出；未加载页面，不能声称真实 DOM／窄屏／视觉通过。结果记在 `output/browser-validation.json`。未控制作者当前浏览器或修改其作品。
- `python verify-live-ai.py` 提供一次真实 Gemini 验收：作者在本机隐藏输入密钥，只用虚构林澈作品，最多两次真实文字请求，检查规则／梗概／正文／阶段联动、保留早期状态及哥哥对白、确认前不写入与采纳／撤销。尚未执行；它的严格检查不代表普遍创作质量，仍须阅读提案判断语义。无付费回退、无图像生成。

### 可复现交付及剩余项

- `python build-release.py` 生成带文件哈希清单的本地预览源码包，包含当前源代码、必要启动文件、Kiro Spec、验证入口与说明；排除作者数据库、密钥、历史压缩包及真实模型报告。新增 context_policy.py 的启动完整性检查；.gitignore 排除本地数据，保留 .kiro 可提交。
- README／QUICKSTART／SOFTWARE／KIRO_TEMPLATE 已同步实际能力、使用流程及来源分工。未创建公开仓库、部署或替作者提交比赛；尚未制作公开演示视频。包名明确标为 local-preview，不宣称 submission-ready。
- 下一步依赖：浏览器运行环境可用后执行实际交互与视觉验收；作者用私密密钥运行真实模型场景并评估联动语义；Kiro 恢复后完成 IF 的资料／任务／恢复隔离与比较借用，再进行最终整体验收、公开交付与竞赛材料。候选扩展继续保留，不因当前工具限制擅自删需求。

## 整体目标与差距审计（2026-12-01，当前优先）

用户最新决定：Kiro 达到额度限制，先继续本地工作；先完整梳理最初所有目标、各自的实现过程与理想结果，再对照现状安排系统性修改。不再让作者先使用有明显缺口的网站、逐个发现问题后临时补丁。本节覆盖下方旧验收顺序；Kiro IF 实现继续保留，不由 Codex 接手冒充。

### 产品主线与状态口径

产品主线：从一个 OC、图或故事想法开始 → 建立可追溯资料 → 发展人物、关系与事件 → 修改创作决定 → 审阅四模块和相关图像的连带影响 → 作者确认 → 回到更新后的作品 → 下次继续；需要时建立独立 IF，比较或选择性借用。

下表“已有实现”只指本轮静态检查能定位到代码，不代表运行无误或体验已验收。“缺失”指尚无相应完整产品流程或实现明显不满足目标；“待核实”不等于断言功能失败。旧自动测试计数保留作历史，不作为 Kiro 改动后的回归结论。本轮未运行应用、完整测试或真实 AI，未读写作者 data.db。

### 全目标对照

| 目标 | 使用／实现过程 | 理想结果（验收终点） | 当前实现与主要差距 |
|---|---|---|---|
| 1. 书架、分类与封面 | 注册登录 → 空书架 → 创建／查找书 → 自定义分类或预览 AI 整理 → 确认／撤销；上传或生成封面候选再选用 | 一本书容纳原世界与 IF，书架像实体书架且易找书；分类不改作品；能继续上次创作 | 有账号、书架、分类／搜索／移动／整理预览、封面候选代码。视觉未获整体验收；重开优先原世界／梗概，继续上次对象与世界线的入口不完整。Gemini 模式不提供封面生成 |
| 2. 从已有 OC／图文／一句想法开始 | 可跳过导入；保存原件 → 说明所属角色／阶段 → 提取候选 → 编辑并确认 → 正式资料 | 不要求先填完长表；原图原文随时可找回，作者只确认部分也能继续 | 有建书／建角色导入、原件下载与素材备注；文字资料可进入审阅。没有完整的“识别输入意图→提取预览→归属确认→落入对应对象”向导；不能宣称已理解图像像素 |
| 3. 四模块作为同一部作品 | 人物、规则、梗概、正文分别编辑；用共同人物／事件／阶段及来源连接 | 改一处能定位关联处；资料可互相追溯，不靠复制文本维持一致 | 人物／世界观主要是名称＋介绍，梗概／正文是大文本；节点有 refs。已有可编辑容器，但共享事件、关系、阶段状态还未形成完整的创作模型与导航 |
| 4. OC 持续创作主页 | 打开角色 → 当前状态、形成原因、重要关系、未决想法 → 发展关系／写场景／探索 IF → 结果回到主页 | “他现在怎样、为何如此、接下来写什么”可见；下次回到有意义的成果 | 有人物卡与节点字段，缺少把状态／事件／关系／素材和待办整合起来的主页；普通模块页不能算此目标已完成 |
| 5. 故事阶段、关系与事件 | 记录事件及参与者 → 标明前后状态和原因 → 关联场景／图 → 从任一对象追溯 | 救援前蓝眼与救援后金眼并存；角色误解与事实区分；同一事件可关联多人 | 节点保存 stage／notes／refs；仍主要靠自由文本和模型判断。没有完整的状态适用区间、关系变化视图、事件依赖与事实／信念表达流程；不能把阶段字段当作自动历史版本 |
| 6. 可替换 Agent 与自然共创 | 在当前对象内表达意图 → 带入当前资料和作者决定 → 讨论方向／澄清 → 形成待确认任务 | 用户不必理解后端路径，也不用在聊天与另一入口重复说明同一意图；能力与错误反馈真实 | 已有 Gemini／OpenAI 适配边界、聊天和结构化审阅，但 Chat 明确只讨论，创建／修改须切 Review Changes；缺少自然衔接的统一创作任务。接模型 API 不等于已有可沿引用自主检索的完整 Agent |
| 7. 四模块及素材联动审阅 | 固定读／写范围 → 查命中对象 → 沿具体关系补查 → 列出受影响、可保留、未核实项 → 带出处的新旧差异 | 不漏实际依赖，不机械重写无关资料；“只看”和“只改”含义不同；超过范围先协商 | 有快照、节点限域、来源 ID、可写字段和提案校验。当前主要将选定快照交给模型，尚无完整的引用递进检索与覆盖核对流程；来源 ID 合法不能证明语义正确或审阅完整；长文本截断可能影响覆盖 |
| 8. 澄清、作者决定与问题处理 | 一题一答／补充／Later → 保存讨论 → AI 读取最新作品核查 → 候选 → 作者采纳 → 下一题 | 已答不反复问，允许未定；回答、已保存事实、AI 猜想区分；真正解决才完成 | 有回答草稿、Resolve／Later、证据检查、派生提案和撤销重开代码。仍需统一任务进度、呈现与上下文继承；原世界实现不能直接推定 IF 可用；真实复杂对话质量未验收 |
| 9. 审阅、部分／整批采纳与恢复 | 看对象／缘由／来源／前后差异 → 编辑候选 → 选取并校验依赖 → 应用 → 定位结果 → 撤销 | 每一步都知道什么已保存；重试不重复创建；过期候选不抹掉新编辑；部分采纳不假装全部解决 | 有结构化提案、创建角色、依赖／版本校验、批次与撤销。新增对象能力不完整：提案操作仅 update 和 create_character，不能因此宣称可创建世界规则／场景／关系等全部对象。跨线应用、刷新定位和完整体验仍待验收 |
| 10. 图片、素材与跨图文改动 | 上传／生成／编辑 → 候选比较 → 绑定人物／世界线／阶段 → 与文字共同确认；失败保留原件 | 参考、候选、认可、历史、待复核清楚；只改目标图；旧阶段图不被覆盖；图片失败有后续入口 | 有上传、原件、候选、OpenAI 图像请求及图文批次代码；Gemini 当前仅文字＋上传。图像理解、可靠特征保持、阶段适用性与直观候选比较未完整实现／验收；IF 肖像前端仍用原世界接口，素材引用隔离有缺口 |
| 11. 独立 IF 创建与整本切线 | 选择来源线 → 换世界／改选择 → 预览保留与重构项 → 确认快照 → 独立创作；切换先保存 | 四模块、节点、素材、聊天、候选、任务和位置整体切线；源线与 IF 后续互不污染 | Kiro 部分实现了 worldlines／wl_*、创建选择、编辑切换、journal 部分归属和 v2 归档。节点／素材仍按手账读取；草稿／位置仍按手账保存；旧 NULL journal 记录过滤允许进入 IF；切线缺完整 journal 刷新；整体隔离未完成，不能称可用 |
| 12. IF 比较、借用与长期发展 | 指定来源／目标 → 对照同一角色或节点 → 解释差异和依赖 → 只向目标提案 → 确认／撤销；命名／归档 | IF 可长期独立，不要求回归原作；现代规则独立成立；借用不改来源 | 只有部分 IF 基础入口，未形成比较／借用／选择同步的完整流程；不能强求各线章节一一对应；历史分歧前状态没有版本依据时只允许明确的当前快照 |
| 13. 手账视觉与阅读体验 | 作品为左页，本次任务为右页 → 阶段性展示讨论／差异／确认 → 完成后收起；窄屏适配和阅读选项 | 横向双页、装订、纸感、页签与便签服务创作；主动作清楚，长文可读，装饰不遮挡 | 已有纸色、装订相关样式和多个辅助页签，但当前是模块编辑＋侧栏工具的组织方式；缺少随创作阶段变化的主流程、统一完成态及整页视觉验收。主题预设／推荐仍是候选，不能偷偷升级为已定必做项 |
| 14. 保存、取消、返回与导出恢复 | 自动保存且失败保留 → 任务可取消／重开追踪 → 恢复角色／线／位置 → 导出原件与引用 → 新书恢复 | 不丢稿、不串任务、不覆盖后来编辑；恢复后继续同一创作状态；失败可解释且可恢复 | 有保存队列、取消任务、历史、阅读位置、ZIP 导出恢复；IF 引入后的完整回归未做，恢复映射／世界线／图像归属未证明正确。重开和位置仍有按手账／默认原世界的设计缺口 |
| 15. 保留扩展 | 地图／地点索引、伏笔事件卡、AU 模板、临时试写、复杂关系对照、主题推荐等分别设计试验 | 不丢创意，按作用决定是否进入主流程；不靠堆入口完成产品 | 多数仅保留文档想法，未形成完整功能。多人实时协作、严格三视图、连续镜头、出版／音视频并非已承诺能力；不计入当前必须补齐清单 |
| 16. 可运行交付与真实来源 | 完整本地启动 → 自动场景／界面检查 → 真实服务专项验收 → 准备部署与演示、README 和 Kiro 过程证据 | 新用户可独立完成主线；贡献与能力说明准确；凭可复现成果交付 | 本地启动及适配器已有；公开交付和提交材料未完成。README／旧覆盖表部分陈述落后于当前源码；真实 Gemini 曾由作者返回过内容，但不等于全流程／全部能力通过；图像服务不默认可用 |

### 本轮已定位的代码证据（静态核查）

- `creative_agent.py:build_context`：聊天将资料按固定顺序组装，预算 24000 字符、单项最多 6000 字符，并有对象数量上限。大作品存在遗漏／截断风险；当前不是沿关联主动查取完整依赖的循环。
- `journal_core.py:targets/proposal_schema`：可更新现有字段，可创建角色；未提供同等的世界观／节点／关系对象创建操作。节点 refs 能保存引用，不等于关系与阶段演变体验已完成。
- `journal_core.py:snapshot_wl`：IF 的 nodes 与 imports 查询仅按 notebook_id；`workspace` 的世界线筛选将 NULL 历史记录同时允许到非原世界；drafts／positions 也只按 notebook_id。因此隔离存在明确实现缺口，尚未在本轮执行复现测试。
- `index.html:switchWorldline/openNb`：切线更新四模块和选择器，但没有在该函数中刷新 journal；打开书默认原世界并切 synopsis。`renderChars/applyPendingPortrait` 使用 `/api/characters/.../portrait`，尚未接入 IF 肖像路由。
- `journal-workspace.js:reloadSavedNotebook`：采纳后重新读取整本 notebook 而非当前 IF 快照；多处节点、素材、位置及草稿写入仍不传 worldline_id；`run_task` 提示仍将事实源称为 origin。新旧路径混用需要成组修复。

### 实施顺序：先建立共同依据，再按整条流程修改

1. **当前：完成目标核对。** 用上表作为全量清单。确认主线、各目标终点、候选扩展和真实限制；不擅自缩成一个小演示，不根据历史工时删掉创意。
2. **先设计完整创作流程与页面状态。** 明确首次导入、继续角色、讨论方向、提出修改、澄清、审阅、确认、完成与返回分别显示什么。用林澈完整案例走查，不先零碎修改按钮。输出更新进 SOFTWARE.md／KIRO_TEMPLATE.md，关键未决交互再与作者讨论。
3. **审计现有结构对流程的支撑。** 核对人物身份／阶段状态、关系／事件、素材适用范围、任务／作者决定／候选的关联。区分可复用结构、必须新增结构及迁移路径；由依赖决定改动范围，不默认全盘重写或堆框架。
4. **本地按完整用户旅程改造。** Codex 负责入口／返回、统一任务衔接、结果定位、保存与失败反馈及原世界流程。每轮连同数据、界面、必要测试一起完成，不把必须实现的缺口丢给作者点测。Kiro 恢复后继续 IF 隔离与相关测试，双方共用同一任务／资料契约。
5. **自主进行系统验收。** 使用虚构作品和隔离数据库，检查完整旅程、依赖与失败分支；静态检查／模拟 AI／浏览器实测分别标记。真实生成质量、图片质量和主观视觉偏好在基础流程可靠后再请作者专项验收；未配置服务不伪造通过。
6. **最后交付。** 修正 README 与能力说明，完成重开、导出恢复、部署／演示与真实 Kiro 来源材料。比赛提交不替代产品目标；扩展想法继续保留。

### 必须打通的整体验收场景

| 场景 | 必须观察到的结果 |
|---|---|
| 新用户从 OC 图／简短想法开始 | 可跳过长表；原件留存；候选经确认进入正确人物与阶段，返回后能继续 |
| 林澈救援后的创作修改 | 世界规则、人物、梗概、正文、图像引用均被交代；救援前蓝眼图保留；哥哥误解不被机械当成错误 |
| 已有人物资料为空 | 发展同一人物，不重复创建 Unnamed；已确认回答延续，允许能力／国家未定 |
| 从讨论走到作品更新 | 不重复输入目标；明确哪些只是回答／候选；确认后能看见对应作品及剩余问题 |
| 部分采纳与撤销 | 依赖未满足有具体解释；不显示全量完成；撤销保护后来编辑 |
| 生成失败、保存失败、取消、刷新、重复提交 | 输入和原件保留；任务状态可信；不重复插入；能重试／继续 |
| 多阶段与长作品 | 相同人物不同阶段不互盖；截断／未检查部分显式可见，不虚称全书一致 |
| IF 创建、切换与异步结果 | 来源线不变；所有资料与任务同线；迟到结果不混入新线；保存失败不切线 |
| IF 比较与借用 | 只读指定来源；只写指定目标；说明依赖；来源不变 |
| 关闭重开、导出恢复 | 回到正确对象／世界线／创作状态；原图、候选、引用可追溯；原书保留 |
| 桌面与窄屏视觉 | 主动作、当前对象／线、保存和确认状态可辨；长文／输入框／操作栏不遮挡 |

## Kiro 暂停接续点（2026-12-01，额度恢复后继续）

用户反馈 Kiro 再次达到额度限制，要求记录后稍后继续。作者粘贴的真实过程与当前文件已核对；保留现有修改，不从旧稿重做，也不把本轮未验证代码标记为完成。继续由 Kiro 实现独立 IF，Codex 负责检查与运行验证。

### 本轮已写入文件（Kiro；功能未验收）

- journal_core.py 恢复模块级 `run_task(app, nb_id, tid, request, snap)`，此前 return outside function 的语法阻断已消失。
- index.html 新增 IF 入口／标题改为英文；本次文本检查未发现汉字。
- journal_tasks、journal_proposals、journal_batches、journal_messages、journal_images 增加 nullable worldline_id 列；新增世界线解析帮助函数，workspace 部分查询按线过滤，任务创建保存目标线，提案采纳、撤销、消息与异步结果部分传递世界线。
- 导出 manifest 增至 version 2，并开始写入 IF 数据；restore_archive 增加兼容 v1/v2 和 IF 恢复代码。只记录代码存在，不代表归属、引用及历史恢复已正确。
- journal-workspace.js 增加 currentJournalWlId／jpathWl，refreshJournal 检查返回时的目标线，review task 请求加入 worldline_id；其他调用尚需逐一核对。

### 精确停下位置

作者粘贴的 Kiro 最后一句为：`Now also update the worldline attribution check in renderJournalContent — the current code says "Alternate worldlines are not available yet". Let me update that message:`。目前文件中该旧限制文案已不在，但仍有 `Generation is in progress for the original worldline of this notebook.`，应接续核对实际文案和所有请求路径，不能仅凭对话判断最后一次写入是否成功。

### 下次继续顺序

1. Kiro 先读本节及当前源码，保留已写部分；核对 workspace／task／proposal／issue／image／undo 的授权与世界线继承。检查 origin 的 NULL、字符串 origin、实际 origin ID 如何统一，旧记录须能读取，新旧请求不能混线。
2. 补齐节点、原始素材与引用、草稿、阅读位置、肖像、图像采纳的归属。当前新增列仅覆盖五类 journal 表，不能据此宣称所有记录已隔离。核对所有 GET／POST 前端调用和异步轮询、切线／重开后的 journal 刷新。
3. 核对导出恢复的 ID 映射、来源线映射、图像／节点／素材归属及旧包兼容；迁移后所有 INSERT 及测试夹具改用明确列名，避免新增列破坏 positional INSERT。特别检查 proposal apply 的 issue checked_version 仍调用不带线的 snapshot。
4. 完成 IF 肖像前端与素材共享保护；同步 requirements／design／tasks 的实际结构与状态。当前 tasks.md 尚为旧版（文件时间未更新），不能按旧 23 后端／4 前端数字验收。
5. Kiro 补充有意义的隔离、迁移、异步串线、保存失败、取消、重开和导出恢复测试，由 Codex 运行完整回归并反馈，再做浏览器验收。

### 本次 Codex 检查及边界

- `ast.parse` 检查 journal_core.py 通过，`node --check journal-workspace.js` 通过。
- 仅核对文件并更新本计划；未运行完整测试，未启动应用、未访问作者数据库、未调用真实 AI，未代写 Kiro 实现。
- 上轮后端／journal 导入失败及前端 21/22 的结果属于修复前历史结果；本轮只证明语法已恢复，不能沿用历史计数声称回归通过。
- 真实 Kiro 使用证据继续保留同一对话、Spec 修订、实现改动及 Codex 验证反馈；按实际分工归属，不伪造历史或成果。

## 当前授权与分工

- 2026-12-01 用户要求 Kiro 继续完成原定独立 IF 目标，而非停在部分功能。下一轮由作者向现有 Kiro 会话发送验收失败与补齐任务：先恢复 run_task 定义／作用域和英文 UI，再完成 journal 全链世界线归属、素材／肖像前端、导出恢复、异步绑定及隔离测试；Kiro 写代码与测试，Codex 执行验证。保留真实 Kiro 对话、Spec 修订、实现差异和测试结果；README／提交说明按实际分工描述。官方规则核对：根目录 .kiro 需进入提交仓库且不能被忽略，另需 Kiro 使用说明；截图／录屏及可追溯提交作为额外证据建议，不冒称硬性截图要求，不伪造历史或将普通场景测试称作 PBT。当前尚未向 Kiro 发送此轮续做指令，测试仍失败。

- 2026-12-01 Codex 核查 Kiro 本轮输出：已读取作者附件《粘贴的文本 (1).txt》并检查当前源码。基础服务和 journal 测试均在导入阶段失败：journal_core.py 第 1146 行 return outside function，run_task 定义缺失，原函数体出现在 API 类作用域。提供商测试 13 项中 11 通过、2 项因同一导入错误失败；前端 22 项中 21 通过、1 项因 index.html 的 IF 标题硬编码中文失败。提案／任务等仍调用 origin snapshot，journal-workspace.js 未接入按线归属，body() 却已移除非 origin 拦截，不能认为 IF 共创隔离完成。IF 导出恢复、肖像前端及真实浏览器验收仍缺。此次仅核查及运行临时数据库／模拟提供商测试，未修实现、未操作作者数据库，Kiro 修改应继续修复后再验收。

- 2026-12-01 Kiro 续做核对：用户授权恢复 Kiro 独立 IF 工作。现有 independent-if 三份 Spec 已存在，tasks 尚未勾选实现；旧设计基于早期代码与测试数量，续做前须由 Kiro 对照当前 server.py、journal_core.py、journal-workspace.js 更新设计，避免原世界双重事实源，并覆盖节点、素材、会话、任务、提案、批次、图像候选、导出恢复的世界线归属及异步绑定。已发现 Kiro 工作区窗口，但最小化导致当前 UI 接口读取失败，尝试启动现有 Kiro 也未恢复。任务尚未发送，不能记为 Kiro 已开始或额度已恢复；待作者手动还原窗口后继续。未修改实现代码或作者数据库。

- 2026-12-01 Resolve 后的提案展示与采纳引导：作者真实 Gemini 已返回 Isabell 背景补充提案，但裸露内部路径、未样式化文本框、AI 自称已更新以及两个含混按钮造成误解。前端现用“Isabell · Character profile”显示目标，分别标注 Currently saved／Proposed text，分离理由与来源，统一文本框样式；待确认时主界面标明 Awaiting your approval，把 AI 自述收进解释折叠栏。主按钮按目标命名 Apply to Isabell，并说明一次点击会保存候选编辑并写入作品；次按钮改为 Save draft only。采纳后重新加载作品、定位对应角色，并仅在关联修改全部采纳时提示问题已解决；不替作者采纳本次提案。新增目标标签、HTML 转义与确认引导检查，前端 22 项及 JS 语法检查通过。尝试独立无界面浏览器渲染未获得截图，因此不记为真实浏览器视觉验收；未调用真实 AI。此次仅前端与文档调整，强制刷新网页加载新脚本即可。

- 2026-12-01 Resolve 后续 HTTP 400：作者真实请求在上次新增原生 responseJsonSchema 后被拒绝。旧适配器丢弃了错误正文，因此尚不能确定具体被拒绝字段，也不能据此断言密钥失效。撤回新增原生 Schema 参数，恢复此前能获得回复的 JSON MIME 模式，把完整输出契约放入提示，保留 update／create_character 限制、最多一次纠错和严格采纳校验。HTTP 400 改为安全分类：仅明确 API_KEY_INVALID 才提示密钥；已知 Schema／未知字段问题提示请求格式，不回显提供商正文、作品或密钥。新增从 Resolve HTTP 入口经真实 server.ai_chat 和 Gemini 适配器到模拟远端的完整请求构造检查，避免只模拟 ai_chat 遗漏传输兼容问题。工作流与提供商共 63 项检查及 Python 语法检查通过。真实 Gemini 仍待作者重启服务后验收，不将模拟 HTTP 成功记为真实接口成功。

- 2026-12-01 Resolve 操作格式修复：作者点击 Resolve 后出现 `Unknown proposal operation`，定位为本地提案校验拒绝模型操作字段，不能据此归因为 Gemini 服务故障；失败任务未保留具体操作值。提案提示明确限定 update／create_character，Gemini 请求加入真实 JSON Schema（区分更新字符串和创建角色对象，并约束逐题 resolution）；操作格式错误与来源／旧能力纠错共享最多两次模型调用，仍执行原有范围、版本、来源、依赖与采纳校验。新增 Resolve 格式纠错→角色修改提案→明确采纳→问题解决测试，以及重复错误／越界写入拒绝与 Gemini Schema 转发检查。工作流及提供商 62 项、基础服务 28 项、前端 20 项通过；语法检查通过。仅使用临时数据库与模拟提供商，未调用作者真实 Gemini，未改写作者作品；需重启本地后端加载代码后进行真实 Resolve 验收。

- 2026-12-01 Gemini 接口报错诊断：用户截图的通用 service error 来自未单独映射的 HTTP 错误，旧日志没有状态码，不能追溯断言为 Google 整体故障。适配器现保留 HTTP 码并区分 500／502／503／504，不回传服务商原始正文／密钥。另查到来源 ID 校验失败，增加一次受限来源纠错，与旧能力纠错共享最多两次模型调用预算；仍失败不写作品。Resolve／续问失败后重新渲染解除生成锁，避免按钮永久禁用。

- 2026-12-01 创建草稿保存卡死修复：作者移除手动角色后，旧创建草稿的基准版本失效，修改 Unnamed→Isabell 无法保存。新增“仅创建角色”提案的当前状态重验证：保存／采纳时重新核对姓名、重复记录、来源和依赖，按当前快照记录撤销，不覆盖现有内容；已有文字修改与混合提案仍保留严格版本保护。姓名输入实时更新创建按钮，保存候选先等待普通自动保存完成。health 协议升为 character-targets-v2，保存／采纳也检测旧后端，避免前后端不同步造成误导。作者作品仍只读检查，未直接改写或新建角色。

- 2026-12-01 已有角色问题定位与修复：只读核对作者作品，确认 The Sea 中 Isabell 已存在、介绍为空；界面仍展示旧任务的“无法写入角色”注记，最新生成又提出 Unnamed。新增 `target_character_id` 明确选择与同一原始请求的确认姓名匹配；恢复作者姓名／背景回答，不再把旧 assistant 断言当作当前上下文事实。禁止占位名／同名重复创建；绑定已有角色后错误创建候选转为其介绍编辑。旧草稿提供“Prepare edits for this character”，旧能力注记改为历史展示。health 协议检查提示作者重启旧后端，避免只更新网页后仍请求旧逻辑。

- 2026-12-01 最新：用户否定简单手动关闭，要求 AI 辅助 Resolve。已接入逐项核查、缺失资料询问是否补充、批准才写入、Next issue 与 Later／Resume；旧提案折叠保留。已有资料须引用当前保存原文才能确认解决；回答本身不算已保存，暂放不等于完成。编辑／暂放／核查期间版本变化均保护作者的新决定。本地连接中断前保留的实现已接续验证，不使用旧备份覆盖。

- 本轮新增角色接入：Codex 实现 `create_character` 审阅候选，服务器分配新 ID；作者可预览并编辑姓名／介绍，确认后插入 Characters，重复确认不重复插入。拒绝不创建；整批撤销可移除新建角色，但后续编辑、关联素材及图像候选受保护。创建不自动生成图片，不替换已有角色；节点限域／只改节点不允许越界创建。Chat 仍为讨论，新增角色从 Review Changes 发起或在旧问题中提交回答继续。

- 2026-11-30 后续修复：历史／恢复页增加修订和任务卡片、明确空状态及审阅入口，只有实际恢复过的书显示归档操作；工作区统一按钮／链接／复选框样式。按用户要求接入逐题回答、补充意见、回答自动保存及提交更新提案；回答与正式作品分开，服务器从原任务继承范围，不信任客户端扩大范围。此时 AI 新增角色尚未实现；后续已接入，见下面本轮更新。

- 最新界面要求（2026-11-30）：面向国外竞赛，产品界面统一英文。已将书架、分类、聊天／审阅、提案、节点／素材、图像、历史／恢复及相关提示改为英文；README 也改为面向评委的英文说明。保留作者的原始作品／标签／分类名与聊天语言，不改用户数据库。内部规划文档仍可中文。

- 最新决定（2026-11-30）：作者 OpenAI API 余额为零，不充值，先试 Gemini 免费层。Codex 已新增 `gemini_transport.py` 与 `start-with-gemini.cmd`，文字聊天、分类和 JSON 提案走 Gemini 原生接口；图片生成／编辑在该模式明确禁用，允许上传。密钥在本机隐藏输入，不回退 OpenAI，不代替 Google 项目控制结算。作者应使用未启用付费结算的免费层项目。

- 用户要求：Kiro 月度额度恢复前完成本地内容，不继续控制屏幕；两份需求中已明确的本地流程补齐后，再进入密钥与真实服务验收。
- Codex：本地实现、运行和自动验证。Kiro：已生成 independent-if 的三份 Spec，后续实质实现 IF。真实分工保持可追溯。
- 密钥由作者在本机 `start-with-ai.cmd` 隐藏输入，仅进程保存；不要在聊天索取。没有密钥时允许使用人工编辑与存档功能，不伪造 AI 回复。

## 历史需求覆盖与验收矩阵（Kiro 本轮 IF 改动前，不作当前结论）

| 产品需求 | 当前状态 | 已有证据／剩余检查 |
|---|---|---|
| 登录、空书架、自建作品、账号隔离 | 本地实现，基础自动测试通过 | 用户实际浏览器点测待做 |
| 木质书架、分类、排序、搜索、筛选、手动移动 | 本地代码已实现 | 后端移动与撤销测试通过；新界面待实际浏览器验收 |
| Agent 分类：限定标题／标签／简介，保护手动位置，预览后移动 | 本地实现 | 模拟提供方验证读取范围和确认前不移动；真实分类质量待 API |
| 封面与人物图像上传／生成／参考图编辑／候选保留 | 本地实现 | 上传／确认／撤销和编辑请求格式测试；真实生成及编辑质量待 API |
| 四模块编辑、自动保存、失败保留、保存顺序和退出保护 | 本地实现，自动测试通过 | 作者作品点测待做 |
| 故事节点、阶段状态、变化原因／未决想法、对象关联和素材阶段 | 本地代码已实现 | 按节点限域的集成测试通过；复杂故事实际可用性待验收 |
| 导入已有图文原件、保留来源、提取设定先形成候选 | 原件导入与来源保留实现；提取通过审阅任务提出已有字段候选 | 真实提取质量待 API；不默认从图片像素提取事实 |
| 当前原世界聊天与记录恢复 | 本地实现 | 服务端真实作品来源、跨账号及迟到回复保护测试；真实回复待 API |
| 四模块及相关素材联动审阅、出处、新旧差异、歧义与待处理项 | 本地实现结构化任务服务与校验 | 使用模拟输出验证来源／范围；真实审阅质量待 API |
| 读／写范围分开、只看／只改节点、保护历史阶段 | 本地范围控制实现 | 识别明确限定后要求选择节点，节点测试未发送其他章节；模型时序判断待 API |
| 整批／部分采纳、依赖检查、过期提案与幂等提交 | 本地实现，自动测试通过 | 实际界面点击待验收 |
| 文字与已生成图片同批确认／整体撤销，图像失败保留原记录 | 本地实现，集成测试通过 | 真实图片失败与界面提示待 API／浏览器验收 |
| 任务持久化、取消、断线重开、失败重试、生成完成不等于采纳 | 本地实现 | 取消迟到结果、幂等生成、重启恢复测试通过 |
| 可撤销并保护后续人工编辑，保留变更原因与未采纳项 | 本地实现，自动测试通过 | 用户复杂编辑路径待验收 |
| 返回编辑／阅读位置、字号与减少动效 | 本地代码实现 | 位置服务测试通过；滚动恢复和样式待浏览器验收 |
| 文字导出、含原件／候选／关系／版本来源的项目包及恢复 | 本地实现 | 导出恢复新书／保留原书／封面恢复测试通过；恢复包原历史只读，不直接重放旧撤销 |
| 独立 IF、快照继承、整本切线、跨线比较／借用与任务隔离 | **未实现，留给 Kiro** | 当前所有 journal 接口绑定原世界，其他线标识被拒绝，不能改标题冒充 IF |
| 地图、复杂关系视图、AU 模板、像素级蒙版工具等保留想法 | 未承诺／待试验 | 保留 SOFTWARE.md 第 8 节，不计为已实现功能 |
| 公网部署、公开 GitHub、README／视频／Devpost | 未完成 | 运行版本验收后继续 |

## 当前验证

- 接口错误本轮：提供方 12 项、前端 20 项通过，另通过 3 项针对性流程测试（来源纠错、无效来源仍拒绝、旧能力纠错调用上限）。HTTP 503 状态保留与正文／密钥脱敏、失败后 Resolve 可再次操作均覆盖。没有调用作者真实 API；旧通用错误无法补回具体 HTTP 状态码。

- 创建草稿版本卡死回归：扩展流程 46 项、前端 19 项、独立启动器 HTTP 检查及 JS 语法通过。按截图复现了“旧 Unnamed 草稿→删除手动角色→保存姓名 Isabell→创建→重复点击→撤销”，验证不会恢复此前删除的角色，仍拒绝当前同名冲突，已有字段过期保护继续有效。本轮没有生成新 AI 内容或改写作者作品。

- 已有角色衔接本轮：基础服务 28 项、扩展流程 44 项、提供方 11 项、前端 18 项通过，合计 101 项，JS 语法通过。新增覆盖旧任务格式（缺少 root_message／目标字段）恢复作者回答、手动已有角色更新、旧能力问题转已有角色修改、人物＋梗概＋正文依赖采纳与整体撤销、一次受限纠错、重复／占位名拒绝，以及旧服务器拦截。只读实际记录用于定位，没有改写作者作品；自动测试仍为隔离数据库和模拟模型，不能据此声称 Gemini 真实生成质量已通过。

- Resolve／Later 本轮：基础服务 28 项、扩展流程原 38 项及新增版本变化保护 1 项、提供方 11 项、前端 16 项通过，合计 94 项；JS 语法通过。覆盖 AI 核查已保存证据、拒绝虚假引用、缺失→询问→批准改动→解决、撤销重开、Later 持久化与续问过滤、跨账号拒绝、禁止手动标为完成、迟到回复不覆盖暂放及途中作品变化拒绝旧结论。均为隔离数据／模拟提供方；用户作品和真实 Gemini 未用于本轮测试，完整浏览器视觉及真实回复质量仍待验收。作者重启 start-with-gemini.cmd、输入密钥并刷新后，可对旧问题直接点 Resolve with AI。

- AI 角色创建本轮：基础服务 28 项、原扩展 32 项及补充 2 项、提供方 11 项、前端 15 项通过，合计 88 项；JS 语法通过。新增覆盖草稿未创建、姓名／介绍编辑、确认入库、重复确认、拒绝、跨账号、限域拒绝、依赖联动、撤销保护、旧问题回答转创建草稿及图文失败事务回滚。使用临时数据库和模拟模型，没有调用真实 Gemini 或触碰作者作品；实际模型质量及浏览器视觉仍待验收。需要重启启动器加载新后端，再刷新页面；不在聊天索取密钥。

- 历史页与逐题回答本轮：前端脚本 13 项、扩展流程 26 项、提供方 11 项、基础服务 28 项均通过，合计 78 项；覆盖问题对应回答、草稿保存、跨账号拒绝、范围继承、回答后正式资料不变、明确采纳才写入、生成失败保留回答、重复提交不重复生成。Windows 模拟 HTTP 服务未消费请求体导致连接重置，已修复测试服务并完整回归通过。JS 语法通过。尝试隔离的 Edge 无头渲染未产出截图，不算视觉验收通过；不控制作者当前浏览器。作者需重启 Gemini 启动器加载新后端，再强制刷新；密钥仍仅本机输入。

- 英文界面修复：`node --test test_frontend.cjs` 9 项通过（原有保存／导航 6 项，加界面中文残留扫描、书架／审阅／历史／图像／节点渲染、中文作品内容保留 3 项）；`node --check journal-workspace.js` 通过。`index.html` 与 `journal-workspace.js` 无硬编码中文文案；后端中文仅保留识别作者限域请求的正则，不是界面文案。本轮未操作用户浏览器，未读取／改写用户数据库；实际视觉验收由作者刷新后确认。

- Gemini 接入本轮：基础后端 28 项、原扩展流程 22 项、Gemini 图片上传／禁止生成编辑集成 1 项、提供方与启动器 11 项、前端脚本 6 项全部通过，合计 68 项。新增覆盖 Gemini JSON 请求、密钥仅置请求头、截断／拦截输出、额度错误脱敏、无付费回退、清除继承的 OpenAI 密钥、上传可用且生成／编辑不调用 OpenAI。工作区 JS 语法检查通过。真实 Gemini 账号连接和浏览器验收仍待作者操作，无真实 API 调用。

- `test_server.py`：28 项基础后端测试通过，含临时数据库、账号隔离、保存、上传、肖像保留和启动器 HTTP。
- `test_frontend.cjs`：6 项实际基础脚本的异步保存／AI 导航测试通过。
- `test_ai.py`：6 项提供方契约测试通过，含真实编辑接口的 multipart 请求结构（不调用远程 API）。
- `test_journal.py`：22 项扩展流程测试通过，含重启迁移恢复；合计 62 项自动测试通过。完整原始恢复包保留、分类恢复补充后，扩展 22 项再次通过。
- 新工作区 JS 语法检查通过；尚无真实浏览器 DOM／视觉验收，不把 Node 单元测试当作全界面通过。
- 所有自动测试使用隔离数据或模拟提供方。用户 data.db 未用于测试，无真实付费 API 调用。

## 历史验收顺序（由上方整体目标审计取代）

1. 完成当前最后一轮扩展回归，记录实际测试结果。
2. 作者在 Google AI Studio 创建免费层项目密钥（不启用付费结算），关闭旧服务器，用 `start-with-gemini.cmd` 本机隐藏输入 Gemini key，文字模型按 Enter，验证小型真实文字调用；不把密钥发到聊天里。默认模型 `gemini-3.5-flash-lite`，按官方定价选取免费输入／输出层，但可用额度以作者项目为准。
3. 使用一份虚构测试作品检查真实聊天、节点限域、提案、部分与整批采纳和失败反馈；Gemini 当前为文字模式，图片用上传候选测试。
4. 作者检查新增界面、窄屏、字体、阅读恢复、分类和导出恢复；发现问题继续修复。
5. Kiro 额度恢复后接续独立 IF 实现，先修正旧设计中的原世界双重事实源、ID 路由与不可变保存快照问题；完成后再测跨线。
6. 本地验收后进行部署和竞赛材料准备。

## 6. 来源与工作记录

2026-11-16 补充：已导出并逐页检查 8 页[软件内容说明 PDF](output/pdf/OC创作手账_软件内容说明.pdf)，供对外分享。软件构想与设计状态不变，没有开始实现；下次首要目标仍为完善 template、准备 Kiro 环境并做首轮尝试。

原计划及用户确认来自[Hackathon选择建议](https://chatgpt.com/c/6ae8b0cd-99ec-83ea-8352-16e4dceadfbf)，详情保存在[原始计划](history/2026-11-16/docs/hackathon-plan.md)。

2026-11-16：完成产品讨论归并和资料整理；用户结束今日工作。下次先完善完整 template、准备 Kiro 环境、导入并做第一轮尝试。未记录任何未经核实的开发完成状态。

2026-11-22：完成启动模板 v0.1，选用 Requirements-First。用林澈案例覆盖建书到 IF 续写，首轮使用预载双线验证真实文字提案、确认保存与隔离。下一步为作者审阅和环境核对。

2026-11-22 重试：核对了本地项目目录及 v0.1 模板。Windows x64、Node 24.22.3、Python 3.13.11 和 SQLite 3.50.4 可用。发现 Kiro Web 已登录，会话列表为空。未检测到桌面 IDE；命令行无法解析官方安装包域名，浏览器切换至下载页时自动操作因无法确认网址而中止。尚未导入模板、生成 Spec 或开始实现。下次从打开 Kiro IDE 并确认登录开始，用模板 F 节创建 Requirements-First Spec，再依照 B3 验证双世界线的读取、切换和重开。

2026-11-22 安装：通过 Kiro 官网下载 Windows x64 用户安装包，验证 Amazon 签名，并安装 Kiro IDE 1.4.154 到 `D:\Program Files\Kiro`。安装向导已完成，Kiro 主窗口已打开。桌面登录、模板导入和首轮 Spec 尚待开展。

2026-11-22 Kiro 首稿：在已登录的 Kiro IDE 中将 KIRO_TEMPLATE.md 与 SOFTWARE.md 作为附件提交，按 Requirements-First 生成 [世界线内的文字提案需求稿](.kiro/specs/worldline-text-proposal/requirements.md)。已保留 Kiro 生成的文件并打开需求稿供作者审阅。需求 5–6 需要核对整批／部分采纳的范围，模板 B 节的首轮正式写入仅限救援后林澈的人物状态。设计与任务阶段待需求审阅。Git 初始化成功，当前会话无权写入 Git 索引，GitHub 新建页面需登录。

2026-11-22 软件初版：[雾海手账交互演示](fog-sea-demo.html) 可在浏览器直接打开。Kiro 的实现会话暂停，Codex 提供了可运行的本地模拟初版。已验证提案生成、确认前状态、拒绝、确认保存、重开、现代 IF 隔离及重置。真实模型接入与 GitHub 私有远程仍待完成。

2026-11-22 范围更正：用户要求软件由 Kiro 实现，首次打开从空书架开始，可新建手账及作者自己的角色和故事。预载林澈案例只供开发验收。当前先由 Kiro 完成新建、编辑及保存，再按产品契约接真实 Agent；模型供应商稍后配置。

Kiro 随后在 IDE 中编写并修正了 [软件初版](index.html)。已验证空书架、新建手账、编辑角色和刷新恢复梗概与正文、不同手账隔离。创作 Agent 显示待连接，真实调用和独立 IF 分支仍待实现。

2026-11-22 重新验收：用户明确要求以 SOFTWARE.md 与 KIRO_TEMPLATE.md 为产品交付基准，由 Kiro 实现，并加入实际登录。正式首屏为登录，注册／登录后进入空书架。林澈与预载双线仅作开发测试。旧版在 Edge 中已加载，新建点击时自动操作中止，未完成真实浏览器点测。旧版新建依赖浏览器原生 prompt，需改用页面内表单。

- [ ] 注册、登录和退出 → 空书架 → 新建手账。Kiro 已写出 server.py，使用临时数据库直接调用请求处理器，验证了注册、登录、退出、新建、保存、恢复与账号隔离。登录前端与真实浏览器验收仍待完成。
- [ ] 书架分类、封面、已有作品导入。旧版仅有本地新建书和基本编辑。
- [ ] 四模块可追溯资料与关联素材，含人物、世界观、梗概、正文和素材的联动。
- [ ] 独立 IF 创建、继承和切线隔离。旧版的世界观条目不是独立 IF。
- [ ] 创作 Agent、来源和差异审阅、整批／部分采纳、版本冲突、撤销与恢复。模型按用户决定稍后配置，当前没有真实回复。
- [ ] 图像候选、分类建议与整理、重开后继续创作，按两份主文档对应条目验证。

2026-11-22 可继续开发版本：已在 Kiro 中保留认证后端，并继续生成登录前端和页面内新建表单。启动入口是 `python server.py`，本机地址是 `http://127.0.0.1:5000/`。已使用临时数据库把前端事件处理接到 Python 请求处理器，验证注册、登录失败、登录后空书架、新建、编辑保存、重开恢复、退出与账号隔离。真实浏览器自动点测仍受 URL 识别限制。当前自动保存有 800 毫秒防抖，等显示「已保存」再刷新。旧单页试玩的浏览器存档未自动迁入 SQLite。独立 IF、真实 Agent 与提案流程继续按两份主文档实现。

2026-11-22 书架改版：Kiro 保留登录优先，书架改为胡桃木框、实体层板及立放书脊，空书架显示「未分类」。新建使用页面内标题表单，支持 Enter 和 Esc。隔离测试库验证了登录优先、空架、取消、空标题校验、回车创建、书脊渲染、保存与重登恢复。内置浏览器会话无法连接，本轮未完成浏览器实画面验收。分类管理与封面上传仍待实现。

2026-11-22 启动修正：用户点击聊天内的本机链接后超时。检查发现上一轮测试进程已退出。已把 Windows 启动文件 start-notebook.cmd 加入源码包，先启动本机服务，再打开默认浏览器，保留命令窗口。内置浏览器对本机地址的自动验收仍未通过。

2026-11-22 启动包修正：单独保存启动脚本时，旧版会因同目录无 server.py 报 ModuleNotFoundError。启动文件现在检测所需文件，并明确提示完整解压。启动逻辑改为从解压目录运行 Python 文件。已在含空格的隔离目录验证独立脚本提示和完整源码包启动。

2026-11-22 启动器复查：用户在 Edge 访问本机 5000 端口仍超时，控制台曾显示地址。将打开浏览器移到单独线程，测试确认浏览器启动阻塞时仍能进入服务循环。当前执行环境的回环 HTTP 请求被 Windows 拒绝（WinError 10013），实际 Edge 连通及超时根因待本机核对。

2026-11-30 混合开发第一轮：以上本地修复由 Codex 实现，未归为 Kiro 成果。Kiro 新会话「实现 Independent-If 功能与独立测试」确已提交完整任务并显示 Working；其后窗口可访问性读取持续失败，核对 .kiro/specs 时尚只有旧 worldline-text-proposal 需求稿。本轮不能宣称已生成 independent-if Spec 或实现 IF。下次先恢复 Kiro 会话读取，核对是否有问题／待确认项或新文件，再接续设计与实现；不要重复覆盖已完成基础修复。浏览器自动本机访问先前被拒绝，未重试或绕过。

2026-11-30 状态更正：用户截图确认 Kiro 仍在 Design generation / Working。直接读取已确认 .kiro/specs/independent-if/requirements.md（26841 字节）存在，覆盖独立世界线、快照、保存后切线、权限与迁移。当前尚未读到 design.md 或 tasks.md。前述“尚无新文件”只是早先检查结果，不代表后续停止；窗口读取错误属于控制通道，不等于 Kiro 任务失败。待设计完成核对：原世界不能将旧／新人物数据分成不同事实源；素材引用解除不能删除其他线仍在使用的原文件；异步聊天隔离须固定发送时的线，不能只靠保存后切线。保留 Kiro 正在生成的文件，未在生成中覆盖其内容。

2026-11-30 本地实现进展（Codex）：接入独立 openai_transport.py 与 creative_agent.py；不采用客户端伪造的作品上下文，改从已授权手账读取四模块及文字附件，提供来源和长度限制；AI 只建议、不自动写回。新增服务端密钥私密输入（仅进程内）、可配置文字／图像模型、启动时真实文字连接检查、清晰的错误提示。修复人物创建与保存队列竞争、旧 AI／生成图片结果跨手账显示、肖像缓存不更新等问题。28 项后端、6 项前端脚本、5 项适配层测试通过。测试不代表真实 API／视觉验收；未使用用户密钥，未调用收费服务。新增的 start-with-ai.cmd 需与全部项目文件一起使用，不能单独下载脚本。独立 IF、结构化提案与采纳／撤销、分类封面、图像编辑仍待实现。

下一步：作者在本机使用 start-with-ai.cmd 输入自己的密钥，完成真实文字连接检查和实际作品对话；不把密钥发聊天。Kiro 额度恢复后，用已有三份 Spec 继续 IF 实现，并先修正设计中的原世界双重事实源、ID 路由、不可变保存快照与素材共享删除问题。控制屏幕已结束，本地工作直接读写文件和运行测试。

2026-11-30 本地流程补齐（Codex）：新增原世界 journal 服务与工作区，覆盖分类及 AI 整理预览、节点／阶段／来源、持久消息和草稿、可取消且幂等的结构化审阅任务、来源校验、依赖选择、部分与整批采纳、图文同一事务、版本保护撤销、图像候选及参考图编辑、字号／动效／阅读位置、文字与完整项目包导出恢复。Kiro 未参与本轮这些代码。基础 28 项、扩展 22 项、提供方 6 项、前端基础 6 项已通过；JS 语法通过。新增界面没有真实浏览器 DOM／视觉验收，真实提供方没有调用。没有使用用户密钥，没有控制屏幕。原世界之外的 IF 和跨线行为明确保留给 Kiro，不能标为完成。

2026-11-30 最后回归：扩展 22 项全部通过，包含图文同批撤销、封面导出恢复、完整旧包原字节恢复与重启任务恢复。当前合计 62 项自动测试通过；所有新增 JS 语法通过。已将代码和验收缺口同步到 README、KIRO_TEMPLATE 和本表。下一步是本机密钥输入后的真实服务验收，以及作者浏览器验收，不索取聊天密钥。

2026-12-01 Kiro 独立 IF 实现（本轮）：读取了当前 server.py（1100+ 行）、journal_core.py（900+ 行）、journal-workspace.js、index.html、test_server.py、test_journal.py 全文后实现。设计决策：原世界沿用 legacy characters/worlds/notebooks 表（零迁移成本、不建第二条事实源）；IF 使用新 worldlines/wl_characters/wl_worlds/wl_body 表；snapshot() 分路由，origin 走旧路径，IF 走 snapshot_wl()；write_targets() 加 wl_id 参数按线路由写入。

具体修改（Kiro 本轮）：
- journal_core.py：init_schema 新增 worldlines/wl_characters/wl_worlds/wl_body 表及 partial unique index；新增 migrate_worldlines（幂等，为现有 notebook 补建 origin worldline）；_origin_wl_id/_require_worldline 辅助函数；snapshot_wl（IF 快照走 wl_* 表）；snapshot 加 wl_id 参数；write_targets 加 wl_id 参数（IF/origin 分路由）；API.worldlines/delete_worldline/wl_portrait_upload/wl_portrait_get；dispatch 新增 wl_route 拦截 worldlines 端点；body() 移除旧有的 "Independent IF is not available yet" 拦截。
- server.py：_api_notebook_create 在创建时同时建 origin worldline 行；_api_notebook_save 在 synopsis/body 变更后同步 origin wl_body；GET notebook 响应附加 worldlines 列表；init_db 调用 migrate_worldlines。
- index.html：wl-switcher UI（switcher/chevron/menu/item/actions）及 IF modal（if-modal-overlay）；配套 CSS；JS 新增 currentWl/_worldlines/_ifPending 变量；openNb 初始化 worldline 状态；flushSave 拆分 IF/origin 路由（IF 时 title 写 notebook 端点，body/chars/worlds 写 worldline 端点，快照绑定发出时的 wl）；renderWlSwitcher/switchWorldline（save-first，失败不切线）/deleteWorldline/startCreateIF/cancelCreateIF/confirmCreateIF。
- test_server.py：新增 TestWorldlines 类，15 项测试：origin 自动建立、迁移幂等无重复、创建 IF、快照隔离（源修改不传播）、两条 IF 互不影响、取消无写入、跨账号读拒绝、跨账号写拒绝、跨账号创建拒绝、不能删 origin、删 IF 保留 origin、IF 写不影响 origin notebook、跨手账源 ID 攻击拒绝、读取范围隔离、notebook 响应含 worldlines。

未实现/待 Codex 验收：
- 测试命令：python -W error::ResourceWarning test_server.py；node --test test_frontend.cjs；python test_journal.py。
- 现有 23 项后端测试和 4 项前端测试须通过。
- journal-workspace.js 中结构化提案/tasks/proposals 的世界线归属路由（run_task 目前固定 origin），待后续按线路由。
- IF 肖像上传前端 UI（wl_portrait_upload 后端已实现）。
- IF 相关导出恢复（export 目前仅含 origin）。
- 真实浏览器视觉验收。
