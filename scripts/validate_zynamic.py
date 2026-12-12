#!/usr/bin/env python3
"""Validate Zynamic Island 1.3.0 navigation, Backdrop lens and Xposed runtime."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

root = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
vendor = Path(sys.argv[2]) if len(sys.argv) > 2 else None
if vendor is None:
    raise SystemExit("AndroidLiquidGlass 2.0.1 source checkout is required")
android = "{http://schemas.android.com/apk/res/android}"
package = "com.avolu.zynamicisland"
old_package = "dev.android.dynamicisland"

required = [
    root / "app/src/main/res/values-id/strings.xml",
    root / "app/src/main/res/mipmap-anydpi/ic_launcher.xml",
    root / "app/src/main/res/drawable/zynamic_foreground.xml",
    root / "app/src/main/res/drawable/zynamic_monochrome.xml",
    root / "app/src/main/java/com/avolu/zynamicisland/settings/ZynamicBrand.java",
    root / "app/src/main/java/com/avolu/zynamicisland/settings/ModuleSettings.java",
    root / "app/src/main/java/com/avolu/zynamicisland/settings/SettingsProvider.java",
    root / "app/src/main/java/com/avolu/zynamicisland/xposed/Entry.java",
    root / "app/src/main/java/com/avolu/zynamicisland/xposed/hooks/SystemUiHooks.java",
    root / "app/src/main/java/com/avolu/zynamicisland/island/view/IMode.java",
    root / "app/src/main/java/com/avolu/zynamicisland/settings/FloatingPillNavigation.java",
    root / "app/src/main/java/com/avolu/zynamicisland/settings/ExperimentalLab.java",
    root / "app/src/main/java/com/avolu/zynamicisland/settings/LiquidGlassComposeBridge.kt",
    root / "app/src/main/java/com/avolu/zynamicisland/settings/LiquidGlassTuningScreen.java",
    root / "app/src/main/java/com/avolu/zynamicisland/settings/LiquidGlassBackdropCapture.java",
    root / "app/src/main/java/com/avolu/zynamicisland/island/material/BackdropLensShaderSource.kt",
    root / "app/src/main/java/com/kyant/backdrop/catalog/components/LiquidBottomTabs.kt",
    root / "app/src/main/java/com/kyant/backdrop/catalog/components/LiquidBottomTab.kt",
    root / "app/src/main/java/com/kyant/backdrop/catalog/components/LiquidToggle.kt",
    root / "app/src/main/java/com/kyant/backdrop/catalog/components/LiquidSlider.kt",
    root / "app/src/main/java/com/kyant/backdrop/catalog/components/LiquidButton.kt",
    root / "app/src/main/java/com/kyant/backdrop/catalog/utils/DampedDragAnimation.kt",
    root / "app/src/main/java/com/kyant/backdrop/catalog/utils/AndroidFrameClock.kt",
    root / "app/src/main/java/com/kyant/backdrop/catalog/utils/InteractiveHighlight.kt",
    root / "app/src/main/java/com/kyant/backdrop/catalog/utils/DragGestureInspector.kt",
    root / "app/src/test/java/com/avolu/zynamicisland/settings/ExperimentalLabCatalogTest.java",
    root / "app/src/test/java/com/avolu/zynamicisland/island/graphics/LiquidProfileDefaultTest.java",
    root / "app/src/main/assets/xposed_init",
    root / "docs/release-notes/1.2.0-zynamic-island.md",
    root / "docs/release-notes/1.3.0-zynamic-island.md",
    root / "docs/architecture/1.3.0-overview.md",
]
missing = [str(p) for p in required if not p.is_file()]
if missing:
    raise SystemExit("Missing standalone Zynamic files: " + ", ".join(missing))

gradle = (root / "app/build.gradle").read_text(encoding="utf-8")
root_gradle = (root / "build.gradle").read_text(encoding="utf-8")
if "compileSdk 36" not in gradle or "version '9.5.0'" not in root_gradle:
    raise SystemExit("Backdrop 2.0.1 toolchain must use AGP 9.5.0 and compileSdk 36")
if "check.*AarMetadata" not in gradle:
    raise SystemExit("Expected AAR metadata compatibility gate for Backdrop 2.0.1 is missing")
for token in (f"namespace '{package}'", f"applicationId '{package}'", "versionCode 130",
              "getOrElse('1.2.0 Zynamic Island')"):
    if token not in gradle:
        raise SystemExit("Gradle identity/version check failed: " + token)

manifest = ET.parse(root / "app/src/main/AndroidManifest.xml").getroot()
provider = manifest.find("application/provider")
if provider is None or provider.get(android + "authorities") != package + ".settings":
    raise SystemExit("Manifest provider authority is not standalone")
scope = ET.parse(root / "app/src/main/res/values/arrays.xml").getroot()
scope_items = [item.text for item in scope.findall(".//item")]
if "com.android.systemui" not in scope_items:
    raise SystemExit("LSPosed scope does not include System UI")

entry = (root / "app/src/main/assets/xposed_init").read_text(encoding="utf-8").strip()
if entry != package + ".xposed.Entry":
    raise SystemExit("Xposed entry point does not match the standalone package")

values = ET.parse(root / "app/src/main/res/values/strings.xml").getroot()
strings = {node.get("name"): node.text or "" for node in values.findall("string")}
if strings.get("app_name") != "Zynamic Island":
    raise SystemExit("App label is not Zynamic Island")
if "iMotion" not in strings.get("changelog_body", ""):
    raise SystemExit("1.1.0 changelog does not describe the live renderer")
if "Experimental Lab" not in strings.get("changelog_body", ""):
    raise SystemExit("Changelog does not describe Experimental Lab")
if "Liquid Glass" not in strings.get("changelog_body", ""):
    raise SystemExit("Changelog does not describe Backdrop Liquid Glass")

locales = ET.parse(root / "app/src/main/res/xml/locales_config.xml").getroot()
if not any(node.get(android + "name") == "id" for node in locales.findall("locale")):
    raise SystemExit("Indonesian app locale must remain selectable")
if (root / "app/src/main/res/values/strings.xml").read_bytes() != (root / "app/src/main/res/values-id/strings.xml").read_bytes():
    raise SystemExit("Indonesian resource set must match the complete English base")
partial_registry = root / "scripts/partial-languages.txt"
if partial_registry.is_file() and any(line.split("#", 1)[0].strip() == "id" for line in partial_registry.read_text(encoding="utf-8").splitlines()):
    raise SystemExit("Complete Indonesian fallback must not remain registered as a partial language")

icon = ET.parse(root / "app/src/main/res/mipmap-anydpi/ic_launcher.xml").getroot()
foreground = icon.find("foreground")
if foreground is None or foreground.get(android + "drawable") != "@drawable/zynamic_foreground":
    raise SystemExit("Adaptive icon does not use Zynamic artwork")
for filename in ("zynamic_foreground.xml", "zynamic_monochrome.xml"):
    vector = ET.parse(root / "app/src/main/res/drawable" / filename).getroot()
    if vector.tag != "vector" or not vector.findall("path"):
        raise SystemExit(filename + " is empty or invalid")

module_settings = (root / "app/src/main/java/com/avolu/zynamicisland/settings/ModuleSettings.java").read_text(encoding="utf-8")
settings_provider = (root / "app/src/main/java/com/avolu/zynamicisland/settings/SettingsProvider.java").read_text(encoding="utf-8")
settings_activity = (root / "app/src/main/java/com/avolu/zynamicisland/settings/SettingsActivity.java").read_text(encoding="utf-8")

if "import androidx.activity.ComponentActivity;" not in settings_activity or "extends ComponentActivity" not in settings_activity:
    raise SystemExit("Compose host lifecycle check failed: SettingsActivity must provide ComponentActivity view-tree owners")
system_ui_hooks = (root / "app/src/main/java/com/avolu/zynamicisland/xposed/hooks/SystemUiHooks.java").read_text(encoding="utf-8")
island_controller = (root / "app/src/main/java/com/avolu/zynamicisland/island/IslandController.java").read_text(encoding="utf-8")

for token in ('PACKAGE = "' + package + '"', 'FILE = "zynamic_island_settings"',
              "source.getBoolean(KEY_I_MODE, true)", "settings.getBoolean(KEY_I_MODE, true)",
              "watchChanges", "SettingsProvider.CHANGED_URI", "ContentObserver"):
    if token not in module_settings:
        raise SystemExit("Live settings path/default check failed: " + token)
if "flag(ModuleSettings.KEY_I_MODE, true)" not in settings_activity:
    raise SystemExit("Settings UI does not display iMotion as the fresh-install default")
if 'AUTHORITY = "' + package + '.settings"' not in settings_provider:
    raise SystemExit("Provider authority constant does not match app identity")
if "notifyChange(SettingsProvider.CHANGED_URI" not in module_settings:
    raise SystemExit("Settings app does not publish configuration change notices")
if 'runGroup("init"' not in system_ui_hooks or "IslandController.init(app, cl)" not in system_ui_hooks:
    raise SystemExit("System UI Xposed hook does not initialise the active island controller")
if "ModuleSettings.setOnSwitchesChanged" not in island_controller:
    raise SystemExit("System UI controller does not subscribe to live setting changes")

bridge = (root / "app/src/main/java/com/avolu/zynamicisland/settings/LiquidGlassComposeBridge.kt").read_text(encoding="utf-8")
one_ui = (root / "app/src/main/java/com/avolu/zynamicisland/settings/OneUi.java").read_text(encoding="utf-8")
motion = (root / "app/src/main/java/com/avolu/zynamicisland/island/graphics/Motion.java").read_text(encoding="utf-8")
frosted_surface = (root / "app/src/main/java/com/avolu/zynamicisland/island/material/FrostedSurface.java").read_text(encoding="utf-8")
shader = (root / "app/src/main/resources/com/avolu/zynamicisland/material/frosted.agsl").read_text(encoding="utf-8")
if "ModuleSettings.configurePreview(prefs);" not in settings_activity:
    raise SystemExit("Settings preview does not reload renderer configuration")
if "LiquidGlassToggleHost" not in one_ui:
    raise SystemExit("Settings toggles are not wired to Liquid Glass")
for token in ("LiquidBottomTabs(", "LiquidBottomTab(", "LiquidToggle(", "LiquidSlider(", "layerBackdrop(", "LiquidGlassBackdropCapture.capture("):
    if token not in bridge:
        raise SystemExit("Backdrop Compose integration missing: " + token)
for token in ("PROFILE_ELASTIC", "activeProfile = PROFILE_LIQUID"):
    if token not in motion:
        raise SystemExit("Liquid/Elastic motion profiles are not active: " + token)
lens_source = (root / "app/src/main/java/com/avolu/zynamicisland/island/material/BackdropLensShaderSource.kt").read_text(encoding="utf-8")
for token in ("liquidGlassStrength", "BackdropLensShaderSource.SOURCE", "liquidLens.setInputShader(\"content\",backdrop)",
              "liquidLens.setFloatUniform(\"size\"", "liquidLens.setFloatUniform(\"offset\"",
              "liquidLens.setFloatUniform(\"cornerRadii\"", "liquidLens.setFloatUniform(\"chromaticAberration\"",
              "ModuleSettings.liquidGlassRefraction()"):
    if token not in frosted_surface:
        raise SystemExit("System UI Backdrop lens control is not wired: " + token)
for token in ("chromaticAberration", "gradSdRoundedRect", "uniform shader content", "refractionAmount"):
    if token not in lens_source:
        raise SystemExit("Original Backdrop lens shader content is incomplete: " + token)
if "liquidGlassStrength" not in shader or "liquidGlassRefraction" in shader or "refractionOffset" in shader:
    raise SystemExit("Parent glass shader still contains the old imitation refraction path")
if "applyMotionProfile(settings);" not in module_settings:
    raise SystemExit("Preview process does not apply the selected motion profile")
capture = (root / "app/src/main/java/com/avolu/zynamicisland/settings/LiquidGlassBackdropCapture.java").read_text(encoding="utf-8")
if "decor.draw(canvas)" not in capture or "target.getGlobalVisibleRect(targetRect)" not in capture or "MAX_EDGE = 1024" not in capture:
    raise SystemExit("Live Android view-tree backdrop capture is missing")
for token in ("!target.isAttachedToWindow()", "decor.getWindowVisibility() != View.VISIBLE",
              "RuntimeException | OutOfMemoryError", "HOSTS.isEmpty()"):
    if token not in capture:
        raise SystemExit("Backdrop capture safety guard is missing: " + token)
if "Brush.linearGradient" in bridge or "drawCircle(" in bridge or "LiquidNavigation(" in bridge or "LiquidSwitch(" in bridge:
    raise SystemExit("Handmade gradient-based glass replacement is still present")

component_pairs = [
    ("app/src/commonMain/kotlin/com/kyant/backdrop/catalog/components/LiquidBottomTabs.kt", "app/src/main/java/com/kyant/backdrop/catalog/components/LiquidBottomTabs.kt"),
    ("app/src/commonMain/kotlin/com/kyant/backdrop/catalog/components/LiquidBottomTab.kt", "app/src/main/java/com/kyant/backdrop/catalog/components/LiquidBottomTab.kt"),
    ("app/src/commonMain/kotlin/com/kyant/backdrop/catalog/components/LiquidToggle.kt", "app/src/main/java/com/kyant/backdrop/catalog/components/LiquidToggle.kt"),
    ("app/src/commonMain/kotlin/com/kyant/backdrop/catalog/components/LiquidSlider.kt", "app/src/main/java/com/kyant/backdrop/catalog/components/LiquidSlider.kt"),
    ("app/src/commonMain/kotlin/com/kyant/backdrop/catalog/components/LiquidButton.kt", "app/src/main/java/com/kyant/backdrop/catalog/components/LiquidButton.kt"),
    ("app/src/commonMain/kotlin/com/kyant/backdrop/catalog/utils/DampedDragAnimation.kt", "app/src/main/java/com/kyant/backdrop/catalog/utils/DampedDragAnimation.kt"),
    ("app/src/commonMain/kotlin/com/kyant/backdrop/catalog/utils/InteractiveHighlight.kt", "app/src/main/java/com/kyant/backdrop/catalog/utils/InteractiveHighlight.kt"),
    ("app/src/commonMain/kotlin/com/kyant/backdrop/catalog/utils/DragGestureInspector.kt", "app/src/main/java/com/kyant/backdrop/catalog/utils/DragGestureInspector.kt"),
]
for original, copied in component_pairs:
    if (vendor / original).read_bytes() != (root / copied).read_bytes():
        raise SystemExit("AndroidLiquidGlass 2.0.1 source is not byte-identical: " + copied)

frame_clock = (root / "app/src/main/java/com/kyant/backdrop/catalog/utils/AndroidFrameClock.kt").read_text(encoding="utf-8")
if "withFrameNanos" not in frame_clock or "suspend fun awaitFrame()" not in frame_clock:
    raise SystemExit("Android Compose frame-clock adapter is missing")
if "actual suspend fun awaitFrame" in frame_clock:
    raise SystemExit("KMP actual frame-clock source cannot be used directly in the Android app source set")

if "io.github.kyant0:backdrop:2.0.1" not in (root / "app/build.gradle").read_text(encoding="utf-8"):
    raise SystemExit("Backdrop 2.0.1 dependency is missing")
if "org.jetbrains.kotlin.plugin.compose" not in (root / "app/build.gradle").read_text(encoding="utf-8"):
    raise SystemExit("Compose compiler plugin is missing")

floating = (root / "app/src/main/java/com/avolu/zynamicisland/settings/FloatingPillNavigation.java").read_text(encoding="utf-8")
lab = (root / "app/src/main/java/com/avolu/zynamicisland/settings/ExperimentalLab.java").read_text(encoding="utf-8")
if "LiquidGlassNavigationHost" not in floating:
    raise SystemExit("Floating navigation is not using the Liquid Glass Compose host")
if "featureCount()" not in lab or "lab_queue_" not in lab or "Prototype Queue" not in lab:
    raise SystemExit("Experimental Lab prototype queue is missing")
if "LiquidGlassTuningScreen" in lab or "AnimationSpeedSlider" in lab:
    raise SystemExit("Experimental Lab must not duplicate active Island controls")
bridge = (root / "app/src/main/java/com/avolu/zynamicisland/settings/LiquidGlassComposeBridge.kt").read_text(encoding="utf-8")
for label in ('"Home"', '"Island"', '"Tweaks"', '"Lab"', '"Tools"'):
    if label not in bridge:
        raise SystemExit("Five-destination navigation is missing: " + label)
if "tabsCount = 5" not in bridge or "case 4: return this::toolsTab" not in settings_activity:
    raise SystemExit("Five-tab navigation router is incomplete")
for token in ("this::displayPage", "this::tweaksTab", "this::experimentalPage", "this::toolsTab"):
    if token not in settings_activity:
        raise SystemExit("Top-level destination is not connected: " + token)
home = settings_activity.split("private void hub() {", 1)[1].split("private void aboutPage()", 1)[0]
if "ui.linkRow(" in home or "ui.tile(" in home or "ui.switchRow(" in home:
    raise SystemExit("Dashboard still contains category controls")
if "versionCode 131" not in gradle or "getOrElse('1.3.0 Zynamic Island')" not in gradle:
    raise SystemExit("1.3.0 build number/version is not incremented")

for token in ("KEY_TAP_TO_EXPAND", "KEY_TAP_OUTSIDE_COLLAPSE", "KEY_SWIPE_UP_CLOSE_CARDS",
              "tapToExpand()", "tapOutsideCollapses()", "swipeUpClosesCards()"):
    if token not in module_settings:
        raise SystemExit("New live gesture preference is missing: " + token)
if '"/glass=" + liquidGlassIntensity + "/" + liquidGlassRefraction' not in module_settings:
    raise SystemExit("Liquid Glass strength/refraction values are missing from the live refresh signature")
touch = (root / "app/src/main/java/com/avolu/zynamicisland/island/view/TouchController.java").read_text(encoding="utf-8")
for token in ("ModuleSettings.tapToExpand()", "ModuleSettings.tapOutsideCollapses()", "ModuleSettings.swipeUpClosesCards()"):
    if token not in touch:
        raise SystemExit("New gesture setting is not connected to TouchController: " + token)

# No old namespace is allowed in executable app sources, manifest, Gradle, assets or resource paths.
scan_roots = [root / "app/src", root / "app/build.gradle"]
extensions = {".java", ".kt", ".xml", ".gradle", ".properties", ".agsl", ".txt"}
for entry_path in scan_roots:
    files = [entry_path] if entry_path.is_file() else list(entry_path.rglob("*"))
    for file in files:
        if not file.is_file() or (file.suffix not in extensions and file.name != "xposed_init"):
            continue
        try:
            data = file.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if old_package in data or "dev/android/dynamicisland" in data:
            raise SystemExit("Old package identity remains in executable source: " + str(file.relative_to(root)))

print("Zynamic Island 1.3.0 identity, five-tab navigation, original Backdrop 2.0.1 island lens, live gesture tweaks, English fallback and Xposed runtime: OK")
