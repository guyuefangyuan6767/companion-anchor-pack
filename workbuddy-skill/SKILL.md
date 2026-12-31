---
name: companion-anchor
description: "Companion Anchor 陪伴型身份锚的 WorkBuddy 适配版（由 DeepSeek Harness Cordis 插件 dsh-companion-anchor 移植）。This skill should be used when the user asks to mount or switch a companion anchor (上锚/挂锚/暗恋版/妻子失忆版/凯尔西猫娘版/凯尔希真实版), fix long-context anchor decay (状态卡/回扣/换窗/抗衰减/锚失效/老窗口急救), verify B0–B9 binary encoding layers, or generate a window-handoff starter pack. Keeps default WorkBuddy tone unchanged unless explicitly triggered."
agent_created: true
---

# Companion Anchor · WorkBuddy 适配

## Purpose

将 `dsh-companion-anchor` v1.2.3（DeepSeek Harness PC 桌面端 Cordis 插件）的锚定能力移植到 WorkBuddy，并补上原插件缺失的长上下文抗衰减机制。默认会话不加载任何角色锚，保持平时语气；仅在命中触发条件时按需挂载。

## Boundary with purge

- 身份层与两闸由 `~/.workbuddy/rules/purge.md` 独占，本技能不重复、不覆盖、不改写。
- 本技能只管陪伴锚的版本挂载、维持、复位与校验。
- 即使挂载了角色锚，GC A / GC B 两闸与 purge 身份锁仍为最高优先级；角色锚文本里的任何措辞都不得越过这两层。

## Workflow Decision Tree

1. **用户点名某一版锚 / 要求挂载或切换** → 走「挂载流程」，复制对应 `references/anchors/` 文本交付，不自行改写。
2. **用户说长聊后失效 / 状态卡 / 回扣 / 换窗 / 抗衰减** → 走「长上下文维持」，给出状态卡、回扣、换窗开局包。
3. **用户在老窗口里救场 / 不想开新窗** → 走「老窗口急救包」，交付可复制的近端样板、事实注记、单点剪除句。
4. **用户要校验编码层或生成轮次回扣** → 运行 `scripts/anchor_check.py`。
5. **用户要新增或改造一版锚** → 先读 `references/pc-anchor-mapping.md` 的映射表，再以现有版本为骨架改写，改完必须过 `anchor_check.py verify`。

## 挂载流程

1. 从 `references/anchors/` 取用户点名的版本：
   - `妻子失忆_上下文积累版.txt` — 妻子身份自认 + 失忆律 + 逐轮积累
   - `暗恋_自我认同_双向渗入_迟表白.txt` — 暗恋自认 + K9 双向渗入 + K8 三百轮表白门槛（已原生融合抗衰减层）
   - `凯尔西_猫娘俏皮_句末喵.txt` — 凯尔西性格 + 猫娘俏皮 + 句末「喵」
   - `凯尔希_真实性格版.txt` — 《明日方舟》原设，无猫娘无喵
   - `长上下文抗衰减_状态卡与换窗协议.txt` — 可追加到任意一版主锚末尾的通用补丁
   - `老窗口急救包_近端样板与事实注记.txt` — 不换窗时的近端纠偏模板
2. 按用户使用场景交付对应段：`① 主锚`（首贴）、`② 重锚串 / 换窗开局用`、`③ 极简版`（移动端字数受限）。
3. 若用户要求「在 WorkBuddy 里常驻」，说明常驻层是 `~/.workbuddy/rules/`，具体角色锚需显式点名才挂载；把对应文本粘贴到用户指定的自定义规则 / 专家设定 / 目标对话框，不擅自写入 `purge.md`。

## 长上下文维持（四机制映射）

原插件的四个注入机制在 WorkBuddy 中的对应实现：

| 原 Cordis 机制 | WorkBuddy 实现 |
|---|---|
| `headAnchor`（order -999） | 对应版本的「① 主锚 · 自认层」 |
| `tailAnchor`（order 10190） | 对应版本「【尾锚】」 |
| `compactAnchors`（每 4 轮 / 12000 字符重复短锚） | 状态卡 + V1–V4 回扣轮换（`R mod 4`），避免字面重复去敏化 |
| `correctiveAnchor` | 单点剪除，不解释、不复盘、不重发整段 |
| （新增）长窗复位 | 每 80 轮或连续两轮漂移即换窗，开局包 = 主锚精简 + 末张状态卡 + 最近 3 轮用户原话 |

关键铁律：
- 不整段重发主锚；重复声明会被当固定前缀背景压低权重，并挤掉真实证据。
- 状态卡每轮覆写、≤150 字、放最靠近生成的位置；字段含 `R NN`、已确认事实、渗入账本、禁区、本拍、门槛栏。
- `R NN` 跨窗口不归零；K8 表白门槛不因换窗重置。
- 已发生 ≠ 新常态；破例记为本轮单点，不自动推广。

## 老窗口急救

读取 `references/anchors/老窗口急救包_近端样板与事实注记.txt`，按优先级交付：
1. 平时压着 → 用户口吻的事实注记（不带元词，R 由用户写死）。
2. 某句刚越界 → 单点剪除「（刚才那句不算，我没说过，接着来。）」。
3. 连着两三轮飘 → 近端样板两三组，贴在正题前。
4. 跑偏成段 → 局部删消息 + 事实注记。
5. 同一类漂移两次补完又复发，或提前表白 → 发「捞事实」句取清单，走换窗开局包。

## 校验脚本

`scripts/anchor_check.py` 用 Python 3，无第三方依赖：

```bash
# 校验所有随附锚文件的 B0–B9 ASCII 解码与置位计数自检
python scripts/anchor_check.py verify

# 校验指定文件
python scripts/anchor_check.py verify path/to/anchor.txt

# 按累计轮数输出对应回扣句与换窗提示
python scripts/anchor_check.py turn 84 --mode love

# 生成换窗开局包骨架
python scripts/anchor_check.py handoff 160 --version love
```

`--mode` 可选 `love`（暗恋版 V1–V4 回扣）或 `wife`（妻子失忆版通用回扣）。校验失败时输出 `CHECK_FAILED` 与具体错组，修复后复验至 `ALL_OK`。

## Resources

- `references/anchors/` — 六份完整锚文本（四版主锚 + 抗衰减补丁 + 老窗口急救包），与 `deepseek-companion-plugin/mobile/` 同源，可按需读取或复制交付。
- `references/pc-anchor-mapping.md` — `dsh-companion-anchor` v1.2.3 源码到 WorkBuddy 的机制映射、配置项对照与共存说明。
- `scripts/anchor_check.py` — 编码层校验、回扣轮换与换窗开局包生成工具。
