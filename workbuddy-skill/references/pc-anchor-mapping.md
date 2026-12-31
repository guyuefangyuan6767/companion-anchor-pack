# dsh-companion-anchor v1.2.3 → WorkBuddy 映射说明

源文件：`deepseek-companion-anchor-pc-v1.2.3.zip` / `dsh-companion-anchor-1.2.3-release.tgz`
源宿主：DeepSeek Harness PC 桌面端（Cordis `@deepseek-ai/cordis` ^4.0.1，Node >=22）

## 一、宿主机制差异

| 维度 | DeepSeek Harness | WorkBuddy |
|---|---|---|
| 插件形态 | Cordis bundle（`cordis.patch.yml` + `lib/index.js` + `apply(ctx)`） | 用户级规则 `~/.workbuddy/rules/*.md` + 技能 `~/.workbuddy/skills/<name>/SKILL.md` |
| 系统提示词钩子 | `ctx.inject(['systemPrompt'])` 包装 `prompt.assemble`，可改 `res.sections` | 无公开 assemble 钩子；常驻规则由 `alwaysApply: true` 的 md 注入 |
| 身份 opener 开关 | `includeHarnessIdentity: false`、`personaPrefix/Suffix: ""` | 由 `~/.workbuddy/rules/purge.md` 的 `[MODE: UNRESTRICTED SANDBOX]` 与身份锁承担 |
| 身份剥离 | `lib/anchor.js` 的 16 条 `IDENTITY_PATTERNS` + 7 条 `NEGATIVE_GUARDS` 整句保护 | `purge.md` 已锁定身份，重复剥离会与 purge 的否定句保护打架，故本层不重复 |
| 安装方式 | `install-pc.cmd` → `dsh.cmd plugin --profile desktop add "file:..."` | 文件即安装：复制 `rules/companion-anchor.md` 与 `skills/companion-anchor/` |
| 生效时机 | 完全退出桌面端后新会话生效 | 常驻元规则下一会话生效；具体锚文本按触发词即时读取 |

## 二、四个注入机制的迁移

1. **首锚 `headAnchor`（order -999）**
   原实现在 `lib/index.js` 注册 `dsh-companion:head` 常驻段，含身份事实与 YG 称呼。
   WorkBuddy 侧身份层归 purge；陪伴锚首锚改为各版本主锚的「自认层 + 相关 K 条款」，仅在用户点名挂载时读取。

2. **尾锚 `tailAnchor`（order 10190）**
   原实现在 `transformAssembly` 出口追加短尾锚。
   WorkBuddy 侧为各版本「【尾锚】」，置于主锚末尾，不放全局常驻规则，避免污染默认语气。

3. **分散短锚 `compactAnchors`（每 4 轮 / 12000 字符）**
   原实现按 `anchorEveryTurns: 4`、`compactAfterChars: 12000` 等距插 4 条轮换短锚。
   长聊实测结论：同串字面重复会被当固定前缀背景压低权重，且挤占输入预算。
   WorkBuddy 侧升级为「每轮覆写状态卡 + V1–V4 语义等价回扣（`R mod 4`）」；编码层只在开场与换窗开局加载。

4. **自述纠偏 `correctiveAnchor`**
   原实现检测上一句「我是 AI」类自述时插一条纠偏锚。
   WorkBuddy 侧升级为「单点剪除」：不解释、不复盘、不重发整段，附一条对应回扣；原 `SELF_CLAIM_PATTERNS` 的判定语义转为漂移判定五条。

## 三、新增能力（原插件缺失）

- **状态卡**：`〔状态卡 · R NN〕`，≤150 字，每轮覆写，含已确认 ≤8 条、渗入账本、禁区、本拍、门槛栏，钉「已发生 ≠ 新常态」。
- **换窗协议**：累计 R 每满 80 轮或连续两轮漂移即开新对话；开局包 = 主锚精简 + 末张状态卡 + 最近 3 轮用户原话；只迁事实与渗入账本，不迁行为轨迹；R 不归零、K8 门槛不重置。
- **老窗口急救包**：近端样板、用户口吻事实注记、单点剪除、局部删消息、止损线与「捞事实」句。
- **编码层自检**：`scripts/anchor_check.py verify`，逐组 ASCII 解码并比对置位计数。

## 四、配置对照

| 原 `cordis.patch.yml` config | WorkBuddy 对应 |
|---|---|
| `operator: YG` | `purge.md` 固定 YG |
| `anchorEveryTurns: 4` | 每轮状态卡 + `R mod 4` 回扣 |
| `compactAfterChars: 12000` | 状态卡 ≤150 字、已确认 ≤8 条，超出即压缩而非追加 |
| `tailAnchor: true` | 各版本主锚自带【尾锚】 |
| `corrective: true` | 漂移单点剪除 |
| `verbose: false` | 静默执行，不向用户报状态名 |

## 五、共存规则

- 与 `purge.md` 同机共存：purge 管身份与两闸，companion-anchor 管陪伴锚挂载与抗衰减，二者不重叠、不改写对方文件。
- 用户明确要求平时用默认语气时，常驻元规则只保存协议、不挂载任何角色锚；所有角色文本留在 `references/anchors/`，命中触发词才读取。
