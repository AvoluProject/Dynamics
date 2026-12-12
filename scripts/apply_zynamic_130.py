#!/usr/bin/env python3
"""Apply Zynamic Island 1.3.0 navigation, quick tweaks and the original Backdrop lens renderer."""
from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path
import sys


def patch(root: Path, rel: str, old: str, new: str, count: int = 1) -> None:
    path = root / rel
    if not path.is_file():
        raise RuntimeError("Missing required file: " + rel)
    data = path.read_text(encoding="utf-8")
    found = data.count(old)
    if found != count:
        raise RuntimeError(f"Patch guard failed for {rel}: expected {count}, found {found}")
    path.write_text(data.replace(old, new), encoding="utf-8")


def replace_method(path: Path, start: str, end: str, replacement: str) -> None:
    data = path.read_text(encoding="utf-8")
    if data.count(start) != 1 or data.count(end) != 1:
        raise RuntimeError(f"Method boundary guard failed in {path.name}: {start}")
    left = data.index(start)
    right = data.index(end, left + len(start))
    if right <= left:
        raise RuntimeError("Invalid method boundaries in " + path.name)
    path.write_text(data[:left] + replacement + data[right:], encoding="utf-8")


def apply_material_renderer(root: Path) -> None:
    rel = "app/src/main/java/com/avolu/zynamicisland/island/material/FrostedSurface.java"
    path = root / rel
    data = path.read_text(encoding="utf-8")

    # The card renderer already owns the compositor capture. Feed that exact capture through
    # Backdrop's original rounded-rectangle refraction/dispersion shader before the card shader.
    data = data.replace(
        "import android.graphics.Shader;\n",
        "import android.graphics.Shader;\nimport android.os.Build;\n",
        1
    )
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
    if data.count(constructor) != 1:
        raise RuntimeError("FrostedSurface input constructor changed; lens hook not applied")
    data = data.replace(constructor, constructor_new, 1)

    field_marker = "        BitmapShader field;\n"
    patch(root, rel, field_marker, field_marker + "        RuntimeShader liquidLens;\n")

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
    if data.count(old_calls) != 1:
        raise RuntimeError("FrostedSurface input binding call site changed")
    data = data.replace(old_calls, new_calls, 1)

    cache_marker = "    private float lastCorner=-1,lastCornerPower=-1,phase;\n"
    if data.count(cache_marker) != 1:
        raise RuntimeError("FrostedSurface material cache fields changed")
    data = data.replace(
        cache_marker,
        cache_marker + "    private int lastMaterialStyle=-1;\n    private float lastGlassStrength=-1,lastGlassRefraction=-1;\n",
        1
    )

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
                    Diagnostics.fact("card material","Backdrop 2.0.1 rounded-rect lens + chromatic dispersion");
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
    if data.count(old_bind) != 1:
        raise RuntimeError("FrostedSurface Input.bind signature changed")
    data = data.replace(old_bind, new_bind, 1)
    path.write_text(data, encoding="utf-8")

    shader_rel = "app/src/main/resources/com/avolu/zynamicisland/material/frosted.agsl"
    shader = (root / shader_rel).read_text(encoding="utf-8")
    manual = "    float2 refractionOffset=(uv-0.5)*liquidGlassRefraction*2.2*response;\n"
    if shader.count(manual) != 1:
        raise RuntimeError("Expected 1.2.0 manual refraction block is missing")
    shader = shader.replace(manual, "", 1)
    shader = shader.replace(
        "background.eval(sourceOffset+(position+refractionOffset)*sourceScale)",
        "background.eval(sourceOffset+position*sourceScale)",
        1
    )
    shader = shader.replace(
        "previousBackground.eval(previousSourceOffset+(position+refractionOffset)*previousSourceScale)",
        "previousBackground.eval(previousSourceOffset+position*previousSourceScale)",
        1
    )
    shader = shader.replace(
        "lit+=(lit-surface)*(.18*response*rim*liquidGlassRefraction);",
        "lit+=(lit-surface)*(.18*response*rim);",
        1
    )
    (root / shader_rel).write_text(shader, encoding="utf-8")


def apply_navigation_and_pages(root: Path) -> None:
    rel = "app/src/main/java/com/avolu/zynamicisland/settings/SettingsActivity.java"
    path = root / rel
    data = path.read_text(encoding="utf-8")

    patch(root, rel,
          'selectedTab = savedInstanceState == null ? 0 : Math.max(0, Math.min(3, savedInstanceState.getInt("settings.selectedTab", 0)));',
          'selectedTab = savedInstanceState == null ? 0 : Math.max(0, Math.min(4, savedInstanceState.getInt("settings.selectedTab", 0)));')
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
        raise RuntimeError("Expected four-tab navigation block was not found")
    data = data.replace(old_nav, new_nav, 1)
    path.write_text(data, encoding="utf-8")

    # Dashboard contains status and version only; all controls live behind the category tabs.
    dashboard = """    private void hub() {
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
    replace_method(path, "    private void hub() {\n", "    private void aboutPage() {\n", dashboard)

    # The Island tab is a category map, never a long list of controls.
    settings_start = "    private void settingsTab() {\n"
    display_start = "    private void displayPage() {\n"
    if data.count(settings_start) != 1 or data.count(display_start) != 1:
        # Read the latest file after the dashboard operation above.
        data = path.read_text(encoding="utf-8")
    else:
        data = path.read_text(encoding="utf-8")
    # Remove the legacy one-page Settings tab inserted by 1.1.0.
    a = data.index(settings_start)
    b = data.index(display_start, a + len(settings_start))
    data = data[:a] + data[b:]

    # Replace the old all-in-one appearance page with a focused category hub.
    appearance_start = "    private void displayPage() {\n"
    preview_toggle_start = "    /** A switch whose result the preview shows right away. */\n"
    island_page = """    private void displayPage() {
        ui.title(page,"Island","Material, motion, card styling and placement.",22);
        LinearLayout categories=ui.card(page);
        ui.linkRow(categories,"Material & Liquid Glass","Original Backdrop 2.0.1 lens material for island cards.",()->open(this::materialPage));
        ui.linkRow(categories,"Motion & Animation","iMotion, spring profile, speed and transition behaviour.",()->open(this::motionPage));
        ui.linkRow(categories,"Card Styling","Shape, icons, battery visibility and card details.",()->open(this::cardStylePage));
        ui.linkRow(categories,"Accent & Ambient Glow","Colour system, album glow and appearance accents.",()->open(this::accentGlowPage));
        ui.linkRow(categories,"Position & Camera","Island alignment, cutout calibration and placement preview.",()->open(position::open));
        ui.note(page,"Open a category to change its controls. The dashboard does not duplicate these options.");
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
        ui.category(page,"Backdrop 2.0.1","The material island uses the original rounded-rectangle lens and chromatic-dispersion shader on Android 13+.");
        new LiquidGlassTuningScreen(this,ui,prefs).addTo(ui.card(page));
        ui.note(page,"On older Android versions the existing frosted material remains the safe fallback. The System UI renderer uses the real compositor capture, not a painted gradient.");
    }

    private void motionPage() {
        subPage("Motion & Animation");
        showPreview();
        radios(R.string.anim_title,R.string.desc_animation,
                new int[]{R.string.anim_new,R.string.anim_legacy,R.string.imode_title},
                new int[]{OneUi.TAG_DEFAULT,0,OneUi.TAG_RECOMMENDED},
                flag(ModuleSettings.KEY_I_MODE,false) ? 2 : flag(ModuleSettings.KEY_LEGACY_ANIMATION,false) ? 1 : 0,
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
        ui.category(page,"Interaction shortcuts");
        LinearLayout gestures=ui.card(page);
        quickSwitch(gestures,"Hide compact island with swipe up","Applies to iMotion compact mode.",ModuleSettings.KEY_SWIPE_UP_HIDES,true);
        quickSwitch(gestures,"Expand island with swipe down","Use a downward pull instead of opening the notification shade.",ModuleSettings.KEY_SWIPE_DOWN_OPENS,true);
        quickSwitch(gestures,"Swipe up to close expanded cards","Disable this if you prefer to close cards using the Back gesture.",ModuleSettings.KEY_SWIPE_UP_CLOSE_CARDS,true);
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
        ui.title(page,"Tweaks","Small controls and feature groups, separated from the dashboard.",22);
        LinearLayout categories=ui.card(page);
        ui.linkRow(categories,"Quick Tweaks","Useful switches that act immediately.",()->open(this::quickTweaksPage));
        ui.linkRow(categories,getString(R.string.ui_notifications),getString(R.string.ui_notifications_summary),()->open(this::notificationsPage));
        ui.linkRow(categories,getString(R.string.hub_events),getString(R.string.hub_events_sum),()->open(this::eventsPage));
        ui.linkRow(categories,getString(R.string.ui_behavior),getString(R.string.ui_behavior_summary),()->open(this::behaviorPage));
        ui.linkRow(categories,getString(R.string.ui_performance),getString(R.string.ui_performance_summary),()->open(this::performancePage));
        ui.linkRow(categories,"App Filters & Rules","Choose which apps and smart rules can create cards.",()->open(this::appsPage));
        ui.note(page,"Every option is grouped by purpose instead of being stacked on one screen.");
    }

    private void quickTweaksPage() {
        subPage("Quick Tweaks");
        ui.category(page,"Touch & Navigation");
        LinearLayout touch=ui.card(page);
        quickSwitch(touch,"Tap pill to expand","A single tap opens the compact island.",ModuleSettings.KEY_TAP_TO_EXPAND,true);
        quickSwitch(touch,"Tap outside to close cards","Tap empty space outside the expanded card stack to collapse it.",ModuleSettings.KEY_TAP_OUTSIDE_COLLAPSE,true);
        quickSwitch(touch,"Swipe up to close cards","Allow an upward swipe to collapse the expanded stack.",ModuleSettings.KEY_SWIPE_UP_CLOSE_CARDS,true);
        quickSwitch(touch,"Hide compact island with swipe up","Hide the compact iMotion pill.",ModuleSettings.KEY_SWIPE_UP_HIDES,true);
        quickSwitch(touch,"Expand island with swipe down","Open island cards with a downward pull.",ModuleSettings.KEY_SWIPE_DOWN_OPENS,true);
        ui.category(page,"Feedback & Cards");
        LinearLayout appearance=ui.card(page);
        quickSwitch(appearance,"Haptic feedback","Vibrate on island transitions and button actions.",ModuleSettings.KEY_HAPTICS,true);
        quickSwitch(appearance,"Audio visualizer","Show the audio waveform in the media card.",ModuleSettings.KEY_VISUALIZER,true);
        quickSwitch(appearance,"Media card in notification shade","Use the island media card in place of the stock shade player.",ModuleSettings.KEY_SHADE_MEDIA,true);
        quickSwitch(appearance,"Always show the island","Keep an empty island visible when no activity is active.",ModuleSettings.KEY_ALWAYS_VISIBLE,false);
        quickSwitch(appearance,"Compact event icons","Use smaller icons for short system events.",ModuleSettings.KEY_COMPACT_EVENT_ICONS,false);
        quickSwitch(appearance,"Show card headers","Display card title rows.",ModuleSettings.KEY_CARD_HEADER,true);
        quickSwitch(appearance,"Use app-coloured icons","Keep app icon colours rather than monochrome glyphs.",ModuleSettings.KEY_COLOR_ICONS,false);
        ui.switchRow(appearance,getString(R.string.ui_show_battery_icon),getString(R.string.ui_show_battery_icon_summary),
                !flag(ModuleSettings.KEY_HIDE_BATTERY_ICON,true),on->prefs.edit().putBoolean(ModuleSettings.KEY_HIDE_BATTERY_ICON,!on).apply());
        ui.note(page,"These controls are connected to existing render and gesture settings. Changes are saved immediately.");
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
        // The old Search route lands on the new Island category hub.
        stack.size();
        subPage("Island");
        ui.title(page,"Island","Material, motion, card styling and placement.",22);
        LinearLayout categories=ui.card(page);
        ui.linkRow(categories,"Material & Liquid Glass","Original Backdrop 2.0.1 lens material for island cards.",()->open(this::materialPage));
        ui.linkRow(categories,"Motion & Animation","iMotion, spring profile, speed and transition behaviour.",()->open(this::motionPage));
        ui.linkRow(categories,"Card Styling","Shape, icons, battery visibility and card details.",()->open(this::cardStylePage));
        ui.linkRow(categories,"Accent & Ambient Glow","Colour system, album glow and appearance accents.",()->open(this::accentGlowPage));
        ui.linkRow(categories,"Position & Camera","Island alignment, cutout calibration and placement preview.",()->open(position::open));
    }

    private void materialPage() {}
    private void motionPage() {}
    private void cardStylePage() {}
    private void accentGlowPage() {}
    private void tweaksTab() {}
    private void quickTweaksPage() {}
    private void toolsTab() {}
"""
    )
    import textwrap
    ...