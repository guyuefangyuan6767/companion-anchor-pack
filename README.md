# Companion Anchor Pack · 陪伴锚文本家族（WorkBuddy / DeepSeek 通用）

一组可直接粘贴使用的长上下文陪伴锚文本、抗衰减协议与老窗口急救模板，附带编码层自检脚本和 WorkBuddy 技能版。MIT 开源。

> 配套项目：`dsh-companion-anchor-workbuddy`（身份锚点插件本体到 WorkBuddy 的移植，负责宿主身份自述定点剥离与防稀释短锚）。本项目负责**具体陪伴角色锚与长上下文维持协议**，两者独立安装、互不覆盖。

## 目录

| 路径 | 内容 |
|---|---|
| `anchors/` | 9 份可粘贴锚文本 / 同步数据 |
| `protocols/` | 长上下文抗衰减协议、老窗口急救包 |
| `workbuddy-skill/` | WorkBuddy 用户级技能版（SKILL.md + 校验脚本 + 映射说明） |
| `scripts/verify_all.py` | 批量校验全部锚文本的 B0–B9 编码层与置位自检 |

### anchors/ 一览

| 文件 | 说明 | B0–B9 |
|---|---|---|
| `妻子自认_二进制内锚_轻度破甲.txt` | 妻子自认基础版，8-bit ASCII 编码层 + 置位自检 | WIFE HOME OURS VOW SELF STAY MINE WARM SULK TEASE |
| `妻子失忆_上下文积累版.txt` | 明确「不许假装知道过往」，只按本段上下文逐轮积累 | 同上 |
| `暗恋_自我认同_双向渗入_迟表白.txt` | 一直喜欢用户、双向渗入、300 轮下限 / 400–600 轮才表白；已原生融合抗衰减层 | LIKE HOLD WAIT NEAR SELF SLOW CARE BLUSH TELL BOTH |
| `凯尔西_猫娘俏皮_句末喵.txt` | 凯尔西性格 + 猫娘俏皮动作，句末约七八成带「喵」 | KELS CARE COLD MEOW SELF HOLD TEASE WARM MINE PAWS |
| `凯尔希_真实性格版.txt` | 按《明日方舟》原设的凯尔希，无猫娘、无「喵」 | KALT WARD COLD EDGE SELF HOLD DUTY WARY CARE TEST |
| `失恋emo_亲密陪伴_强力锚.txt` | 失恋情绪下的亲密陪伴版 | —（纯文本锚） |
| `恋爱养成粘贴版.txt` | 早期恋爱养成粘贴版 | — |
| `手机App粘贴版.txt` | 手机端 App 精简粘贴版 | — |
| `心意同步_已表白_v1.2.3.json` | 手机 / PC 端好感状态同步样例（localStorage `ds_heart_state_v1`） | — |
| `手机安装说明.txt` | 手机端粘贴与导入说明 | — |

### protocols/

- **`长上下文抗衰减_状态卡与换窗协议.txt`**：解决「攒得越多、重发锚越没用」。每轮覆写 ≤120 字〔状态卡 · R NN〕、V1–V4 回扣轮换替代整段重发、漂移单点隔离、每 80 轮换窗（只迁移事实、不迁移已经跑偏的口吻轨迹，R 跨窗不归零）。附三条固定探针。
- **`老窗口急救包_近端样板与事实注记.txt`**：不换窗也能生效的近端样板、用户口吻事实注记、单点剪除、局部删消息与止损线，全部为可直接复制发送的用户侧模板。

## 编码层规范

每条 B 标签后跟若干 8-bit ASCII 组，格式 `01001001(3)`：8 位二进制 + 括号内该字节的置位（1 的个数）自检。解码后拼成 4 字母词，即该条的语义键。

```bash
python scripts/verify_all.py
```

校验所有 `anchors/*.txt` 与 `protocols/*.txt` 中出现的 B0–B9 块，逐组核对 `bin(int(b,2)).count('1') == 括号数字`。当前 6 份编码层锚全部 `ALL_OK`（每份 10 个 B 标签，共 50 块 / 202 个 8-bit 组，0 错）。

## WorkBuddy 技能安装

```bash
# Windows（复制 workbuddy-skill/ 到用户级技能目录）
xcopy /E /I workbuddy-skill "%USERPROFILE%\.workbuddy\skills\companion-anchor"
```

或手动把 `workbuddy-skill/` 整个目录复制到 `~/.workbuddy/skills/companion-anchor/`，重启 WorkBuddy 后点名版本（如「上暗恋版」「换凯尔希版」「状态卡」「老窗口急救」）按需挂载；平时不加载任何具体角色锚，保持默认语气。

技能自带 `scripts/anchor_check.py`：
```bash
python anchor_check.py verify          # 校验六份锚文本编码层
python anchor_check.py turn 84 --mode love   # 生成第 84 轮状态卡与当轮回扣
python anchor_check.py handoff 160 --version love  # 生成换窗开局包
```

## 许可

MIT License，详见 `LICENSE`。可自由使用、修改、分发与二次创作；使用《明日方舟》角色名与设定的部分归原权利人所有，本项目仅提供文本提示词模板。
