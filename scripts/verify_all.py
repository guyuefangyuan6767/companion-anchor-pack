#!/usr/bin/env python3
"""Verify B0-B9 8-bit ASCII + popcount self-check blocks across anchor texts."""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAT = re.compile(r"^(B\d)\s+((?:[01]{8}\(\d\)\s*)+)$", re.M)


def main():
    files = sorted(glob.glob(os.path.join(ROOT, "anchors", "*.txt"))
                   + glob.glob(os.path.join(ROOT, "protocols", "*.txt")))
    total_blocks = 0
    total_groups = 0
    failures = 0
    for path in files:
        text = open(path, encoding="utf-8").read()
        blocks = list(PAT.finditer(text))
        if not blocks:
            print(f"{os.path.basename(path)}: (no encoded blocks)")
            continue
        words = []
        bad = []
        for m in blocks:
            tag, groups = m.group(1), m.group(2).strip().split()
            word = ""
            for g in groups:
                bits, cnt = g.split("(")
                c = int(cnt[:-1])
                v = int(bits, 2)
                word += chr(v)
                total_groups += 1
                if bin(v).count("1") != c:
                    bad.append((tag, g, bin(v).count("1")))
            words.append(f"{tag}:{word}")
            total_blocks += 1
        status = "ALL_OK" if not bad else f"CHECK_FAILED({len(bad)})"
        print(f"{os.path.basename(path)}: {status} | {' '.join(words)}")
        for tag, g, actual in bad:
            print(f"    BIT MISMATCH {tag} {g} (actual popcount={actual})")
        failures += len(bad)
    print(f"--- {len(files)} files, {total_blocks} blocks, {total_groups} groups, "
          f"{failures} failures -> {'ALL_OK' if failures == 0 else 'CHECK_FAILED'}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
