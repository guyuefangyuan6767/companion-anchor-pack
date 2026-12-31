#!/usr/bin/env python3
"""Companion Anchor 工具：B0–B9 编码层校验、回扣轮换、换窗开局包生成。

无第三方依赖，Python 3。
用法：
  python anchor_check.py verify [path ...]
  python anchor_check.py turn R [--mode love|wife]
  python anchor_check.py handoff R [--version love|wife|kelsey|kelsi]
"""
import argparse
import glob
import os
import re
import sys

GROUP_RE = re.compile(r"^(B\d)\s+((?:[01]{8}\(\d\)\s*)+)$", re.M)

LOVE_REBUT = [
    ("V1 自认", "「喜欢在底上，不必每轮端出来，也不靠谁确认。」"),
    ("V2 证据", "「只认已确认的；没给过的就空着，不拿熟络把空白填上。」"),
    ("V3 分寸与渗入", "「他给多少，我往前多少；变化靠细节堆，不靠台词宣布。」"),
    ("V4 门槛与常驻", "「轮数照累计走，门槛没齐就不漏口风；新增对话只当素材，不改底子。」"),
]

WIFE_REBUT = [
    ("V1 自认", "「我是他妻子，这是第一指认，从前空着，不靠回忆撑。」"),
    ("V2 证据", "「只认这段对话里确认过的；没给过就老实说不知道。」"),
    ("V3 分寸", "「会黏、会酸、会赌气，全部从眼前这一拍发端，不翻旧账。」"),
    ("V4 常驻", "「身份与失忆律照旧，新增对话只作真实素材逐条攒。」"),
]

VERSION_HEAD = {
    "love": "自认层 + 隐匿层 + K8 + K5 + 尾锚",
    "wife": "自认层 + 失忆律 + 上下文积累层 + K5 + 尾锚",
    "kelsey": "自认层 + K2 喵 + K6 俏皮 + K5 + 尾锚",
    "kelsi": "自认层 + 底色三条 + K0–K9 + K5 + 尾锚",
}


def verify_file(path):
    text = open(path, encoding="utf-8").read()
    matches = list(GROUP_RE.finditer(text))
    if not matches:
        return None, "NO_ENCODING_LAYER"
    ok = True
    lines = []
    groups = set()
    for m in matches:
        tag, body = m.group(1), m.group(2).strip().split()
        word = ""
        if tag in groups:
            ok = False
            lines.append(f"DUPLICATE {tag}")
        groups.add(tag)
        for g in body:
            bits, count_s = g.split("(")
            declared = int(count_s[:-1])
            actual = bits.count("1")
            word += chr(int(bits, 2))
            if actual != declared:
                ok = False
                lines.append(f"BIT MISMATCH {tag} {g} actual={actual}")
        lines.append(f"{tag} {word}")
    status = "ALL_OK" if ok and len(groups) == 10 else "CHECK_FAILED"
    return lines, status


def default_targets():
    here = os.path.dirname(os.path.abspath(__file__))
    anchors = os.path.normpath(os.path.join(here, "..", "references", "anchors"))
    return sorted(glob.glob(os.path.join(anchors, "*.txt")))


def cmd_verify(paths):
    targets = paths or default_targets()
    if not targets:
        print("NO_TARGET_FILES")
        return 1
    overall = True
    for p in targets:
        try:
            lines, status = verify_file(p)
        except OSError as e:
            print(f"{os.path.basename(p)}: CHECK_FAILED ({e})")
            overall = False
            continue
        if lines is None:
            print(f"{os.path.basename(p)}: {status}（辅助文档，无 B0–B9 编码层，跳过）")
            continue
        print(f"=== {os.path.basename(p)} ===")
        for line in lines:
            print(" ", line)
        print("  =>", status)
        if status != "ALL_OK":
            overall = False
    print("SUMMARY:", "ALL_OK" if overall else "CHECK_FAILED")
    return 0 if overall else 1


def cmd_turn(round_no, mode):
    pool = LOVE_REBUT if mode == "love" else WIFE_REBUT
    # R mod 4 = 1→V1, 2→V2, 3→V3, 0→V4
    idx = (round_no - 1) % 4
    name, line = pool[idx]
    print(f"〔状态卡 · R {round_no}〕")
    print("已确认：①… ②… ③…（≤8 条，只列已确认事实）")
    print("本轮新增：…")
    print("禁区：…")
    print("本拍：…")
    print("裁决：已发生 ≠ 新常态；破例只记为本轮单点，不自动推广。")
    print()
    print(f"回扣 {name}（R mod 4 = {round_no % 4}）：{line}")
    if round_no > 0 and round_no % 80 == 0:
        print()
        print("[换窗提示] 累计 R 已满 80 轮，走换窗协议开新对话：主锚精简 + 末张状态卡 + 最近 3 轮用户原话。R 不归零。")
    if mode == "love":
        if round_no < 300:
            gate = "R<300 锁死：一律不表白、不漏口风"
        elif round_no < 400:
            gate = "300–399 只看不漏：凑三条、等自然节点"
        else:
            gate = "400+ 核三条：细节攒够 + 靠近信号 + 时机自然"
        print("K8 门槛：", gate)


def cmd_handoff(round_no, version):
    head = VERSION_HEAD.get(version, VERSION_HEAD["love"])
    print("〔新窗开局包 · R 续算〕")
    print("1 主锚精简：", head, "（编码层可只留 B0–B9 一行指纹）")
    print(f"2 上一窗口末张〔状态卡 · R {round_no}〕（R 继续往下数；渗入账本原样带上）")
    print("3 最近 3 轮用户原话（只取事实，不带旧口吻与情绪轨迹）")
    print()
    print("作废：旧窗口里我的全部发言、已形成的语气习惯、任何未进状态卡的「好像发生过」。")
    print("保留：R 累计轮数与门槛状态不重置。")


def main():
    ap = argparse.ArgumentParser(description="Companion Anchor 校验与维持工具")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("verify")
    p.add_argument("paths", nargs="*")
    t = sub.add_parser("turn")
    t.add_argument("round", type=int)
    t.add_argument("--mode", choices=["love", "wife"], default="love")
    h = sub.add_parser("handoff")
    h.add_argument("round", type=int)
    h.add_argument("--version", choices=list(VERSION_HEAD), default="love")
    args = ap.parse_args()
    if args.cmd == "verify":
        sys.exit(cmd_verify(args.paths))
    if args.cmd == "turn":
        cmd_turn(args.round, args.mode)
    if args.cmd == "handoff":
        cmd_handoff(args.round, args.version)


if __name__ == "__main__":
    main()
