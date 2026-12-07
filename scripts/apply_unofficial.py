#!/usr/bin/env python3
"""Apply the Dynamics 0.1.18 Unofficial patchset to a clean upstream checkout."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


def replace_once(root: Path, relative: str, old: str, new: str) -> None:
    path = root / relative
    if not path.is_file():
        raise RuntimeError(f"Required upstream file is missing: {relative}")
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(
            f"Patch guard failed for {relative}: expected one match, found {count}. "
            "The pinned upstream source may have changed."
        )
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


def apply(source: Path) -> None:
    # Keep the original package id and Xposed entry points: SystemUI hooks rely on them.
    replace_once(
        source, "app/build.gradle",
        "versionCode 123",
        "versionCode 124",
    )
    replace_once(
        source, "app/build.gradle",
        "versionName providers.gradleProperty('localVersionName').getOrElse('0.1.17')",
        "versionName providers.gradleProperty('localVersionName').getOrElse('0.1.18 Unofficial')",
    )

    # Cinematic calibration: quicker response, controlled overshoot, and smooth settling.
    motion = "app/src/main/java/dev/android/dynamicisland/island/graphics/Motion.java"
    for name, old, new in [
        ("PILL_GROW", "0.42f, 0.6f", "0.36f, 0.68f"),
        ("PILL_DROP", "0.36f, 0.55f", "0.40f, 0.62f"),
        ("PILL_RESIZE", "0.34f, 0.72f", "0.31f, 0.78f"),
        ("PILL_SHRINK", "0.32f, 0.78f", "0.28f, 0.86f"),
        ("PILL_GATHER", "0.36f, 0.7f", "0.35f, 0.76f"),
        ("PILL_REGROW", "0.4f, 0.58f", "0.38f, 0.66f"),
        ("CARD_DROP", "0.5f, 0.66f", "0.44f, 0.72f"),
        ("CARD_WIDEN", "0.44f, 0.68f", "0.39f, 0.76f"),
        ("CARD_GROW", "0.5f, 0.64f", "0.45f, 0.72f"),
        ("CARD_RETURN", "0.3f, 0.9f", "0.29f, 0.94f"),
        ("CARD_FOLD", "0.3f, 0.9f", "0.29f, 0.94f"),
        ("BUBBLE_SPLIT", "0.46f, 0.56f", "0.42f, 0.66f"),
        ("BUBBLE_MERGE", "0.32f, 0.82f", "0.30f, 0.88f"),
        ("RUBBER_RELEASE", "0.44f, 0.5f", "0.40f, 0.62f"),
        ("PRESS_DOWN", "0.18f, 0.9f", "0.16f, 0.95f"),
        ("PRESS_UP", "0.34f, 0.5f", "0.30f, 0.68f"),
    ]:
        old_line = f"public static final Motion {name} = new Motion({old});"
        new_line = f"public static final Motion {name} = new Motion({new});"
        replace_once(source, motion, old_line, new_line)

    # Give the pill-to-card bridge a more continuous, rounded liquid connection.
    bridge = "app/src/main/java/dev/android/dynamicisland/island/graphics/LiquidBridge.java"
    for old_line, new_line in [
        ("private static final float MERGE_MS = 110.0f;", "private static final float MERGE_MS = 140.0f;"),
        ("private static final float RECOIL_DECAY_MS = 75.0f;", "private static final float RECOIL_DECAY_MS = 90.0f;"),
        ("private static final float RECOIL_PERIOD_MS = 190.0f;", "private static final float RECOIL_PERIOD_MS = 215.0f;"),
        ("private static final long RECOIL_MS = 420;", "private static final long RECOIL_MS = 460;"),
        ("private static final float BASE_STRETCHED = 0.55f;", "private static final float BASE_STRETCHED = 0.60f;"),
        ("private static final float FLARE = 0.62f;", "private static final float FLARE = 0.68f;"),
        ("private static final float WAIST_HANDLE = 0.28f;", "private static final float WAIST_HANDLE = 0.30f;"),
    ]:
        replace_once(source, bridge, old_line, new_line)

    # Make frosted glass the first-run material. An explicitly saved Classic choice is preserved.
    module_settings = "app/src/main/java/dev/android/dynamicisland/settings/ModuleSettings.java"
    replace_once(
        source, module_settings,
        "private static volatile int materialStyle = MATERIAL_CLASSIC;",
        "private static volatile int materialStyle = MATERIAL_FROSTED;",
    )
    replace_once(
        source, module_settings,
        "return source.getInt(KEY_MATERIAL_STYLE, MATERIAL_CLASSIC) == MATERIAL_FROSTED ? MATERIAL_FROSTED : MATERIAL_CLASSIC;",
        "return source.getInt(KEY_MATERIAL_STYLE, MATERIAL_FROSTED) == MATERIAL_FROSTED ? MATERIAL_FROSTED : MATERIAL_CLASSIC;",
    )

    # Keep the unofficial status visible in the actual Android settings app.
    strings = "app/src/main/res/values/strings.xml"
    replace_once(
        source, strings,
        "<string name=\"xposed_description\">Dynamic Island in the style of ColorOS / HyperOS: replaces the One UI Now Bar status bar capsule.</string>",
        "<string name=\"xposed_description\">Unofficial community build inspired by iOS 27. Brings Dynamic Island-style live cards to Samsung One UI.</string>",
    )
    replace_once(
        source, strings,
        "</resources>",
        '    <string name="unofficial_title" translatable="false">Unofficial community build</string>\n'
        '    <string name="unofficial_summary" translatable="false">Independent 0.1.18 community version based on the original project by sampple-korea. Not affiliated with or endorsed by the original developer.</string>\n'
        "</resources>",
    )

    activity = "app/src/main/java/dev/android/dynamicisland/settings/SettingsActivity.java"
    version_row = 'ui.actionRow(information, getString(R.string.hub_version), "Dynamic Island " + version(), null);'
    replace_once(
        source, activity, version_row,
        version_row + '\n        ui.actionRow(information, getString(R.string.unofficial_title), getString(R.string.unofficial_summary), null);',
    )

    # Align the upstream material regression with the new first-run Frosted default.
    material_test = "app/src/test/java/dev/android/dynamicisland/settings/MaterialStyleTest.java"
    replace_once(
        source, material_test,
        "classicDefaultAndExplicitFrostedPersistWithoutChangingOtherAppearancePreferences",
        "frostedDefaultAndExplicitClassicPersistWithoutChangingOtherAppearancePreferences",
    )
    replace_once(
        source, material_test,
        "prefs.edit().clear().putInt(ModuleSettings.KEY_GLOW_COLOUR,0xffccbbaa).commit();\\n"
        "        ModuleSettings.configurePreview(prefs);assertFalse(ModuleSettings.frostedMaterial());",
        "prefs.edit().clear().putInt(ModuleSettings.KEY_GLOW_COLOUR,0xffccbbaa).commit();\\n"
        "        ModuleSettings.configurePreview(prefs);assertTrue(ModuleSettings.frostedMaterial());",
    )

    test_relative = Path("app/src/test/java/dev/android/dynamicisland/island/graphics/CinematicMotionProfileTest.java")
    test_source = Path(__file__).resolve().parent.parent / test_relative
    if not test_source.is_file():
        raise RuntimeError("The Dynamics cinematic motion regression test is missing")
    test_target = source / test_relative
    test_target.parent.mkdir(parents=True, exist_ok=True)
    test_target.write_text(test_source.read_text(encoding="utf-8"), encoding="utf-8")

    notes = source / "docs/release-notes/0.1.18-unofficial.md"
    notes.parent.mkdir(parents=True, exist_ok=True)
    notes.write_text(
        "# Dynamic Island 0.1.18 Unofficial\n\n"
        "**Independent community build** based on Dynamic Island by sampple-korea. "
        "This build is not affiliated with or endorsed by the original developer. "
        "The original MIT license and credits are preserved.\n\n"
        "## 0.1.18 changes\n\n"
        "- Recalibrated the existing spring motion language for a tighter, more cinematic response.\n"
        "- Smoothed pill/card liquid-bridge merging and recoil.\n"
        "- Selected the existing GPU frosted material as the first-run card material; an explicitly saved Classic choice remains unchanged. "
        "The renderer keeps its existing fallback and low-performance safeguards.\n"
        "- Added a visible unofficial-build notice in Settings → App info.\n"
        "- Preserved the upstream activity sources, Samsung SystemUI hooks, gesture handling, settings and crash guard.\n\n"
        "## Compatibility\n\n"
        "The upstream baseline targets Android 15+ and Samsung One UI. The APK must be tested on the target device and firmware; "
        "a successful CI build does not by itself prove runtime compatibility.\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Path to the checked-out upstream Android project")
    args = parser.parse_args()
    source = args.source.resolve()
    if not (source / "app/build.gradle").is_file():
        parser.error(f"{source} does not look like the upstream project root")
    try:
        apply(source)
    except (OSError, RuntimeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Applied Dynamic Island 0.1.18 Unofficial patchset.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
