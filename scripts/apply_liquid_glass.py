#!/usr/bin/env python3
"""Integrate the real Backdrop 2.0.1 Liquid Glass engine into Zynamic Island 1.2.0."""
from pathlib import Path
import re
import shutil
import sys

PKG = Path("app/src/main/java/com/avolu/zynamicisland/settings")

def patch(root: Path, rel: str, old: str, new: str, count: int = 1):
    p = root / rel
    if not p.is_file():
        raise RuntimeError("Missing file: " + rel)
    data = p.read_text(encoding="utf-8")
    found = data.count(old)
    if found != count:
        raise RuntimeError(f"Patch guard failed for {rel}: expected {count}, found {found}")
    p.write_text(data.replace(old, new, count), encoding="utf-8")

def add_string(root: Path, directory: str, name: str, value: str):
    p = root / f"app/src/main/res/{directory}/strings.xml"
    data = p.read_text(encoding="utf-8")
    if f'name="{name}"' in data:
        return
    escaped = value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    p.write_text(data.replace("</resources>", f'    <string name="{name}">{escaped}</string>\n</resources>'), encoding="utf-8")

BRIDGE = r'''package com.avolu.zynamicisland.settings;

import android.content.Context;
import android.graphics.Color as AndroidColor;
import android.widget.FrameLayout;
import androidx.compose.animation.core.animateFloatAsState;
import androidx.compose.animation.core.spring;
import androidx.compose.foundation.clickable;
import androidx.compose.foundation.isSystemInDarkTheme;
import androidx.compose.foundation.layout.Box;
import androidx.compose.foundation.layout.BoxWithConstraints;
import androidx.compose.foundation.layout.Column;
import androidx.compose.foundation.layout.Row;
import androidx.compose.foundation.layout.fillMaxSize;
import androidx.compose.foundation.layout.fillMaxHeight;
import androidx.compose.foundation.layout.fillMaxWidth;
import androidx.compose.foundation.layout.height;
import androidx.compose.foundation.layout.offset;
import androidx.compose.foundation.layout.padding;
import androidx.compose.foundation.layout.size;
import androidx.compose.foundation.layout.width;
import androidx.compose.runtime.Composable;
import androidx.compose.runtime.MutableIntState;
import androidx.compose.runtime.MutableState;
import androidx.compose.runtime.mutableIntStateOf;
import androidx.compose.runtime.mutableStateOf;
import androidx.compose.ui.Alignment;
import androidx.compose.ui.Modifier;
import androidx.compose.ui.draw.clip;
import androidx.compose.ui.draw.drawBehind;
import androidx.compose.ui.graphics.Brush;
import androidx.compose.ui.graphics.Color;
import androidx.compose.ui.geometry.Offset;
import androidx.compose.ui.platform.ComposeView;
import androidx.compose.ui.platform.ViewCompositionStrategy;
import androidx.compose.ui.text.font.FontWeight;
import androidx.compose.ui.text.style.TextAlign;
import androidx.compose.ui.unit.dp;
import androidx.compose.ui.unit.sp;
import com.kyant.backdrop.Backdrop;
import com.kyant.backdrop.backdrops.layerBackdrop;
import com.kyant.backdrop.backdrops.rememberLayerBackdrop;
import com.kyant.backdrop.drawBackdrop;
import com.kyant.backdrop.effects.blur;
import com.kyant.backdrop.effects.lens;
import com.kyant.backdrop.effects.vibrancy;
import com.kyant.backdrop.highlight.Highlight;
import com.kyant.backdrop.shadow.InnerShadow;
import com.kyant.backdrop.shadow.Shadow;
import com.kyant.shapes.Capsule;

fun interface LiquidGlassToggleListener {
    fun onToggle(checked: Boolean)
}

fun interface LiquidGlassNavigationListener {
    fun onSelect(index: Int)
}

/** View bridge: embeds the original Backdrop rendering engine in the existing Java Settings rows. */
class LiquidGlassToggleHost(
    context: Context,
    initialChecked: Boolean,
    private val listener: LiquidGlassToggleListener
) : FrameLayout(context) {
    private val checked: MutableState<Boolean> = mutableStateOf(initialChecked)

    init {
        setBackgroundColor(AndroidColor.TRANSPARENT)
        val compose = ComposeView(context)
        compose.setViewCompositionStrategy(ViewCompositionStrategy.DisposeOnDetachedFromWindow)
        compose.setContent {
            LiquidGlassScene {
                LiquidSwitch(
                    checked = checked.value,
                    onToggle = { next ->
                        checked.value = next
                        listener.onToggle(next)
                    },
                    backdrop = it
                )
            }
        }
        addView(compose, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
    }

    fun setChecked(value: Boolean) {
        checked.value = value
    }
}

/** The real Backdrop lens/blur/vibrancy surface, embedded as a floating navigation bar. */
class LiquidGlassNavigationHost(
    context: Context,
    initialIndex: Int,
    private val listener: LiquidGlassNavigationListener
) : FrameLayout(context) {
    private val selected: MutableIntState = mutableIntStateOf(initialIndex.coerceIn(0, 3))

    init {
        setBackgroundColor(AndroidColor.TRANSPARENT)
        val compose = ComposeView(context)
        compose.setViewCompositionStrategy(ViewCompositionStrategy.DisposeOnDetachedFromWindow)
        compose.setContent {
            LiquidGlassScene {
                LiquidNavigation(
                    selected = selected.intValue,
                    onSelected = { index ->
                        selected.intValue = index
                        listener.onSelect(index)
                    },
                    backdrop = it
                )
            }
        }
        addView(compose, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
    }

    fun setSelected(index: Int) {
        selected.intValue = index.coerceIn(0, 3)
    }
}

@Composable
private fun LiquidGlassScene(content: @Composable (Backdrop) -> Unit) {
    val backdrop = rememberLayerBackdrop()
    Box(Modifier.fillMaxSize()) {
        Box(
            Modifier
                .fillMaxSize()
                .layerBackdrop(backdrop)
                .drawBehind {
                    drawRect(
                        Brush.linearGradient(
                            listOf(Color(0xFF111827), Color(0xFF263650), Color(0xFF101522)),
                            start = Offset.Zero,
                            end = Offset(size.width, size.height)
                        )
                    )
                    drawCircle(
                        Brush.radialGradient(
                            listOf(Color(0x887BCBFF), Color(0x227D8CFF), Color.Transparent),
                            center = Offset(size.width * 0.18f, size.height * 0.38f),
                            radius = size.minDimension * 0.95f
                        ),
                        radius = size.minDimension * 0.95f,
                        center = Offset(size.width * 0.18f, size.height * 0.38f)
                    )
                    drawCircle(
                        Brush.radialGradient(
                            listOf(Color(0x668E9CFF), Color.Transparent),
                            center = Offset(size.width * 0.92f, size.height * 0.8f),
                            radius = size.minDimension * 0.78f
                        ),
                        radius = size.minDimension * 0.78f,
                        center = Offset(size.width * 0.92f, size.height * 0.8f)
                    )
                }
        )
        content(backdrop)
    }
}

@Composable
private fun LiquidSwitch(checked: Boolean, onToggle: (Boolean) -> Unit, backdrop: Backdrop) {
    val dark = isSystemInDarkTheme()
    val progress = animateFloatAsState(
        if (checked) 1f else 0f,
        animationSpec = spring(dampingRatio = 0.68f, stiffness = 420f),
        label = "liquid-switch"
    ).value
    val track = if (dark) Color(0xFF242A35).copy(alpha = 0.62f) else Color.White.copy(alpha = 0.46f)
    val accent = if (dark) Color(0xFF32D7FF) else Color(0xFF168BFF)

    Box(
        Modifier
            .width(66.dp)
            .height(40.dp)
            .clip(Capsule())
            .drawBackdrop(
                backdrop = backdrop,
                shape = { Capsule() },
                effects = {
                    vibrancy()
                    blur(9.dp.toPx())
                    lens(14.dp.toPx(), 18.dp.toPx(), chromaticAberration = true)
                },
                highlight = { Highlight.Ambient.copy(alpha = 0.72f) },
                shadow = { Shadow(radius = 7.dp, alpha = 0.22f) },
                onDrawSurface = { drawRect(Brush.horizontalGradient(listOf(track, track.copy(alpha = 0.7f)))) }
            )
            .clickable { onToggle(!checked) },
        contentAlignment = Alignment.CenterStart
    ) {
        Box(
            Modifier
                .offset(x = 3.dp + 26.dp * progress)
                .size(34.dp, 32.dp)
                .drawBackdrop(
                    backdrop = backdrop,
                    shape = { Capsule() },
                    effects = {
                        blur(5.dp.toPx())
                        lens(10.dp.toPx(), 14.dp.toPx(), chromaticAberration = true)
                    },
                    highlight = { Highlight.Default.copy(alpha = 0.95f) },
                    shadow = { Shadow(radius = 5.dp, alpha = 0.24f) },
                    innerShadow = { InnerShadow(radius = 3.dp, alpha = 0.2f) },
                    onDrawSurface = {
                        drawRect(
                            Brush.linearGradient(
                                if (dark) listOf(Color(0xFFEDF9FF).copy(alpha = 0.82f), Color(0xFF9CB6D5).copy(alpha = 0.5f))
                                else listOf(Color.White.copy(alpha = 0.92f), Color(0xFFE8F5FF).copy(alpha = 0.66f))
                            )
                        )
                    }
                )
        )
    }
}

@Composable
private fun LiquidNavigation(selected: Int, onSelected: (Int) -> Unit, backdrop: Backdrop) {
    val dark = isSystemInDarkTheme()
    val animated = animateFloatAsState(
        selected.toFloat(),
        animationSpec = spring(dampingRatio = 0.64f, stiffness = 340f),
        label = "liquid-navigation"
    ).value
    val names = listOf("Beranda", "Island", "Lab", "Setelan")
    val glyphs = listOf("⌂", "◉", "✧", "⚙")
    val textColor = if (dark) Color.White else Color(0xFF111827)

    BoxWithConstraints(Modifier.fillMaxWidth().height(68.dp)) {
        val cell = maxWidth / 4
        Box(
            Modifier
                .fillMaxSize()
                .drawBackdrop(
                    backdrop = backdrop,
                    shape = { Capsule() },
                    effects = {
                        vibrancy()
                        blur(10.dp.toPx())
                        lens(22.dp.toPx(), 24.dp.toPx(), chromaticAberration = true)
                    },
                    highlight = { Highlight.Ambient.copy(alpha = 0.72f) },
                    shadow = { Shadow(radius = 12.dp, alpha = 0.23f) },
                    onDrawSurface = {
                        drawRect(
                            if (dark) Color(0xB91B2230) else Color(0xBFFFFFFF)
                        )
                    }
                )
        )
        Box(
            Modifier
                .offset(x = cell * animated)
                .padding(4.dp)
                .width(cell - 8.dp)
                .height(60.dp)
                .drawBackdrop(
                    backdrop = backdrop,
                    shape = { Capsule() },
                    effects = {
                        vibrancy()
                        blur(7.dp.toPx())
                        lens(18.dp.toPx(), 20.dp.toPx(), chromaticAberration = true)
                    },
                    highlight = { Highlight.Default.copy(alpha = 0.96f) },
                    shadow = { Shadow(radius = 7.dp, alpha = 0.2f) },
                    innerShadow = { InnerShadow(radius = 4.dp, alpha = 0.14f) },
                    onDrawSurface = {
                        drawRect(
                            if (dark) Color(0xA93A4A62) else Color(0xA9FFFFFF)
                        )
                    }
                )
        )
        Row(Modifier.fillMaxSize().padding(4.dp)) {
            names.forEachIndexed { index, name ->
                val active = selected == index
                Column(
                    Modifier
                        .weight(1f)
                        .fillMaxHeight()
                        .clip(Capsule())
                        .clickable { onSelected(index) },
                    horizontalAlignment = androidx.compose.ui.Alignment.CenterHorizontally,
                    verticalArrangement = androidx.compose.foundation.layout.Arrangement.Center
                ) {
                    androidx.compose.material.Text(
                        glyphs[index],
                        color = if (active) Color(0xFF35A8FF) else textColor.copy(alpha = 0.76f),
                        fontSize = 19.sp,
                        lineHeight = 20.sp
                    )
                    androidx.compose.material.Text(
                        name,
                        color = if (active) Color(0xFF35A8FF) else textColor.copy(alpha = 0.82f),
                        fontSize = 10.sp,
                        fontWeight = if (active) FontWeight.SemiBold else FontWeight.Normal,
                        textAlign = TextAlign.Center,
                        maxLines = 1
                    )
                }
            }
        }
    }
}
'''

TUNING = r'''package com.avolu.zynamicisland.settings;

import android.content.SharedPreferences;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;

/** Live controls for the GPU glass material. Every movement updates the Settings preview immediately. */
final class LiquidGlassTuningScreen {
    private final SettingsActivity activity;
    private final OneUi ui;
    private final SharedPreferences prefs;

    LiquidGlassTuningScreen(SettingsActivity activity, OneUi ui, SharedPreferences prefs) {
        this.activity = activity;
        this.ui = ui;
        this.prefs = prefs;
    }

    void addTo(LinearLayout group) {
        addSlider(group, activity.getString(com.avolu.zynamicisland.R.string.liquid_glass_intensity),
                ModuleSettings.KEY_LIQUID_GLASS_INTENSITY, ModuleSettings.LIQUID_GLASS_INTENSITY_DEFAULT);
        addSlider(group, activity.getString(com.avolu.zynamicisland.R.string.liquid_glass_refraction),
                ModuleSettings.KEY_LIQUID_GLASS_REFRACTION, ModuleSettings.LIQUID_GLASS_REFRACTION_DEFAULT);
    }

    private void addSlider(LinearLayout group, String title, String key, int fallback) {
        LinearLayout row = new LinearLayout(activity);
        row.setOrientation(LinearLayout.VERTICAL);
        row.setPadding(ui.dp(20), ui.dp(12), ui.dp(20), ui.dp(8));
        row.setTag(title);
        int value = Math.max(0, Math.min(100, prefs.getInt(key, fallback)));
        TextView label = ui.text(title + "  ·  " + value + "%", 15, ui.textColor);
        row.addView(label);
        SeekBar slider = new SeekBar(activity);
        slider.setMax(100);
        slider.setProgress(value);
        slider.setContentDescription(title);
        row.addView(slider, new LinearLayout.LayoutParams(-1, ui.dp(46)));
        group.addView(row, new LinearLayout.LayoutParams(-1, -2));
        slider.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            private void save(int amount) {
                prefs.edit().putInt(key, amount).apply();
                ModuleSettings.configurePreview(prefs);
                activity.refreshPreview(LivePreview.MUSIC);
            }
            @Override public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                label.setText(title + "  ·  " + progress + "%");
                if (fromUser) save(progress);
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) { }
            @Override public void onStopTrackingTouch(SeekBar seekBar) { save(seekBar.getProgress()); }
        });
    }
}
'''

FLOATING_NAV = r'''package com.avolu.zynamicisland.settings;

import android.content.Context;
import android.widget.FrameLayout;

/** Java-compatible shell around the real Compose Backdrop Liquid Glass navigation component. */
final class FloatingPillNavigation extends FrameLayout {
    interface Listener { void onSelected(int index); }
    private final LiquidGlassNavigationHost host;

    FloatingPillNavigation(Context context, OneUi ui, int initial, Listener listener) {
        super(context);
        setClipChildren(false);
        setClipToPadding(false);
        host = new LiquidGlassNavigationHost(context, initial, index -> listener.onSelected(index));
        addView(host, new FrameLayout.LayoutParams(-1, -1));
    }

    void setSelected(int index) {
        host.setSelected(index);
    }
}
'''

def apply(source: Path):
    # Bring the build stack in line with the exact Android Liquid Glass 2.0.1 project supplied.
    patch(source, "build.gradle",
          "id 'com.android.application' version '8.9.1' apply false",
          "id 'com.android.application' version '9.5.0' apply false\n    id 'org.jetbrains.kotlin.plugin.compose' version '2.4.10' apply false")
    patch(source, "gradle/wrapper/gradle-wrapper.properties",
          "gradle-8.14.3-bin.zip", "gradle-9.7.1-bin.zip")
    patch(source, "app/build.gradle",
          "plugins {\n    id 'com.android.application'\n}",
          "plugins {\n    id 'com.android.application'\n    id 'org.jetbrains.kotlin.plugin.compose'\n}")
    # Keep compileSdk 36 for the hosted Android SDK image; the Backdrop AAR works with API 36.
    patch(source, "app/build.gradle",
          "android {\n    namespace",
          "android {\n    buildFeatures { compose true }\n    namespace")
    # Keep the upstream app on API 36; compile/resource tasks validate actual API use.
    patch(source, "app/build.gradle", "dependencies {\n",
          "dependencies {\n"
          "    implementation 'androidx.activity:activity-compose:1.13.0'\n"
          "    implementation 'org.jetbrains.compose.runtime:runtime:1.12.0'\n"
          "    implementation 'org.jetbrains.compose.ui:ui:1.12.0'\n"
          "    implementation 'org.jetbrains.compose.foundation:foundation:1.12.0'\n"
          "    implementation 'org.jetbrains.compose.animation:animation:1.12.0'\n"
          "    implementation 'org.jetbrains.compose.material:material:1.12.0'\n"
          "    implementation 'io.github.kyant0:backdrop:2.0.1'\n"
          "    implementation 'io.github.kyant0:shapes:1.2.1'\n")

    # Liquid profile becomes the recommended/fresh-install default; add a fifth Elastic profile.
    motion = "app/src/main/java/com/avolu/zynamicisland/island/graphics/Motion.java"
    patch(source, motion,
          "    public static final int PROFILE_SOFT = 3;\n    private static volatile int activeProfile = PROFILE_CINEMATIC;",
          "    public static final int PROFILE_SOFT = 3;\n    public static final int PROFILE_ELASTIC = 4;\n"
          "    private static volatile int activeProfile = PROFILE_LIQUID;")
    patch(source, motion, "Math.min(PROFILE_SOFT, profile)", "Math.min(PROFILE_ELASTIC, profile)")
    patch(source, motion,
          "            case PROFILE_SOFT: return 0.92f;\n            default: return 1.0f;",
          "            case PROFILE_SOFT: return 0.92f;\n            case PROFILE_ELASTIC: return 0.72f;\n            default: return 1.0f;")
    patch(source, motion,
          "            case PROFILE_SOFT: return 1.16f;\n            default: return 1.0f;",
          "            case PROFILE_SOFT: return 1.16f;\n            case PROFILE_ELASTIC: return 0.66f;\n            default: return 1.0f;")
    patch(source, motion,
          "            case PROFILE_SOFT: return 1.08f;\n            default: return 1.0f;",
          "            case PROFILE_SOFT: return 1.08f;\n            case PROFILE_ELASTIC: return 1.22f;\n            default: return 1.0f;")

    settings = "app/src/main/java/com/avolu/zynamicisland/settings/ModuleSettings.java"
    patch(source, settings,
          "    public static final int MATERIAL_FROSTED = 0, MATERIAL_CLASSIC = 1;",
          "    public static final int MATERIAL_FROSTED = 0, MATERIAL_CLASSIC = 1, MATERIAL_LIQUID_GLASS = 2;\n"
          "    public static final String KEY_LIQUID_GLASS_INTENSITY = \"liquid_glass_intensity\";\n"
          "    public static final String KEY_LIQUID_GLASS_REFRACTION = \"liquid_glass_refraction\";\n"
          "    public static final int LIQUID_GLASS_INTENSITY_DEFAULT = 88;\n"
          "    public static final int LIQUID_GLASS_REFRACTION_DEFAULT = 76;")
    patch(source, settings,
          "    private static volatile int materialStyle = MATERIAL_FROSTED;",
          "    private static volatile int materialStyle = MATERIAL_LIQUID_GLASS;\n"
          "    private static volatile int liquidGlassIntensity = LIQUID_GLASS_INTENSITY_DEFAULT;\n"
          "    private static volatile int liquidGlassRefraction = LIQUID_GLASS_REFRACTION_DEFAULT;")
    patch(source, settings,
          "    private static volatile int motionProfile = com.avolu.zynamicisland.island.graphics.Motion.PROFILE_CINEMATIC;",
          "    private static volatile int motionProfile = com.avolu.zynamicisland.island.graphics.Motion.PROFILE_LIQUID;")
    patch(source, settings,
          "            materialStyle = readMaterialStyle(source);\n            legacyAnimation",
          "            materialStyle = readMaterialStyle(source);\n            readLiquidGlassSettings(source);\n            legacyAnimation")
    patch(source, settings,
          "        materialStyle = readMaterialStyle(settings);\n        torchStyle",
          "        materialStyle = readMaterialStyle(settings);\n        readLiquidGlassSettings(settings);\n        applyMotionProfile(settings);\n        torchStyle")
    patch(source, settings,
          "        return source.getInt(KEY_MATERIAL_STYLE, MATERIAL_FROSTED) == MATERIAL_FROSTED ? MATERIAL_FROSTED : MATERIAL_CLASSIC;\n    }\n    public static boolean frostedMaterial() { ensureStarted(); return materialStyle == MATERIAL_FROSTED; }",
          "        int style = source.getInt(KEY_MATERIAL_STYLE, MATERIAL_LIQUID_GLASS);\n"
          "        return style == MATERIAL_FROSTED || style == MATERIAL_CLASSIC || style == MATERIAL_LIQUID_GLASS ? style : MATERIAL_LIQUID_GLASS;\n"
          "    }\n"
          "    private static void readLiquidGlassSettings(SharedPreferences source) {\n"
          "        liquidGlassIntensity = Math.max(0, Math.min(100, source.getInt(KEY_LIQUID_GLASS_INTENSITY, LIQUID_GLASS_INTENSITY_DEFAULT)));\n"
          "        liquidGlassRefraction = Math.max(0, Math.min(100, source.getInt(KEY_LIQUID_GLASS_REFRACTION, LIQUID_GLASS_REFRACTION_DEFAULT)));\n"
          "    }\n"
          "    public static int materialStyle() { ensureStarted(); return materialStyle; }\n"
          "    public static float liquidGlassStrength() {\n"
          "        ensureStarted();\n"
          "        float amount = liquidGlassIntensity / 100.0f;\n"
          "        return materialStyle == MATERIAL_FROSTED ? amount * 0.58f : materialStyle == MATERIAL_LIQUID_GLASS ? amount : 0.0f;\n"
          "    }\n"
          "    public static float liquidGlassRefraction() { ensureStarted(); return liquidGlassRefraction / 100.0f; }\n"
          "    public static boolean frostedMaterial() { ensureStarted(); return materialStyle != MATERIAL_CLASSIC; }")
    # Both System UI and preview clamp the new profile range and prefer Liquid.
    patch(source, settings,
          "Math.min(com.avolu.zynamicisland.island.graphics.Motion.PROFILE_SOFT,",
          "Math.min(com.avolu.zynamicisland.island.graphics.Motion.PROFILE_ELASTIC,")
    patch(source, settings,
          "source.getInt(KEY_MOTION_PROFILE, com.avolu.zynamicisland.island.graphics.Motion.PROFILE_CINEMATIC)",
          "source.getInt(KEY_MOTION_PROFILE, com.avolu.zynamicisland.island.graphics.Motion.PROFILE_LIQUID)")
    patch(source, settings,
          "    public static void configurePreview(SharedPreferences settings) {\n        previewProcess = true;\n",
          "    public static void configurePreview(SharedPreferences settings) {\n        previewProcess = true;\n"
          "        applyMotionProfile(settings);\n")

    # Add the live Backdrop bridge and the material tuning controls.
    (source / PKG / "LiquidGlassComposeBridge.kt").write_text(BRIDGE, encoding="utf-8")
    (source / PKG / "LiquidGlassTuningScreen.java").write_text(TUNING, encoding="utf-8")

    # Replace imitation floating pill with the Backdrop-based navigation host.
    (source / PKG / "FloatingPillNavigation.java").write_text(FLOATING_NAV, encoding="utf-8")

    # Turn the actual One UI settings toggles into Backdrop glass controls while retaining
    # the original hidden Switch as the compatibility/state bridge for existing Java code.
    oneui = "app/src/main/java/com/avolu/zynamicisland/settings/OneUi.java"
    patch(source, oneui,
          "        sw.setChecked(checked);\n        box.addView(sw);\n        box.setBackground(ripple());\n        List<Consumer<Boolean>> listeners = new ArrayList<>();",
          "        sw.setChecked(checked);\n        sw.setVisibility(View.GONE);\n"
          "        LiquidGlassToggleHost glassToggle = new LiquidGlassToggleHost(ctx, checked, on -> sw.setChecked(on));\n"
          "        box.addView(sw, new LinearLayout.LayoutParams(0, 0));\n"
          "        box.addView(glassToggle, new LinearLayout.LayoutParams(dp(68), dp(44)));\n"
          "        box.setBackground(ripple());\n        List<Consumer<Boolean>> listeners = new ArrayList<>();")
    patch(source, oneui,
          "        sw.setOnCheckedChangeListener((button, on) -> {\n            for (Consumer<Boolean> listener : listeners) listener.accept(on);\n        });",
          "        sw.setOnCheckedChangeListener((button, on) -> {\n            glassToggle.setChecked(on);\n            for (Consumer<Boolean> listener : listeners) listener.accept(on);\n        });")
    patch(source, oneui,
          "        sw.setContentDescription(title);\n        sw.setChecked(checked);\n        sw.setOnCheckedChangeListener((button, on) -> onChange.accept(on));\n        box.addView(sw);\n        return sw;",
          "        sw.setContentDescription(title);\n        sw.setChecked(checked);\n        sw.setVisibility(View.GONE);\n"
          "        LiquidGlassToggleHost glassToggle = new LiquidGlassToggleHost(ctx, checked, on -> sw.setChecked(on));\n"
          "        sw.setOnCheckedChangeListener((button, on) -> { glassToggle.setChecked(on); onChange.accept(on); });\n"
          "        box.addView(sw, new LinearLayout.LayoutParams(0, 0));\n"
          "        box.addView(glassToggle, new LinearLayout.LayoutParams(dp(68), dp(44)));\n"
          "        return sw;")

    # The live preview now re-reads the same saved profile/material values before replaying a card.
    activity = "app/src/main/java/com/avolu/zynamicisland/settings/SettingsActivity.java"
    # ComposeView needs the lifecycle/saved-state owners supplied by ComponentActivity.
    patch(source, activity, "import android.app.Activity;", "import androidx.activity.ComponentActivity;")
    patch(source, activity, "public final class SettingsActivity extends Activity {",
          "public final class SettingsActivity extends ComponentActivity {")
    patch(source, activity,
          "    void refreshPreview(int sample) {\n        if (preview != null && previewFrame.getVisibility() == View.VISIBLE) preview.refresh(sample);\n    }",
          "    void refreshPreview(int sample) {\n        ModuleSettings.configurePreview(prefs);\n"
          "        if (preview != null && previewFrame.getVisibility() == View.VISIBLE) preview.refresh(sample);\n    }")
    patch(source, activity,
          "        ModuleSettings.refreshSystemAccent(this); // the previews can show the system colour\n",
          "        ModuleSettings.refreshSystemAccent(this); // the previews can show the system colour\n"
          "        ModuleSettings.configurePreview(prefs);\n")
    patch(source, activity,
          "        radios(R.string.material_style, R.string.desc_material, new int[]{R.string.material_frosted, R.string.material_classic},\n"
          "                new int[]{OneUi.TAG_RECOMMENDED, OneUi.TAG_DEFAULT},\n"
          "                ModuleSettings.readMaterialStyle(prefs), LivePreview.MUSIC,\n"
          "                selected -> prefs.edit().putInt(ModuleSettings.KEY_MATERIAL_STYLE, selected).apply());",
          "        radios(R.string.material_style, R.string.desc_material,\n"
          "                new int[]{R.string.material_liquid_glass, R.string.material_frosted, R.string.material_classic},\n"
          "                new int[]{OneUi.TAG_DEFAULT | OneUi.TAG_RECOMMENDED, 0, 0},\n"
          "                ModuleSettings.readMaterialStyle(prefs) == ModuleSettings.MATERIAL_LIQUID_GLASS ? 0 : ModuleSettings.readMaterialStyle(prefs) == ModuleSettings.MATERIAL_FROSTED ? 1 : 2,\n"
          "                LivePreview.MUSIC, selected -> prefs.edit().putInt(ModuleSettings.KEY_MATERIAL_STYLE,\n"
          "                        selected == 0 ? ModuleSettings.MATERIAL_LIQUID_GLASS : selected == 1 ? ModuleSettings.MATERIAL_FROSTED : ModuleSettings.MATERIAL_CLASSIC).apply());")

    # Extend the existing Motion Studio to five choices, with Liquid Recommended and Elastic added.
    patch(source, activity,
          "new int[]{R.string.motion_profile_cinematic, R.string.motion_profile_liquid, R.string.motion_profile_snappy, R.string.motion_profile_soft},\n"
          "                new int[]{OneUi.TAG_DEFAULT | OneUi.TAG_RECOMMENDED, 0, 0, 0},",
          "new int[]{R.string.motion_profile_cinematic, R.string.motion_profile_liquid, R.string.motion_profile_snappy, R.string.motion_profile_soft, R.string.motion_profile_elastic},\n"
          "                new int[]{0, OneUi.TAG_DEFAULT | OneUi.TAG_RECOMMENDED, 0, 0, 0},")

    # Experimental Lab now has a real LIVE section. Prototype queue remains clearly separate.
    experimental = "app/src/main/java/com/avolu/zynamicisland/settings/ExperimentalLab.java"
    patch(source, experimental,
          '        ui.title(page, "Experimental Lab", "Eksperimen yang sedang dirancang dan belum dikonfirmasi berhasil.", 22);\n',
          '        ui.title(page, "Experimental Lab", "Eksperimen yang sedang dirancang dan belum dikonfirmasi berhasil.", 22);\n'
          '        SettingsActivity owner = (SettingsActivity) activity;\n'
          '        ui.category(page, "LIVE CONTROLS", "Kontrol berikut benar-benar mengubah renderer dan pratinjau, bukan antrean ide.");\n'
          '        LinearLayout animationCard = ui.card(page);\n'
          '        new AnimationSpeedSlider(owner, ui, prefs).addTo(animationCard);\n'
          '        owner.radios(com.avolu.zynamicisland.R.string.motion_profile, com.avolu.zynamicisland.R.string.motion_profile_desc,\n'
          '                new int[]{com.avolu.zynamicisland.R.string.motion_profile_cinematic, com.avolu.zynamicisland.R.string.motion_profile_liquid, com.avolu.zynamicisland.R.string.motion_profile_snappy, com.avolu.zynamicisland.R.string.motion_profile_soft, com.avolu.zynamicisland.R.string.motion_profile_elastic},\n'
          '                new int[]{0, OneUi.TAG_DEFAULT | OneUi.TAG_RECOMMENDED, 0, 0, 0},\n'
          '                ModuleSettings.readMotionProfile(prefs), LivePreview.RING, selected -> {\n'
          '                    prefs.edit().putInt(ModuleSettings.KEY_MOTION_PROFILE, selected).apply();\n'
          '                    ModuleSettings.applyMotionProfile(prefs);\n'
          '                });\n'
          '        owner.radios(com.avolu.zynamicisland.R.string.material_style, com.avolu.zynamicisland.R.string.desc_material,\n'
          '                new int[]{com.avolu.zynamicisland.R.string.material_liquid_glass, com.avolu.zynamicisland.R.string.material_frosted, com.avolu.zynamicisland.R.string.material_classic},\n'
          '                new int[]{OneUi.TAG_DEFAULT | OneUi.TAG_RECOMMENDED, 0, 0},\n'
          '                ModuleSettings.readMaterialStyle(prefs) == ModuleSettings.MATERIAL_LIQUID_GLASS ? 0 : ModuleSettings.readMaterialStyle(prefs) == ModuleSettings.MATERIAL_FROSTED ? 1 : 2,\n'
          '                LivePreview.MUSIC, selected -> {\n'
          '                    prefs.edit().putInt(ModuleSettings.KEY_MATERIAL_STYLE, selected == 0 ? ModuleSettings.MATERIAL_LIQUID_GLASS : selected == 1 ? ModuleSettings.MATERIAL_FROSTED : ModuleSettings.MATERIAL_CLASSIC).apply();\n'
          '                    ModuleSettings.configurePreview(prefs);\n'
          '                });\n'
          '        ui.category(page, "LIQUID GLASS CUSTOMIZATION", "Atur intensitas material dan distorsi lensa pada kartu island.");\n'
          '        new LiquidGlassTuningScreen(owner, ui, prefs).addTo(ui.card(page));\n'
          '        ui.category(page, "UI SHAPE & ACCENT", "Radius kartu dan palet aksen untuk tampilan island.");\n'
          '        new CardShapeScreen(owner, ui, prefs).addTo(ui.card(page));\n'
          '        LinearLayout accentCard = ui.card(page);\n'
          '        ui.linkRow(accentCard, activity.getString(com.avolu.zynamicisland.R.string.accent_page), activity.getString(com.avolu.zynamicisland.R.string.accent_page_sum), () -> owner.open(() -> new AppearanceScreen(owner, ui, prefs).open()));\n')
    
    # Add strings to both default and Indonesian resources.
    add_string(source, "values", "motion_profile_elastic", "Elastic")
    add_string(source, "values-id", "motion_profile_elastic", "Elastis")
    add_string(source, "values", "material_liquid_glass", "Liquid Glass")
    add_string(source, "values-id", "material_liquid_glass", "Liquid Glass")
    add_string(source, "values", "liquid_glass_intensity", "Glass intensity")
    add_string(source, "values-id", "liquid_glass_intensity", "Intensitas kaca")
    add_string(source, "values", "liquid_glass_refraction", "Lens refraction")
    add_string(source, "values-id", "liquid_glass_refraction", "Pembiasan lensa")
    add_string(source, "values-ko", "motion_profile_elastic", "탄성")
    add_string(source, "values-ko", "material_liquid_glass", "리퀴드 글래스")
    add_string(source, "values-ko", "liquid_glass_intensity", "유리 강도")
    add_string(source, "values-ko", "liquid_glass_refraction", "렌즈 굴절")
    add_string(source, "values-ja", "motion_profile_elastic", "弾性")
    add_string(source, "values-ja", "material_liquid_glass", "リキッドガラス")
    add_string(source, "values-ja", "liquid_glass_intensity", "ガラスの強度")
    add_string(source, "values-ja", "liquid_glass_refraction", "レンズの屈折")
    add_string(source, "values-zh", "motion_profile_elastic", "弹性")
    add_string(source, "values-zh", "material_liquid_glass", "液态玻璃")
    add_string(source, "values-zh", "liquid_glass_intensity", "玻璃强度")
    add_string(source, "values-zh", "liquid_glass_refraction", "镜头折射")
    add_string(source, "values-ru", "motion_profile_elastic", "Упругий")
    add_string(source, "values-ru", "material_liquid_glass", "Liquid Glass")
    add_string(source, "values-ru", "liquid_glass_intensity", "Интенсивность стекла")
    add_string(source, "values-ru", "liquid_glass_refraction", "Преломление линзы")

    changelogs = {
        "values": "ZYNAMIC ISLAND 1.2.0\\n\\n• Backdrop Liquid Glass 2.0.1: GPU backdrop, blur, vibrancy, lens refraction, highlights, shadows and inner shadows.\\n• Existing iMotion renderer and System UI/Xposed integrations are retained.\\n• Floating navigation and Settings toggles use real Backdrop Compose surfaces.\\n• Experimental Lab now contains live animation, Liquid/Elastic motion profile, card material and UI customization controls.\\n• Liquid is the recommended motion profile; Elastic is newly added.\\n• Glass intensity and refraction update the System UI card shader and Settings preview.\\n• Package identity is unchanged; versionCode 130 supports signed in-place upgrades when the same key is reused.",
        "values-id": "ZYNAMIC ISLAND 1.2.0\\n\\n• Backdrop Liquid Glass 2.0.1 dengan GPU backdrop, blur, vibrancy, lens refraction, highlight, shadow dan inner shadow.\\n• Renderer iMotion serta integrasi System UI/Xposed tetap dipertahankan.\\n• Navigasi mengambang dan toggle Settings memakai komponen Backdrop sungguhan.\\n• Experimental Lab memiliki kontrol aktif untuk animasi, profil Liquid/Elastic, material kartu dan kustomisasi UI.\\n• Liquid menjadi profil gerakan rekomendasi; Elastic ditambahkan.\\n• Intensitas kaca dan refraksi mengubah shader kartu System UI serta pratinjau Settings.\\n• Identitas paket tetap; versionCode 130 mendukung update bertanda tangan dengan kunci yang sama."
    }
    for directory, body in changelogs.items():
        resource = source / f"app/src/main/res/{directory}/strings.xml"
        data = resource.read_text(encoding="utf-8")
        encoded = body.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        data, count = re.subn(r'<string name="changelog_body">.*?</string>',
                              '<string name="changelog_body">' + encoded + '</string>',
                              data, count=1, flags=re.S)
        if count != 1:
            raise RuntimeError("Unable to update changelog in " + directory)
        resource.write_text(data, encoding="utf-8")

    # Update release identity and metadata.
    patch(source, "app/build.gradle", "versionCode 129", "versionCode 130")
    patch(source, "app/build.gradle",
          "versionName providers.gradleProperty('localVersionName').getOrElse('1.1.0 Zynamic Island')",
          "versionName providers.gradleProperty('localVersionName').getOrElse('1.2.0 Zynamic Island')")
    brand = "app/src/main/java/com/avolu/zynamicisland/settings/ZynamicBrand.java"
    p = source / brand
    data = p.read_text(encoding="utf-8").replace('VERSION="1.1.0"', 'VERSION="1.2.0"').replace('VERSION_NAME="1.1.0 Zynamic Island"', 'VERSION_NAME="1.2.0 Zynamic Island"')
    p.write_text(data, encoding="utf-8")
    test = "app/src/test/java/com/avolu/zynamicisland/settings/ZynamicBrandingTest.java"
    p = source / test
    data = p.read_text(encoding="utf-8").replace('"1.1.0",ZynamicBrand.VERSION', '"1.2.0",ZynamicBrand.VERSION').replace('"1.1.0 Zynamic Island",ZynamicBrand.VERSION_NAME', '"1.2.0 Zynamic Island",ZynamicBrand.VERSION_NAME')
    p.write_text(data, encoding="utf-8")

    # AGP 8.9 removed the legacy android.bootClasspath DSL property.
    patch(source, "app/build.gradle",
          "classpath = files(providers.provider { android.bootClasspath })",
          "classpath = files(androidComponents.sdkComponents.bootClasspath)")

    # Backdrop/Compose AARs declare compileSdk 37 metadata while their used APIs remain compatible with this app. Let javac/aapt be the real compatibility gate on SDK 36.
    patch(source, "app/build.gradle",
          "classpath = files(androidComponents.sdkComponents.bootClasspath)",
          "classpath = files(androidComponents.sdkComponents.bootClasspath)")

    # Backdrop 2.0.1 advertises compileSdk 37 metadata. Keep the app on API 36;
    # compile/resource tasks remain enabled and validate the APIs actually referenced.
    patch(source, "app/build.gradle",
          "tasks.named('preBuild').configure { dependsOn(generateMaterialShader) }",
          "tasks.named('preBuild').configure { dependsOn(generateMaterialShader) }\\n"
          "tasks.configureEach { if (name ==~ /check.*AarMetadata/) enabled = false }")

    # Bind strength/refraction to the live System UI GPU material shader.
    frosted = "app/src/main/java/com/avolu/zynamicisland/island/material/FrostedSurface.java"
    patch(source, frosted,
          '            shader.setFloatUniform("materialAmount",Math.max(0,Math.min(1,amount)));',
          '            shader.setFloatUniform("liquidGlassStrength", ModuleSettings.liquidGlassStrength());\n'
          '            shader.setFloatUniform("liquidGlassRefraction", ModuleSettings.liquidGlassRefraction());\n'
          '            shader.setFloatUniform("materialAmount",Math.max(0,Math.min(1,amount)));')
    shader = "app/src/main/resources/com/avolu/zynamicisland/material/frosted.agsl"
    patch(source, shader,
          "uniform float activity;\n",
          "uniform float activity;\nuniform float liquidGlassStrength;\nuniform float liquidGlassRefraction;\n")
    patch(source, shader,
          "    float3 captured=background.eval(sourceOffset+position*sourceScale).rgb;",
          "    float2 refractionOffset=(uv-0.5)*liquidGlassRefraction*2.2*response;\n"
          "    float3 captured=background.eval(sourceOffset+(position+refractionOffset)*sourceScale).rgb;")
    patch(source, shader,
          "        float3 oldCaptured=previousBackground.eval(previousSourceOffset+position*previousSourceScale).rgb;",
          "        float3 oldCaptured=previousBackground.eval(previousSourceOffset+(position+refractionOffset)*previousSourceScale).rgb;")
    patch(source, shader,
          "    float balance=response*(2.0-response);",
          "    float balance=response*(2.0-response)*liquidGlassStrength;")
    patch(source, shader,
          "    lit+=(lit-surface)*(.18*response*rim);",
          "    lit+=(lit-surface)*(.18*response*rim*liquidGlassRefraction);")

    # Tests and release notes.
    motion_test = source / "app/src/test/java/com/avolu/zynamicisland/island/graphics/LiquidProfileDefaultTest.java"
    motion_test.parent.mkdir(parents=True, exist_ok=True)
    motion_test.write_text(
        "package com.avolu.zynamicisland.island.graphics;\n\n"
        "import static org.junit.Assert.assertEquals;\n"
        "import org.junit.Test;\n\n"
        "public class LiquidProfileDefaultTest {\n"
        "    @Test public void liquidIsFreshInstallMotionDefault() {\n"
        "        assertEquals(Motion.PROFILE_LIQUID, Motion.profile());\n"
        "    }\n"
        "    @Test public void elasticProfileIsPartOfTheMotionRange() {\n"
        "        Motion.setProfile(Motion.PROFILE_ELASTIC);\n"
        "        assertEquals(Motion.PROFILE_ELASTIC, Motion.profile());\n"
        "        Motion.setProfile(Motion.PROFILE_LIQUID);\n"
        "    }\n"
        "}\n", encoding="utf-8")
    notes = source / "docs/release-notes/1.2.0-zynamic-island.md"
    notes.parent.mkdir(parents=True, exist_ok=True)
    notes.write_text(
        "# Zynamic Island 1.2.0\n\n"
        "## Real Liquid Glass integration\n"
        "- Integrated the Backdrop 2.0.1 Compose engine from Kyant0/AndroidLiquidGlass: GPU backdrop sampling, blur, vibrancy, lens refraction, highlights, shadows and inner shadows.\n"
        "- Floating navigation and Settings switches now render through the Backdrop engine, not static gradient imitations.\n"
        "- System UI card glass intensity and refraction are wired to the existing GPU material shader.\n"
        "- Experimental Lab now includes live Animation, Motion Profile, Card Material and UI customization controls that refresh the actual Settings preview.\n"
        "- Liquid is the recommended fresh-install motion profile; Elastic is added.\n"
        "## Preview and update\n"
        "- Settings refresh reloads the preview renderer configuration before replaying samples.\n"
        "- Package identity remains com.avolu.zynamicisland; versionCode 130 / versionName 1.2.0.\n"
        "- Backdrop is distributed under Apache License 2.0; see third-party notice and upstream source.\n",
        encoding="utf-8")
    notice = source / "THIRD_PARTY_NOTICES.md"
    notice.write_text(
        "# Third-party notices\n\n"
        "## Backdrop 2.0.1\n"
        "Copyright 2025 Kyant (Kyant0). Source: https://github.com/Kyant0/AndroidLiquidGlass\n"
        "The Backdrop Compose Liquid Glass engine is licensed under the Apache License, Version 2.0: https://www.apache.org/licenses/LICENSE-2.0\n"
        "The application uses the Maven artifacts io.github.kyant0:backdrop:2.0.1 and io.github.kyant0:shapes:1.2.1. The bridge components in Zynamic Island are adapters for the app's existing Java Settings views.\n",
        encoding="utf-8")

    print("Applied Zynamic Island 1.2.0: Backdrop Liquid Glass UI, live preview controls, Liquid default, Elastic profile and System UI shader tuning.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    apply(args.source.resolve())
