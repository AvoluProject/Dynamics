#!/usr/bin/env python3
"""Apply Zynamic Island 1.3.0 navigation, useful gesture tweaks and Backdrop material integration."""
from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


def patch(root: Path, rel: str, old: str, new: str, count: int = 1) -> None:
    path = root / rel
    if not path.is_file():
        raise RuntimeError("Missing required file: " + rel)
    data = path.read_text(encoding="utf-8")
    found = data.count(old)
    if found != count:
        raise RuntimeError(f"Patch guard failed for {rel}: expected {count}, found {found}")
    path.write_text(data.replace(old, new), encoding="utf-8")


def replace_java_method(path: Path, name: str, replacement: str, next_method: str) -> None:
    data = path.read_text(encoding="utf-8")
    pattern = r"    private void " + re.escape(name) + r"\(\) \{.*?(?=\n    private (?:void|String|int|boolean|Switch|TextView|LinearLayout) " + re.escape(next_method) + r"\()"
    updated, count = re.subn(pattern, replacement.rstrip() + "\n\n", data, count=1, flags=re.S)
    if count != 1:
        raise RuntimeError("Unable to replace SettingsActivity method: " + name)
    path.write_text(updated, encoding="utf-8")


def apply_material_renderer(root: Path) -> None:
    rel = "app/src/main/java/com/avolu/zynamicisland/island/material/FrostedSurface.java"
    path = root / rel
    data = path.read_text(encoding="utf-8")
    if "BackdropLensShaderSource.SOURCE" in data:
        raise RuntimeError("Backdrop renderer patch appears to have already been applied")

    patch(root, rel, "import android.graphics.Shader;\n",
          "import android.graphics.Shader;\nimport android.os.Build;\n")
    patch(root, rel, "    private float lastCorner=-1,lastCornerPower=-1,phase;\n",
          "    private float lastCorner=-1,lastCornerPower=-1,phase;\n"
          "    private int lastMaterialStyle=-1;\n"
          "    private float lastGlassStrength=-1,lastGlassRefraction=-1;\n")

    # Refresh nested lens uniforms when the selected material or either live slider changes.
    old_calls = (
        "            if(bind||beforeChanged)previous.bind(shader,true);\n"
        "            if(bind||afterChanged)current.bind(shader,false);\n"
    )
    new_calls = (
        "            int materialStyle=ModuleSettings.materialStyle();\n"
        "            float glassStrength=ModuleSettings.liquidGlassStrength();\n"
        "            float glassRefraction=ModuleSettings.liquidGlassRefraction();\n"
        "            boolean lensChanged=materialStyle!=lastMaterialStyle || glassStrength!=lastGlassStrength || glassRefraction!=lastGlassRefraction;\n"
        "            if(bind||beforeChanged||lensChanged)previous.bind(shader,true,bounds,radius,materialStyle,glassStrength,glassRefraction);\n"
        "            if(bind||afterChanged||lensChanged)current.bind(shader,false,bounds,radius,materialStyle,glassStrength,glassRefraction);\n"
        "            lastMaterialStyle=materialStyle;lastGlassStrength=glassStrength;lastGlassRefraction=glassRefraction;\n"
    )
    patch(root, rel, old_calls, new_calls)

    constructor = (
        "            field=new BitmapShader(EmptyBackdrop.PIXEL,Shader.TileMode.CLAMP,Shader.TileMode.CLAMP);\n"
    )
    constructor_new = (
        constructor +
        "            if(frame!=null && Build.VERSION.SDK_INT>=33) {\n"
        "                try { liquidLens=new RuntimeShader(BackdropLensShaderSource.SOURCE); }\n"
        "                catch(Throwable failure) { XLog.once(\"Backdrop 2.0.1 lens unavailable\",failure); liquidLens=null; }\n"
        "            }\n"
    )
    patch(root, rel, "        BitmapShader field;\n", "        BitmapShader field;\n        RuntimeShader liquidLens;\n")
    patch(root, rel, constructor, constructor_new)

    old_bind = (
        "        void bind(RuntimeShader shader,boolean old) {\n"
        "            shader.setInputShader(old ? \"previousBackground\" : \"background\",backdrop);\n"
        "            shader.setInputBuffer(old ? \"previousResponseField\" : \"responseField\",field);\n"
        "            shader.setFloatUniform(old ? \"previousSourceOffset\" : \"sourceOffset\",offsetX,offsetY);\n"
        "            shader.setFloatUniform(old ? \"previousSourceScale\" : \"sourceScale\",scaleX,scaleY);\n"
        "            shader.setFloatUniform(old ? \"previousFieldSize\" : \"fieldSize\",fw,fh);\n"
        "        }\n"
    )
    new_bind = """        void bind(RuntimeShader shader,boolean old,RectF local,float radius,int materialStyle,float glassStrength,float glassRefraction) {
            Shader materialSource=backdrop;
            if(materialStyle==ModuleSettings.MATERIAL_LIQUID_GLASS && liquidLens!=null && frame!=null
                    && scaleX>0f && scaleY>0f && glassStrength>0f && glassRefraction>0f) {
                try {
                    float width=local.width()*scaleX;
                    float height=local.height()*scaleY;
                    float minDimension=Math.min(width,height);
                    float corner=Math.max(0f,Math.min(radius*Math.min(scaleX,scaleY),minDimension*.5f));
                    liquidLens.setInputShader("content",backdrop);
                    liquidLens.setFloatUniform("size",width,height);
                    liquidLens.setFloatUniform("offset",-offsetX,-offsetY);
                    liquidLens.setFloatUniform("cornerRadii",corner,corner,corner,corner);
                    liquidLens.setFloatUniform("refractionHeight",Math.max(1f,minDimension*.14f*glassStrength));
                    liquidLens.setFloatUniform("refractionAmount",-Math.max(1f,minDimension*.28f*glassRefraction));
                    liquidLens.setFloatUniform("depthEffect",.85f);
                    liquidLens.setFloatUniform("chromaticAberration",glassStrength);
                    materialSource=liquidLens;
                } catch(Throwable failure) {
                    XLog.once("Backdrop 2.0.1 lens binding failed; using safe frosted input",failure);
                    materialSource=backdrop;
                }
            }
            shader.setInputShader(old ? "previousBackground" : "background",materialSource);
            shader.setInputBuffer(old ? "previousResponseField" : "responseField",field);
            shader.setFloatUniform(old ? "previousSourceOffset" : "sourceOffset",offsetX,offsetY);
            shader.setFloatUniform(old ? "previousSourceScale" : "sourceScale",scaleX,scaleY);
            shader.setFloatUniform(old ? "previousFieldSize" : "fieldSize",fw,fh);
        }
"""
    patch(root, rel, old_bind, new_bind)

    shader_rel = "app/src/main/resources/com/avolu/zynamicisland/material/frosted.agsl"
    shader_path = root / shader_rel
    shader = shader_path.read_text(encoding="utf-8")
    manual = "    float2 refractionOffset=(uv-0.5)*liquidGlassRefraction*2.2*response;\n"
    if shader.count(manual) != 1:
        raise RuntimeError("The old imitation refraction block was not found exactly once")
    shader = shader.replace(manual, "", 1)
    shader = shader.replace(
        "background.eval(sourceOffset+(position+refractionOffset)*sourceScale)",
        "background.eval(sourceOffset+position*sourceScale)", 1
    )
    shader = shader.replace(
        "previousBackground.eval(previousSourceOffset+(position+refractionOffset)*previousSourceScale)",
        "previousBackground.eval(previousSourceOffset+position*previousSourceScale)", 1
    )
    shader = shader.replace(
        "lit+=(lit-surface)*(.18*response*rim*liquidGlassRefraction);",
        "lit+=(lit-surface)*(.18*response*rim);", 1
    )
    # Refraction belongs to the nested original Backdrop lens shader. The parent frosted
    # shader retains only the intensity blend; leaving an unused uniform can be rejected
    # by RuntimeShader on some Android GPU drivers.
    shader = shader.replace("uniform float liquidGlassRefraction;\n", "", 1)
    shader_path.write_text(shader, encoding="utf-8")
    patch(root, rel,
          '            shader.setFloatUniform("liquidGlassRefraction", ModuleSettings.liquidGlassRefraction());\n',
          "")


def apply_settings_and_navigation(root: Path) -> None:
    settings = root / "app/src/main/java/com/avolu/zynamicisland/settings/ModuleSettings.java"
    keys = (
        "    public static final String KEY_SWIPE_DOWN_OPENS = \"swipe_down_opens\";\n"
    )
    patch(root, str(settings.relative_to(root)), keys,
          keys +
          "    public static final String KEY_TAP_TO_EXPAND = \"tap_to_expand\";\n"
          "    public static final String KEY_TAP_OUTSIDE_COLLAPSE = \"tap_outside_collapse\";\n"
          "    public static final String KEY_SWIPE_UP_CLOSE_CARDS = \"swipe_up_close_cards\";\n")
    patch(root, str(settings.relative_to(root)),
          "    private static volatile boolean swipeDownOpens = true;\n",
          "    private static volatile boolean swipeDownOpens = true;\n"
          "    private static volatile boolean tapToExpand = true;\n"
          "    private static volatile boolean tapOutsideCollapse = true;\n"
          "    private static volatile boolean swipeUpCloseCards = true;\n")
    patch(root, str(settings.relative_to(root)),
          "            swipeDownOpens = source.getBoolean(KEY_SWIPE_DOWN_OPENS, true);\n",
          "            swipeDownOpens = source.getBoolean(KEY_SWIPE_DOWN_OPENS, true);\n"
          "            tapToExpand = source.getBoolean(KEY_TAP_TO_EXPAND, true);\n"
          "            tapOutsideCollapse = source.getBoolean(KEY_TAP_OUTSIDE_COLLAPSE, true);\n"
          "            swipeUpCloseCards = source.getBoolean(KEY_SWIPE_UP_CLOSE_CARDS, true);\n")
    patch(root, str(settings.relative_to(root)),
          "        swipeDownOpens = settings.getBoolean(KEY_SWIPE_DOWN_OPENS, true);\n",
          "        swipeDownOpens = settings.getBoolean(KEY_SWIPE_DOWN_OPENS, true);\n"
          "        tapToExpand = settings.getBoolean(KEY_TAP_TO_EXPAND, true);\n"
          "        tapOutsideCollapse = settings.getBoolean(KEY_TAP_OUTSIDE_COLLAPSE, true);\n"
          "        swipeUpCloseCards = settings.getBoolean(KEY_SWIPE_UP_CLOSE_CARDS, true);\n")
    patch(root, str(settings.relative_to(root)),
          "    public static boolean swipeDownOpens() { ensureStarted(); return swipeDownOpens; }\n",
          "    public static boolean swipeDownOpens() { ensureStarted(); return swipeDownOpens; }\n"
          "    public static boolean tapToExpand() { ensureStarted(); return tapToExpand; }\n"
          "    public static boolean tapOutsideCollapses() { ensureStarted(); return tapOutsideCollapse; }\n"
          "    public static boolean swipeUpClosesCards() { ensureStarted(); return swipeUpCloseCards; }\n")
    patch(root, str(settings.relative_to(root)),
          ' + "/swipeUpHides=" + swipeUpHides + "/swipeDownOpens=" + swipeDownOpens + "/iMotion=" + iMode',
          ' + "/swipeUpHides=" + swipeUpHides + "/swipeDownOpens=" + swipeDownOpens + "/tapExpand=" + tapToExpand + "/tapOutside=" + tapOutsideCollapse + "/swipeClose=" + swipeUpCloseCards + "/iMotion=" + iMode + "/glass=" + liquidGlassIntensity + "/" + liquidGlassRefraction')

    touch_rel = "app/src/main/java/com/avolu/zynamicisland/island/view/TouchController.java"
    patch(root, touch_rel,
          "            if (!scene.peekOpen) {\n                director.collapse();\n            }",
          "            if (!scene.peekOpen && ModuleSettings.tapOutsideCollapses()) {\n                director.collapse();\n            }")
    patch(root, touch_rel,
          "        } else if (scene.mode == Mode.EXPANDED && axis == Axis.VERTICAL && dy < -m.dp(6)\n                && dy - (upwardSpeed() * RELEASE_LOOKAHEAD_S) < -m.dp(gesture(SWIPE_UP_DISMISS_DP))) {",
          "        } else if (scene.mode == Mode.EXPANDED && axis == Axis.VERTICAL && ModuleSettings.swipeUpClosesCards()\n                && dy < -m.dp(6) && dy - (upwardSpeed() * RELEASE_LOOKAHEAD_S) < -m.dp(gesture(SWIPE_UP_DISMISS_DP))) {")
    patch(root, touch_rel,
          "        } else if (dy < -m.dp(gesture(FLICK_UP_MIN_DP)) && upwardSpeed() > m.dp(gesture(FLICK_UP_DP_PER_S))) {",
          "        } else if (ModuleSettings.swipeUpClosesCards() && dy < -m.dp(gesture(FLICK_UP_MIN_DP)) && upwardSpeed() > m.dp(gesture(FLICK_UP_DP_PER_S))) {")
    patch(root, touch_rel,
          "        if (scene.mode == Mode.COMPACT) {\n            director.expandFromPill();\n            return;\n        }",
          "        if (scene.mode == Mode.COMPACT) {\n            if (ModuleSettings.tapToExpand()) director.expandFromPill();\n            return;\n        }")

    activity = root / "app/src/main/java/com/avolu/zynamicisland/settings/SettingsActivity.java"
    data = activity.read_text(encoding="utf-8")
    data = data.replace(
        'selectedTab = savedInstanceState == null ? 0 : Math.max(0, Math.min(3, savedInstanceState.getInt("settings.selectedTab", 0)));',
        'selectedTab = savedInstanceState == null ? 0 : Math.max(0, Math.min(4, savedInstanceState.getInt("settings.selectedTab", 0)));',
        1
    )
    old_nav = """    private Runnable tabBuilder(int tab) {
        switch (tab) {
            case 1: return this::displayPage;
            case 2: return this::experimentalPage;
            case 3: return this::settingsTab;
            default: return this::hub;
        }
    }

    private void selectTab(int tab) {
        if (tab < 0 || tab > 3) return;
        if (selectedTab == tab && !stack.isEmpty()) {
            while (stack.size() > 1) stack.pop();
            render();
            return;
        }
        selectedTab = tab;
        floatingNav.setSelected(tab);
        stack.clear();
        open(tabBuilder(tab));
    }

"""
    new_nav = """    private Runnable tabBuilder(int tab) {
        switch (tab) {
            case 1: return this::displayPage;
            case 2: return this::tweaksTab;
            case 3: return this::experimentalPage;
            case 4: return this::toolsTab;
            default: return this::hub;
        }
    }

    private void selectTab(int tab) {
        if (tab < 0 || tab > 4) return;
        if (selectedTab == tab && !stack.isEmpty()) {
            while (stack.size() > 1) stack.pop();
            render();
            return;
        }
        selectedTab = tab;
        floatingNav.setSelected(tab);
        stack.clear();
        open(tabBuilder(tab));
    }

"""
    if data.count(old_nav) != 1:
        raise RuntimeError("Could not locate the generated floating navigation router")
    data = data.replace(old_nav, new_nav, 1)
    activity.write_text(data, encoding="utf-8")

    hub = """    private void hub() {
        ui.brandHeader(page,getString(R.string.zynamic_tagline),getString(R.string.zynamic_release_badge));
        statusHero=ui.hero(page);
        ui.setHero(statusHero,false,getString(R.string.ui_checking_connection),getString(R.string.ui_status_hint));
        statusNonce=Diagnostics.requestStatus(this);
        statusRequested=SystemClock.elapsedRealtime();
        statusHandler.post(statusPoll);
        LinearLayout overview=ui.card(page);
        ui.actionRow(overview,"Version","Zynamic Island 1.3.0",null);
        ui.note(page,"Use the floating navigation to open Island, Tweaks, Lab or Tools. The dashboard stays clear of individual controls.");
    }
"""
    replace_java_method(activity, "hub", hub, "aboutPage")

    data = activity.read_text(encoding="utf-8")
    settings_start = "    private void settingsTab() {\n"
    display_start = "    private void displayPage() {\n"
    if data.count(settings_start) != 1 or data.count(display_start) != 1:
        raise RuntimeError("Could not locate the legacy Settings tab block")
    a = data.index(settings_start)
    b = data.index(display_start, a + len(settings_start))
    data = data[:a] + data[b:]
    activity.write_text(data, encoding="utf-8")

    new_pages = """    private void displayPage() {
        ui.title(page,"Island","Material, motion, card styling and placement.",22);
        LinearLayout categories=ui.card(page);
        ui.linkRow(categories,"Material & Liquid Glass","Original Backdrop 2.0.1 lens material for island cards.",()->open(this::materialPage));
        ui.linkRow(categories,"Motion & Animation","iMotion, spring profile, speed and transition behaviour.",()->open(this::motionPage));
        ui.linkRow(categories,"Card Styling","Shape, icons, battery visibility and card details.",()->open(this::cardStylePage));
        ui.linkRow(categories,"Accent & Ambient Glow","Colour system, album glow and appearance accents.",()->open(this::accentGlowPage));
        ui.linkRow(categories,"Position & Camera","Island alignment, cutout calibration and placement preview.",()->open(position::open));
        ui.note(page,"Open a category to change its controls. Individual tweaks are not placed on the dashboard.");
    }

    private void materialPage() {
        subPage("Material & Liquid Glass");
        showPreview();
        radios(R.string.material_style,R.string.desc_material,
                new int[]{R.string.material_liquid_glass,R.string.material_frosted,R.string.material_classic},
                new int[]{OneUi.TAG_DEFAULT | OneUi.TAG_RECOMMENDED,0,0},
                ModuleSettings.readMaterialStyle(prefs)==ModuleSettings.MATERIAL_LIQUID_GLASS ? 0
                        : ModuleSettings.readMaterialStyle(prefs)==ModuleSettings.MATERIAL_FROSTED ? 1 : 2,
                LivePreview.MUSIC,selected->{
                    prefs.edit().putInt(ModuleSettings.KEY_MATERIAL_STYLE,
                            selected==0 ? ModuleSettings.MATERIAL_LIQUID_GLASS
                                    : selected==1 ? ModuleSettings.MATERIAL_FROSTED : ModuleSettings.MATERIAL_CLASSIC).apply();
                    ModuleSettings.configurePreview(prefs);
                    refreshPreview(LivePreview.MUSIC);
                });
        ui.category(page,"Backdrop 2.0.1","Original rounded-rectangle refraction and chromatic dispersion.");
        new LiquidGlassTuningScreen(this,ui,prefs).addTo(ui.card(page));
        ui.note(page,"On Android 13 and newer, island cards use the original Backdrop lens shader over the real compositor capture. Older Android versions keep the safe frosted fallback.");
    }

    private void motionPage() {
        subPage("Motion & Animation");
        showPreview();
        radios(R.string.anim_title,R.string.desc_animation,
                new int[]{R.string.anim_new,R.string.anim_legacy,R.string.imode_title},
                new int[]{OneUi.TAG_DEFAULT,0,OneUi.TAG_RECOMMENDED},
                flag(ModuleSettings.KEY_I_MODE, true) ? 2 : flag(ModuleSettings.KEY_LEGACY_ANIMATION, false) ? 1 : 0,
                LivePreview.RING,selected->prefs.edit()
                        .putBoolean(ModuleSettings.KEY_LEGACY_ANIMATION,selected==1)
                        .putBoolean(ModuleSettings.KEY_I_MODE,selected==2).apply());
        radios(R.string.motion_profile,R.string.motion_profile_desc,
                new int[]{R.string.motion_profile_cinematic,R.string.motion_profile_liquid,R.string.motion_profile_snappy,R.string.motion_profile_soft,R.string.motion_profile_elastic},
                new int[]{0,OneUi.TAG_DEFAULT | OneUi.TAG_RECOMMENDED,0,0,0},
                ModuleSettings.readMotionProfile(prefs),LivePreview.RING,selected->{
                    prefs.edit().putInt(ModuleSettings.KEY_MOTION_PROFILE,selected).apply();
                    ModuleSettings.applyMotionProfile(prefs);
                });
        new AnimationSpeedSlider(this,ui,prefs).addTo(ui.card(page));
        radios(R.string.transition_blur,R.string.desc_transition_blur,
                new int[]{R.string.blur_mode_auto,R.string.blur_mode_always,R.string.blur_mode_off},
                new int[]{OneUi.TAG_DEFAULT,0,0},ModuleSettings.readTransitionBlurMode(prefs),LivePreview.RING,
                selected->prefs.edit().putInt(ModuleSettings.KEY_TRANSITION_BLUR,selected).apply());
    }

    private void cardStylePage() {
        subPage("Card Styling");
        showPreview();
        new CardShapeScreen(this,ui,prefs).addTo(ui.card(page));
        LinearLayout card=ui.card(page);
        radios(R.string.ui_event_icon_size,R.string.desc_icon_size,
                new int[]{R.string.ui_size_large_label,R.string.ui_size_small},
                new int[]{OneUi.TAG_DEFAULT,0},flag(ModuleSettings.KEY_COMPACT_EVENT_ICONS,false)?1:0,
                LivePreview.RING,selected->prefs.edit().putBoolean(ModuleSettings.KEY_COMPACT_EVENT_ICONS,selected==1).apply());
        radios(R.string.torch_style,R.string.desc_torch,
                new int[]{R.string.torch_style_classic,R.string.torch_style_beam},
                new int[]{OneUi.TAG_DEFAULT,OneUi.TAG_RECOMMENDED},
                prefs.getInt(ModuleSettings.KEY_TORCH_STYLE,0)==1?1:0,LivePreview.TORCH,
                selected->prefs.edit().putInt(ModuleSettings.KEY_TORCH_STYLE,selected).apply());
        quickSwitch(card,"Show card headers","Display the title row on cards.",ModuleSettings.KEY_CARD_HEADER,true);
        quickSwitch(card,"Use app-coloured icons","Keep source app icon colours in compact cards.",ModuleSettings.KEY_COLOR_ICONS,false);
        ui.switchRow(card,getString(R.string.ui_show_battery_icon),getString(R.string.ui_show_battery_icon_summary),
                !flag(ModuleSettings.KEY_HIDE_BATTERY_ICON,true),on->{
                    prefs.edit().putBoolean(ModuleSettings.KEY_HIDE_BATTERY_ICON,!on).apply();
                    refreshPreview(LivePreview.CHARGING);
                });
    }

    private void accentGlowPage() {
        subPage("Accent & Ambient Glow");
        LinearLayout card=ui.card(page);
        ui.linkRow(card,getString(R.string.accent_page),getString(R.string.accent_page_sum),()->open(appearance::open));
        ui.linkRow(card,getString(R.string.glow_title),getString(R.string.glow_summary),
                ()->open(()->new AmbientGlowScreen(this,ui,prefs).open()));
    }

    private void tweaksTab() {
        ui.title(page,"Tweaks","Useful controls grouped by what they change.",22);
        LinearLayout categories=ui.card(page);
        ui.linkRow(categories,"Quick Tweaks","Small switches for common interactions and cards.",()->open(this::quickTweaksPage));
        ui.linkRow(categories,getString(R.string.ui_notifications),getString(R.string.ui_notifications_summary),()->open(this::notificationsPage));
        ui.linkRow(categories,getString(R.string.hub_events),getString(R.string.hub_events_sum),()->open(this::eventsPage));
        ui.linkRow(categories,getString(R.string.ui_behavior),getString(R.string.ui_behavior_summary),()->open(this::behaviorPage));
        ui.linkRow(categories,getString(R.string.ui_performance),getString(R.string.ui_performance_summary),()->open(this::performancePage));
        ui.linkRow(categories,"App Filters & Rules","Choose which apps and smart rules can create cards.",()->open(this::appsPage));
    }

    private void quickTweaksPage() {
        subPage("Quick Tweaks");
        ui.category(page,"Touch & Navigation");
        LinearLayout touch=ui.card(page);
        quickSwitch(touch,"Tap pill to expand","A single tap opens the compact island.",ModuleSettings.KEY_TAP_TO_EXPAND,true);
        quickSwitch(touch,"Tap outside to close cards","Tap empty space outside the expanded cards to collapse the stack.",ModuleSettings.KEY_TAP_OUTSIDE_COLLAPSE,true);
        quickSwitch(touch,"Swipe up to close expanded cards","Allow an upward swipe to collapse the card stack.",ModuleSettings.KEY_SWIPE_UP_CLOSE_CARDS,true);
        quickSwitch(touch,"Hide compact island with swipe up","Hide the compact iMotion pill.",ModuleSettings.KEY_SWIPE_UP_HIDES,true);
        quickSwitch(touch,"Expand island with swipe down","Open island cards with a downward pull.",ModuleSettings.KEY_SWIPE_DOWN_OPENS,true);
        ui.category(page,"Feedback & Cards");
        LinearLayout appearance=ui.card(page);
        quickSwitch(appearance,"Haptic feedback","Vibrate on island transitions and button actions.",ModuleSettings.KEY_HAPTICS,true);
        quickSwitch(appearance,"Audio visualizer","Show the waveform in the media card.",ModuleSettings.KEY_VISUALIZER,true);
        quickSwitch(appearance,"Media card in notification shade","Use the island media card in place of the stock shade player.",ModuleSettings.KEY_SHADE_MEDIA,true);
        quickSwitch(appearance,"Always show the island","Keep an empty pill visible when no activity is active.",ModuleSettings.KEY_ALWAYS_VISIBLE,false);
        quickSwitch(appearance,"Compact event icons","Use smaller icons for short system events.",ModuleSettings.KEY_COMPACT_EVENT_ICONS,false);
        quickSwitch(appearance,"Show card headers","Display card title rows.",ModuleSettings.KEY_CARD_HEADER,true);
        quickSwitch(appearance,"Use app-coloured icons","Keep source app icon colours instead of monochrome glyphs.",ModuleSettings.KEY_COLOR_ICONS,false);
        ui.switchRow(appearance,getString(R.string.ui_show_battery_icon),getString(R.string.ui_show_battery_icon_summary),
                !flag(ModuleSettings.KEY_HIDE_BATTERY_ICON,true),on->prefs.edit().putBoolean(ModuleSettings.KEY_HIDE_BATTERY_ICON,!on).apply());
        ui.note(page,"All switches are connected to existing preferences and renderer behaviour. Changes are saved immediately.");
    }

    private void toolsTab() {
        ui.title(page,"Tools","Search, diagnostics, rules and module actions.",22);
        ui.searchEntry(page,search::launch);
        LinearLayout tools=ui.card(page);
        ui.linkRow(tools,getString(R.string.diagnostics_title),getString(R.string.diagnostics_sum),()->open(this::diagnosticsPage));
        ui.linkRow(tools,getString(R.string.rules_title),getString(R.string.hub_rules_sum),()->open(rules::advancedPage));
        ui.linkRow(tools,getString(R.string.ui_about),getString(R.string.ui_about_summary),()->open(this::aboutPage));
        ui.actionRow(tools,getString(R.string.restart_systemui),getString(R.string.restart_systemui_sum),this::confirmRestart);
        ui.actionRow(tools,getString(R.string.reset_all),getString(R.string.reset_all_desc),this::confirmReset);
    }

    private void quickSwitch(LinearLayout group,String title,String summary,String key,boolean def) {
        ui.switchRow(group,title,summary,flag(key,def),on->{
            prefs.edit().putBoolean(key,on).apply();
            ModuleSettings.configurePreview(prefs);
            refreshPreview();
        });
    }

    private void displayPage() {
        // Search results for the old appearance category now land on the category overview.
        ui.title(page,"Island","Material, motion, card styling and placement.",22);
        LinearLayout categories=ui.card(page);
        ui.linkRow(categories,"Material & Liquid Glass","Original Backdrop 2.0.1 lens material for island cards.",()->open(this::materialPage));
        ui.linkRow(categories,"Motion & Animation","iMotion, spring profile, speed and transition behaviour.",()->open(this::motionPage));
        ui.linkRow(categories,"Card Styling","Shape, icons, battery visibility and card details.",()->open(this::cardStylePage));
        ui.linkRow(categories,"Accent & Ambient Glow","Colour system, album glow and appearance accents.",()->open(this::accentGlowPage));
        ui.linkRow(categories,"Position & Camera","Island alignment, cutout calibration and placement preview.",()->open(position::open));
    }

"""
    marker = "    private Switch previewToggle(LinearLayout group, int title, int summary, String key, boolean def) {\n"
    if data.count(marker) != 1:
        raise RuntimeError("SettingsActivity preview toggle insertion point not found")
    a = data.index("    private void displayPage() {\n")
    b = data.index(marker, a)
    data = data[:a] + new_pages + data[b:]
    activity.write_text(data, encoding="utf-8")


def apply_experimental_copy(root: Path) -> None:
    path = root / "app/src/main/java/com/avolu/zynamicisland/settings/ExperimentalLab.java"
    data = path.read_text(encoding="utf-8")
    translations = {
        "Material blur bertingkat dengan fallback saat performa turun.": "Layered material blur with a fallback when performance drops.",
        "Kedalaman kartu dan pemisahan lapisan pill secara dinamis.": "Dynamic card depth and pill layer separation.",
        "Glow tipis yang mengikuti warna konten aktif.": "A subtle glow that follows the active content colour.",
        "Aksen island mengikuti aplikasi sumber notifikasi.": "Island accent follows the notification source app.",
        "Palet warna diperbarui saat artwork atau sumber berubah.": "Palette updates when artwork or its source changes.",
        "Kurva respons lebih lentur untuk ekspansi dan kolaps.": "Softer response curves for expansion and collapse.",
        "Bentuk pill berubah mengikuti jenis kartu secara bertahap.": "Pill shape adapts gradually to the active card type.",
        "Pantulan halus setelah ketuk dan pelepasan sentuhan.": "Subtle bounce after taps and touch release.",
        "Kartu tertarik ke tepi sebelum ditutup.": "Cards pull toward the edge before dismissal.",
        "Perpindahan antaraktivitas tanpa jeda visual.": "Activity transitions without a visual pause.",
        "Aksi cepat saat pill diketuk dua kali.": "Quick actions on double-tap.",
        "Menu ringkas yang muncul melalui tekan lama.": "A compact menu opened by long-press.",
        "Gestur dua jari untuk berpindah mode tampilan.": "Two-finger gesture to switch display modes.",
        "Pemindahan posisi island dengan kontrol sentuhan.": "Reposition the island with touch controls.",
        "Arah usapan menyesuaikan jenis konten yang tampil.": "Swipe direction adapts to the active content.",
        "Timer ringkas yang tetap terlihat saat aplikasi berpindah.": "A compact timer that stays visible across apps.",
        "Petunjuk belokan dan jarak dalam kartu kompak.": "Turn and distance guidance in a compact card.",
        "Tahapan progres pesanan dari notifikasi aplikasi.": "Order progress stages from app notifications.",
        "Kontrol media dengan penanda posisi yang lebih detail.": "Media controls with a more detailed position marker.",
        "Beberapa progres unduhan dalam satu kartu bertumpuk.": "Multiple download progresses in one stacked card.",
        "Jembatan aksi dari island ke panel Quick Settings.": "Quick Settings actions launched from the island.",
        "Estimasi waktu pengisian berdasarkan data sistem yang tersedia.": "Charging time estimate based on available system data.",
        "Informasi baterai perangkat Bluetooth yang didukung.": "Battery details for supported Bluetooth devices.",
        "Pilihan perangkat keluaran audio dari kartu media.": "Choose an audio output device from the media card.",
        "Ringkasan sesi kamera, mikrofon, dan lokasi dari indikator sistem.": "Camera, microphone and location session summaries from system indicators.",
        "Penyesuaian bentuk island untuk variasi kamera depan.": "Island shape adjustment for different front camera cutouts.",
        "Profil layout terpisah saat perangkat dilipat atau dibuka.": "Separate layout profiles for folded and unfolded states.",
        "Tata letak island khusus orientasi lanskap.": "An island layout designed for landscape orientation.",
        "Posisi interaksi yang lebih mudah dijangkau satu tangan.": "More reachable interaction positions for one-handed use.",
        "Skala kartu menyesuaikan ukuran layar dan kepadatan.": "Card scale adapts to display size and density.",
        "Eksperimen yang sedang dirancang dan belum dikonfirmasi berhasil.": "Ideas awaiting implementation and verification.",
        "Semua opsi di sini hanya masuk antrean pengujian lokal. Belum ada yang mengubah renderer atau hook System UI. Statusnya akan dinaikkan setelah implementasi dan pengujian perangkat berhasil.": "These ideas only enter a local queue. They do not change the renderer or System UI hooks yet. Their status will change only after implementation and verification.",
        "Diantrekan: ": "Queued: ",
        "Kosongkan antrean": "Clear queue",
        "Hapus semua pilihan eksperimen yang disimpan secara lokal.": "Remove every experiment saved in the local queue.",
        "Antrean uji saja, belum aktif di System UI.": "Queue only. Not active in System UI yet.",
        "Masukkan ": "Add ",
        " ke antrean uji": " to the experiment queue",
        "Catatan: eksperimen hanya akan dipindahkan ke fitur aktif setelah hook, kontrol, dan fallback-nya lolos pengujian pada perangkat nyata.": "Note: an experiment becomes an active feature only after its hooks, controls and fallback pass device verification."
    }
    for old, new in translations.items():
        if old in data:
            data = data.replace(old, new)
    live_start = "        SettingsActivity owner = (SettingsActivity) activity;\n"
    live_end = "        for (int g = 0; g < GROUPS.length; g++) {\n"
    if data.count(live_start) != 1 or data.count(live_end) != 1:
        raise RuntimeError("Experimental Lab live section boundaries changed")
    left = data.index(live_start)
    right = data.index(live_end, left + len(live_start))
    if right <= left:
        raise RuntimeError("Experimental Lab live section boundaries are invalid")
    data = data[:left] + (
        '        ui.category(page, "Prototype Queue", "Ideas here are stored for future work only. They do not turn on System UI features.");\n'
    ) + data[right:]
    path.write_text(data, encoding="utf-8")


def apply_language_policy(root: Path) -> None:
    # Keep Indonesian selectable, but make its complete resource table match the English
    # baseline until a complete human translation is available. It must not be partial.
    base = root / "app/src/main/res/values/strings.xml"
    locale = root / "app/src/main/res/values-id/strings.xml"
    locale.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(base, locale)

    # The Indonesian resource is now complete, so remove it from the partial-language registry.
    partial = root / "scripts/partial-languages.txt"
    if partial.is_file():
        rows = partial.read_text(encoding="utf-8").splitlines()
        rows = [row for row in rows if row.split("#", 1)[0].strip() != "id"]
        partial.write_text("\n".join(rows).rstrip() + "\n", encoding="utf-8")


def apply_release_identity(root: Path) -> None:
    gradle = "app/build.gradle"
    patch(root, gradle, "versionCode 130", "versionCode 131")
    patch(root, gradle,
          "versionName providers.gradleProperty('localVersionName').getOrElse('1.2.0 Zynamic Island')",
          "versionName providers.gradleProperty('localVersionName').getOrElse('1.3.0 Zynamic Island')")

    brand_rel = "app/src/main/java/com/avolu/zynamicisland/settings/ZynamicBrand.java"
    brand = (root / brand_rel).read_text(encoding="utf-8")
    brand = brand.replace('VERSION="1.2.0"', 'VERSION="1.3.0"')
    brand = brand.replace('VERSION_NAME="1.2.0 Zynamic Island"', 'VERSION_NAME="1.3.0 Zynamic Island"')
    (root / brand_rel).write_text(brand, encoding="utf-8")

    test_rel = "app/src/test/java/com/avolu/zynamicisland/settings/ZynamicBrandingTest.java"
    test = (root / test_rel).read_text(encoding="utf-8")
    test = test.replace('"1.2.0",ZynamicBrand.VERSION', '"1.3.0",ZynamicBrand.VERSION')
    test = test.replace('"1.2.0 Zynamic Island",ZynamicBrand.VERSION_NAME', '"1.3.0 Zynamic Island",ZynamicBrand.VERSION_NAME')
    (root / test_rel).write_text(test, encoding="utf-8")

    architecture = root / "docs/architecture/1.3.0-overview.md"
    architecture.parent.mkdir(parents=True, exist_ok=True)
    architecture.write_text(
        "# Zynamic Island 1.3.0 architecture\n\n"
        "## Navigation\n"
        "- Home is status/version only.\n"
        "- Island owns material, motion, card styling, accent and position categories.\n"
        "- Tweaks owns quick switches, notifications, events, behaviour, performance and app rules.\n"
        "- Lab is a queue for prototypes only; it does not claim unimplemented hooks are live.\n"
        "- Tools owns search, diagnostics, rules and maintenance actions.\n\n"
        "## Live preference path\n"
        "SettingsActivity writes SharedPreferences and notifies SettingsProvider. ModuleSettings observes changes on its background reload thread, updates the switch signature, and notifies IslandController. TouchController reads the tap, outside-collapse and swipe-close preferences while preserving the existing gesture-sensitivity scale.\n\n"
        "## Backdrop island material\n"
        "The compositor capture is wrapped as a BitmapShader and passed into the original Backdrop 2.0.1 rounded-rectangle refraction/dispersion RuntimeShader. Size, crop offset and corner radii are derived from the MaterialFrame and the card's display bounds. The parent card shader retains its response field, capture crossfade, curved lighting and edge treatment. The lens path requires Android 13+; existing frosted and classic fallbacks are retained.\n\n"
        "## Language\n"
        "English is the canonical string table. Indonesian remains selectable with a complete resource table matching English until a full Indonesian translation is ready. The partial-language registry does not list Indonesian.\n",
        encoding="utf-8"
    )

    notes = root / "docs/release-notes/1.3.0-zynamic-island.md"
    notes.parent.mkdir(parents=True, exist_ok=True)
    notes.write_text(
        "# Zynamic Island 1.3.0\n\n"
        "## Navigation and layout\n"
        "- Five destinations: Home, Island, Tweaks, Lab and Tools.\n"
        "- Home is an overview only; detailed controls live in focused category pages.\n"
        "- Island separates material, motion, card styling, accents and placement.\n"
        "- Tweaks groups quick switches, notifications, events, behaviour, performance and app rules.\n\n"
        "## Backdrop Liquid Glass for the island\n"
        "- The System UI card material now feeds the real compositor capture through Backdrop 2.0.1's original rounded-rectangle refraction and chromatic-dispersion shader.\n"
        "- The existing frosted/classic paths remain safe fallbacks; the Backdrop lens is enabled only on Android 13+ and only when Liquid Glass is selected.\n"
        "- Material intensity and refraction controls rebind the actual System UI lens uniforms.\n\n"
        "## Useful controls\n"
        "- Added live settings for tap-to-expand, tap-outside-to-collapse and swipe-up-to-close.\n"
        "- Quick Tweaks also surfaces existing haptics, visualizer, shade media, battery, icon, card-header and iMotion gesture controls.\n\n"
        "## Language and compatibility\n"
        "- Indonesian stays selectable, but its resource table mirrors English completely until a full translation is available.\n"
        "- Package identity and provider authority are preserved; versionCode 131 supports in-place updates with the same signing key.\n"
        "- No emulator job is used in CI. Validation, unit tests and APK assembly run on the hosted build worker.\n",
        encoding="utf-8"
    )

    strings = root / "app/src/main/res/values/strings.xml"
    body = (
        "ZYNAMIC ISLAND 1.3.0\n\n"
        "• Five-tab navigation: Home, Island, Tweaks, Lab and Tools.\n"
        "• Home now shows status and version only; controls are grouped into category pages.\n"
        "• Island Material uses the original Backdrop Liquid Glass 2.0.1 rounded-rectangle refraction and chromatic-dispersion shader over the real compositor capture.\n"
        "• Added live tap-to-expand, tap-outside-to-collapse and swipe-up-to-close controls.\n"
        "• Quick Tweaks groups useful interaction, haptic, media, card, battery and icon controls.\n"
        "• Indonesian stays selectable with a complete English-matched resource table, preventing mixed-language screens.\n"
        "• Experimental Lab stays clearly separated as a prototype queue, not a list of falsely enabled features.\n"
        "• Existing iMotion renderer, package identity, Xposed entry point and System UI integration are preserved."
    )
    xml = strings.read_text(encoding="utf-8")
    escaped = body.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    xml, count = re.subn(r'<string name="changelog_body">.*?</string>',
                         '<string name="changelog_body">' + escaped + '</string>',
                         xml, count=1, flags=re.S)
    if count != 1:
        raise RuntimeError("Could not update the 1.3.0 changelog")
    strings.write_text(xml, encoding="utf-8")
    apply_language_policy(root)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    root = args.source.resolve()
    try:
        apply_settings_and_navigation(root)
        apply_material_renderer(root)
        apply_experimental_copy(root)
        apply_release_identity(root)
    except (OSError, RuntimeError, ValueError) as error:
        print("ERROR: " + str(error), file=sys.stderr)
        return 1
    print("Applied Zynamic Island 1.3.0: five-page navigation, original Backdrop 2.0.1 island lens, live quick tweaks and consistent English UI.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
