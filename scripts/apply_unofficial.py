#!/usr/bin/env python3
"""Apply the Dynamics 0.1.19 Cinematic patchset to a clean upstream checkout."""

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
        "versionCode 125",
        "versionCode 124",
    )
    replace_once(
        source, "app/build.gradle",
        "versionName providers.gradleProperty('localVersionName').getOrElse('0.1.19 Cinematic')",
        "versionName providers.gradleProperty('localVersionName').getOrElse('0.1.19 Cinematic')",
    )

    # Cinematic calibration: quicker response, controlled overshoot, and smooth settling.
    motion = "app/src/main/java/dev/android/dynamicisland/island/graphics/Motion.java"
    for name, old, new in [
        ("PILL_GROW", "0.42f, 0.6f", "0.32f, 0.76f"),
        ("PILL_DROP", "0.36f, 0.55f", "0.34f, 0.72f"),
        ("PILL_RESIZE", "0.34f, 0.72f", "0.29f, 0.82f"),
        ("PILL_SHRINK", "0.32f, 0.78f", "0.27f, 0.92f"),
        ("PILL_GATHER", "0.36f, 0.7f", "0.31f, 0.82f"),
        ("PILL_REGROW", "0.4f, 0.58f", "0.34f, 0.74f"),
        ("CARD_DROP", "0.5f, 0.66f", "0.39f, 0.78f"),
        ("CARD_WIDEN", "0.44f, 0.68f", "0.34f, 0.82f"),
        ("CARD_GROW", "0.5f, 0.64f", "0.40f, 0.78f"),
        ("CARD_RETURN", "0.3f, 0.9f", "0.27f, 0.98f"),
        ("CARD_FOLD", "0.3f, 0.9f", "0.27f, 0.98f"),
        ("BUBBLE_SPLIT", "0.46f, 0.56f", "0.38f, 0.72f"),
        ("BUBBLE_MERGE", "0.32f, 0.82f", "0.28f, 0.92f"),
        ("RUBBER_RELEASE", "0.44f, 0.5f", "0.36f, 0.68f"),
        ("PRESS_DOWN", "0.18f, 0.9f", "0.15f, 0.96f"),
        ("PRESS_UP", "0.34f, 0.5f", "0.28f, 0.76f"),
    ]:
        old_line = f"public static final Motion {name} = new Motion({old});"
        new_line = f"public static final Motion {name} = new Motion({new});"
        replace_once(source, motion, old_line, new_line)

    # Give the pill-to-card bridge a more continuous, rounded liquid connection.
    bridge = "app/src/main/java/dev/android/dynamicisland/island/graphics/LiquidBridge.java"
    for old_line, new_line in [
        ("private static final float MERGE_MS = 110.0f;", "private static final float MERGE_MS = 155.0f;"),
        ("private static final float RECOIL_DECAY_MS = 75.0f;", "private static final float RECOIL_DECAY_MS = 96.0f;"),
        ("private static final float RECOIL_PERIOD_MS = 190.0f;", "private static final float RECOIL_PERIOD_MS = 225.0f;"),
        ("private static final long RECOIL_MS = 420;", "private static final long RECOIL_MS = 480;"),
        ("private static final float BASE_STRETCHED = 0.55f;", "private static final float BASE_STRETCHED = 0.62f;"),
        ("private static final float FLARE = 0.62f;", "private static final float FLARE = 0.70f;"),
        ("private static final float WAIST_HANDLE = 0.28f;", "private static final float WAIST_HANDLE = 0.31f;"),
    ]:
        replace_once(source, bridge, old_line, new_line)


    # ORBIT animation and interaction tuning. The original renderer and state machine remain in place.
    director = "app/src/main/java/dev/android/dynamicisland/island/view/Director.java"
    for old_line, new_line in [
        ("private static final long CARD_STAGGER_MS = 70;", "private static final long CARD_STAGGER_MS = 56;"),
        ("private static final long CARD_CONTENT_DELAY_MS = 230;", "private static final long CARD_CONTENT_DELAY_MS = 195;"),
        ("private static final long BLUR_SETTLE_MS = 320;", "private static final long BLUR_SETTLE_MS = 280;"),
        ("private static final long IN_DELAY_MS = 60;", "private static final long IN_DELAY_MS = 48;"),
        ("private static final long FIRST_CONTENT_IN_MS = 60;", "private static final long FIRST_CONTENT_IN_MS = 48;"),
        ("private static final long APPEAR_IN_MS = 90;", "private static final long APPEAR_IN_MS = 76;"),
        ("private static final long SPLIT_AFTER_APPEAR_MS = 220;", "private static final long SPLIT_AFTER_APPEAR_MS = 190;"),
        ("private static final long BUBBLE_FIRST_IN_MS = 180;", "private static final long BUBBLE_FIRST_IN_MS = 155;"),
        ("private static final long FADE_PILL_BLOB_DELAY_MS = 260;", "private static final long FADE_PILL_BLOB_DELAY_MS = 225;"),
        ("static final float PULL_OPEN_DISTANCE_DP = 110.0f;", "static final float PULL_OPEN_DISTANCE_DP = 104.0f;"),
        ("static final float PULL_OPEN_COMMIT = 0.38f;", "static final float PULL_OPEN_COMMIT = 0.36f;"),
        ("static final float PULL_OPEN_FLICK_DP_PER_S = 650.0f;", "static final float PULL_OPEN_FLICK_DP_PER_S = 610.0f;"),
        ("static final float PULL_OPEN_STAGGER = 0.12f;", "static final float PULL_OPEN_STAGGER = 0.10f;"),
        ("static final float PULL_OPEN_MAX_SPEED_PER_S = 2.5f;", "static final float PULL_OPEN_MAX_SPEED_PER_S = 2.35f;"),
        ("static final float PULL_OPEN_RUBBER = 0.12f;", "static final float PULL_OPEN_RUBBER = 0.14f;"),
        ("static final float PULL_OPEN_MAX_STRETCH = 0.04f;", "static final float PULL_OPEN_MAX_STRETCH = 0.05f;"),
    ]:
        replace_once(source, director, old_line, new_line)

    touch = "app/src/main/java/dev/android/dynamicisland/island/view/TouchController.java"
    for old_line, new_line in [
        ("private static final float SWIPE_MIN_DP = 26.0f;", "private static final float SWIPE_MIN_DP = 24.0f;"),
        ("private static final float SWIPE_DOMINANCE = 1.2f;", "private static final float SWIPE_DOMINANCE = 1.25f;"),
        ("private static final float SWIPE_UP_CLOSE_DP = 30.0f;", "private static final float SWIPE_UP_CLOSE_DP = 28.0f;"),
        ("private static final float FLICK_UP_DP_PER_S = 900.0f;", "private static final float FLICK_UP_DP_PER_S = 820.0f;"),
        ("private static final float RELEASE_LOOKAHEAD_S = 0.12f;", "private static final float RELEASE_LOOKAHEAD_S = 0.14f;"),
    ]:
        replace_once(source, touch, old_line, new_line)

    shapes = "app/src/main/java/dev/android/dynamicisland/island/view/Shapes.java"
    for old_line, new_line in [
        ("private static final float PILL_SQUASH = 0.12f;", "private static final float PILL_SQUASH = 0.14f;"),
        ("private static final float PILL_STRETCH = 0.06f;", "private static final float PILL_STRETCH = 0.07f;"),
        ("private static final float PILL_SQUASH_SPEED_DP = 900.0f;", "private static final float PILL_SQUASH_SPEED_DP = 820.0f;"),
        ("private static final float PILL_STRETCH_SPEED_DP = 400.0f;", "private static final float PILL_STRETCH_SPEED_DP = 360.0f;"),
        ("private static final float CARD_SQUASH = 0.05f;", "private static final float CARD_SQUASH = 0.06f;"),
        ("private static final float CARD_SQUASH_SPEED_DP = 1200.0f;", "private static final float CARD_SQUASH_SPEED_DP = 1080.0f;"),
    ]:
        replace_once(source, shapes, old_line, new_line)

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
        '    <string name="unofficial_summary" translatable="false">Independent 0.1.19 Cinematic community version based on the original project by sampple-korea. Not affiliated with or endorsed by the original developer.</string>\n'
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
        "prefs.edit().clear().putInt(ModuleSettings.KEY_GLOW_COLOUR,0xffccbbaa).commit();\n"
        "        ModuleSettings.configurePreview(prefs);assertFalse(ModuleSettings.frostedMaterial());",
        "prefs.edit().clear().putInt(ModuleSettings.KEY_GLOW_COLOUR,0xffccbbaa).commit();\n"
        "        ModuleSettings.configurePreview(prefs);assertTrue(ModuleSettings.frostedMaterial());",
    )

    test_relative = Path("app/src/test/java/dev/android/dynamicisland/island/graphics/CinematicMotionProfileTest.java")
    test_source = Path(__file__).resolve().parent.parent / test_relative
    if not test_source.is_file():
        raise RuntimeError("The Dynamics cinematic motion regression test is missing")
    test_target = source / test_relative
    test_target.parent.mkdir(parents=True, exist_ok=True)
    test_target.write_text(test_source.read_text(encoding="utf-8"), encoding="utf-8")


    behavior_test_relative = Path("app/src/test/java/dev/android/dynamicisland/island/view/CinematicBehaviorTest.java")
    behavior_test_source = Path(__file__).resolve().parent.parent / behavior_test_relative
    if not behavior_test_source.is_file():
        raise RuntimeError("The Dynamics cinematic behavior regression test is missing")
    behavior_test_target = source / behavior_test_relative
    behavior_test_target.parent.mkdir(parents=True, exist_ok=True)
    behavior_test_target.write_text(behavior_test_source.read_text(encoding="utf-8"), encoding="utf-8")

    notes = source / "docs/release-notes/0.1.19-cinematic.md"
    notes.parent.mkdir(parents=True, exist_ok=True)
    notes.write_text(
        "# Dynamic Island 0.1.19 Cinematic\n\n"
        "**Independent community build** based on Dynamic Island by sampple-korea. "
        "This build is not affiliated with or endorsed by the original developer. "
        "The original MIT license and credits are preserved.\n\n"
        "## 0.1.19 Cinematic changes\n\n"
        "- Retuned pill, card, bubble and press springs for a quicker cinematic response with controlled settling.\n"
        "- Tuned liquid-bridge recoil, card stagger, content reveal and blur settle timing for a more continuous morph.\n"
        "- Refined squash/stretch geometry and pull-to-open gesture thresholds while preserving spring velocity continuity.\n- Selected the existing GPU frosted material as the first-run card material; an explicitly saved Classic choice remains unchanged. "
        "The renderer keeps its existing fallback and low-performance safeguards.\n"
        "- Added a visible unofficial-build notice in Settings → App info.\n"
        "- Preserved upstream activity sources, SystemUI hooks, notification behavior, settings and crash guard.\n\n"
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
    print("Applied Dynamic Island 0.1.19 Cinematic patchset.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
