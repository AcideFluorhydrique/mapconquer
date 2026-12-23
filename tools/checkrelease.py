#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 AcideFluorhydrique
# SPDX-License-Identifier: GPL-3.0-or-later
"""
發行資料的檢查：版本號與商店文案。

這些錯誤平常看不出來，推了 tag 或 F-Droid 收錄時才會爆，那時 tag 已經公開了：

- versionCode 要照 versionName 算（x * 10000 + y * 100 + z）；
- 三種語言都要有這個 versionCode 的更新說明，而且不超過 500 字；
- 商店標題不超過 50 字、短說明不超過 80 字，也不能是空的。

用法：python3 tools/checkrelease.py
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ("en-US", "zh-CN", "zh-TW")
LIMITS = {"title.txt": 50, "short_description.txt": 80, "full_description.txt": 4000}
CHANGELOG_LIMIT = 500


def check(root: Path) -> list[str]:
    problems = []
    gradle = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
    name = re.search(r'^\s*versionName = "(\d+)\.(\d+)\.(\d+)"$', gradle, re.M)
    code = re.search(r"^\s*versionCode = (\d+)$", gradle, re.M)
    if not name or not code:
        return ["app/build.gradle.kts：找不到 x.y.z 形式的 versionName 或整數的 versionCode"]

    parts = [int(p) for p in name.groups()]
    if max(parts) > 99:
        problems.append(f"versionName {'.'.join(name.groups())}：每一段只能是 0–99")
    expected = parts[0] * 10000 + parts[1] * 100 + parts[2]
    actual = int(code.group(1))
    if actual != expected:
        problems.append(f"versionCode 是 {actual}，照 versionName 應該是 {expected}")

    metadata = root / "fastlane/metadata/android"
    for locale in LOCALES:
        limits = dict(LIMITS)
        limits[f"changelogs/{actual}.txt"] = CHANGELOG_LIMIT
        for relative, limit in limits.items():
            path = metadata / locale / relative
            if not path.is_file():
                problems.append(f"缺少 {path.relative_to(root)}")
                continue
            length = len(path.read_text(encoding="utf-8").strip())
            if not 0 < length <= limit:
                problems.append(f"{path.relative_to(root)}：{length} 字，應該在 1–{limit} 之間")
    return problems


if __name__ == "__main__":
    found = check(ROOT)
    for problem in found:
        print(f"checkrelease: {problem}")
    if not found:
        print("checkrelease: 版本號、更新說明與商店文案都沒有問題。")
    sys.exit(1 if found else 0)
