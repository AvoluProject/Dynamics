#!/usr/bin/env python3
"""Validate the standalone Zynamic Island 1.1.0 package, Xposed wiring and live settings path."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

root = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream")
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
    root / "app/src/test/java/com/avolu/zynamicisland/settings/ExperimentalLabCatalogTest.java",
    root / "app/src/main/assets/xposed_init",
    root / "docs/release-notes/1.1.0-zynamic-island.md",
]
missing = [str(p) for p in required if not p.is_file()]
if missing:
    raise SystemExit("Missing standalone Zynamic files: " + ", ".join(missing))

gradle = (root / "app/build.gradle").read_text(encoding="utf-8")
for token in (f"namespace '{package}'", f"applicationId '{package}'", "versionCode 129",
              "getOrElse('1.1.0 Zynamic Island')"):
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
    raise SystemExit("1.1.0 changelog does not describe Experimental Lab")

locales = ET.parse(root / "app/src/main/res/xml/locales_config.xml").getroot()
if not any(node.get(android + "name") == "id" for node in locales.findall("locale")):
    raise SystemExit("Indonesian locale is not registered")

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

floating = (root / "app/src/main/java/com/avolu/zynamicisland/settings/FloatingPillNavigation.java").read_text(encoding="utf-8")
lab = (root / "app/src/main/java/com/avolu/zynamicisland/settings/ExperimentalLab.java").read_text(encoding="utf-8")
if "Beranda" not in floating or "Setelan" not in floating or "setElevation" not in floating:
    raise SystemExit("Floating pill navigation is incomplete")
if "featureCount()" not in lab or "lab_queue_" not in lab or "belum aktif di System UI" not in lab:
    raise SystemExit("Experimental Lab catalog or safe queue behaviour is missing")
if "this::experimentalPage" not in settings_activity or "new FloatingPillNavigation" not in settings_activity:
    raise SystemExit("Floating navigation does not expose the Experimental tab")
if "versionCode 129" not in gradle or "getOrElse('1.1.0 Zynamic Island')" not in gradle:
    raise SystemExit("1.1.0 build number/version is not incremented")

# No old namespace is allowed in executable app sources, manifest, Gradle, assets or resource paths.
scan_roots = [root / "app/src", root / "app/build.gradle"]
extensions = {".java", ".xml", ".gradle", ".properties", ".agsl", ".txt"}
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

print("Zynamic Island 1.1.0 standalone namespace, Xposed entry/scope, provider propagation, iMotion defaults and artwork: OK")
