#!/usr/bin/env python3
"""Validate Zynamic Island 0.3.0 branding, adaptive launcher and Indonesian locale."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
root=Path(sys.argv[1] if len(sys.argv)>1 else "upstream")
android="{http://schemas.android.com/apk/res/android}"
required=[
 root/"app/src/main/res/values-id/strings.xml",
 root/"app/src/main/res/mipmap-anydpi/ic_launcher.xml",
 root/"app/src/main/res/drawable/zynamic_foreground.xml",\n root/"app/src/main/res/drawable/zynamic_monochrome.xml",
 root/"app/src/main/java/dev/android/dynamicisland/settings/ZynamicBrand.java",
 root/"docs/release-notes/0.3.0-zynamic-island.md",
]
missing=[str(p) for p in required if not p.is_file()]
if missing: raise SystemExit("Missing Zynamic asset(s): "+", ".join(missing))
values=ET.parse(root/"app/src/main/res/values/strings.xml").getroot()
strings={x.get("name"):x.text or "" for x in values.findall("string")}
if strings.get("app_name")!="Zynamic Island": raise SystemExit("app_name was not rebranded")
locales=ET.parse(root/"app/src/main/res/xml/locales_config.xml").getroot()
if not any(x.get(android+"name")=="id" for x in locales.findall("locale")): raise SystemExit("Indonesian locale is not registered")
icon=ET.parse(root/"app/src/main/res/mipmap-anydpi/ic_launcher.xml").getroot()
foreground=icon.find("foreground")
if foreground is None or foreground.get(android+"drawable")!="@drawable/zynamic_foreground": raise SystemExit("Adaptive icon does not use Zynamic artwork")
foreground_vector=ET.parse(root/"app/src/main/res/drawable/zynamic_foreground.xml").getroot()
if foreground_vector.tag!="vector" or not foreground_vector.findall("path"): raise SystemExit("Zynamic vector artwork is empty")
mono_vector=ET.parse(root/"app/src/main/res/drawable/zynamic_monochrome.xml").getroot()
if mono_vector.tag!="vector" or not mono_vector.findall("path"): raise SystemExit("Zynamic monochrome artwork is empty")
print("Zynamic Island brand, adaptive icon and Indonesian locale: OK")
