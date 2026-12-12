#!/usr/bin/env python3
"""Copy the original AndroidLiquidGlass 2.0.1 catalog components into Zynamic Island."""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sys

COMPONENTS = (
    "LiquidBottomTabs.kt",
    "LiquidBottomTab.kt",
    "LiquidToggle.kt",
    "LiquidSlider.kt",
    "LiquidButton.kt",
)
UTILITIES = ("DampedDragAnimation.kt", "InteractiveHighlight.kt", "DragGestureInspector.kt")

# The catalog's KMP expect/actual frame clock is adapted to Android's Compose frame clock.
# The catalog components above remain copied verbatim.
ANDROID_FRAME_CLOCK = r"""package com.kyant.backdrop.catalog.utils

import androidx.compose.runtime.withFrameNanos

suspend fun awaitFrame() {
    withFrameNanos { }
}
"""

BRIDGE = r'''package com.avolu.zynamicisland.settings

import android.app.Activity
import android.content.Context
import android.content.ContextWrapper
import android.widget.FrameLayout
import androidx.compose.foundation.Image
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.text.BasicText
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.ComposeView
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.kyant.backdrop.backdrops.LayerBackdrop
import com.kyant.backdrop.backdrops.layerBackdrop
import com.kyant.backdrop.backdrops.rememberLayerBackdrop
import com.kyant.backdrop.catalog.components.LiquidBottomTab
import com.kyant.backdrop.catalog.components.LiquidBottomTabs
import com.kyant.backdrop.catalog.components.LiquidSlider
import com.kyant.backdrop.catalog.components.LiquidToggle

fun interface LiquidGlassToggleListener {
    fun onToggle(checked: Boolean)
}

fun interface LiquidGlassNavigationListener {
    fun onSelect(index: Int)
}

fun interface LiquidGlassSliderListener {
    fun onValueChanged(value: Float)
}

private fun Context.findActivity(): Activity? {
    var current: Context = this
    while (current is ContextWrapper) {
        if (current is Activity) return current
        current = current.baseContext
    }
    return current as? Activity
}

/** Backdrop source is sampled from the actual Android view tree below each host. */
@androidx.compose.runtime.Composable
private fun BackdropSource(image: ImageBitmap?, backdrop: LayerBackdrop) {
    if (image != null) {
        Image(
            bitmap = image,
            contentDescription = null,
            modifier = Modifier.fillMaxSize().layerBackdrop(backdrop),
            contentScale = ContentScale.FillBounds
        )
    } else {
        Box(Modifier.fillMaxSize().layerBackdrop(backdrop))
    }
}

class LiquidGlassToggleHost(
    context: Context,
    initialChecked: Boolean,
    private val listener: LiquidGlassToggleListener
) : FrameLayout(context) {
    private val checked = mutableStateOf(initialChecked)
    private val sourceImage = mutableStateOf<ImageBitmap?>(null)
    private val compose = ComposeView(context)

    private val captureTask = object : Runnable {
        override fun run() {
            val activity = context.findActivity()
            if (activity != null && width > 0 && height > 0) {
                LiquidGlassBackdropCapture.capture(activity, this@LiquidGlassToggleHost)
                    ?.asImageBitmap()?.let { sourceImage.value = it }
            }
            if (isAttachedToWindow) postDelayed(this, 240L)
        }
    }

    init {
        setBackgroundColor(android.graphics.Color.TRANSPARENT)
        compose.setContent {
            val backdrop = rememberLayerBackdrop()
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                BackdropSource(sourceImage.value, backdrop)
                LiquidToggle(
                    selected = { checked.value },
                    onSelect = { next ->
                        checked.value = next
                        listener.onToggle(next)
                    },
                    backdrop = backdrop,
                    modifier = Modifier.size(68.dp, 44.dp)
                )
            }
        }
        addView(compose, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
    }

    fun setChecked(value: Boolean) {
        checked.value = value
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        LiquidGlassBackdropCapture.register(this)
        removeCallbacks(captureTask)
        post(captureTask)
    }

    override fun onDetachedFromWindow() {
        removeCallbacks(captureTask)
        LiquidGlassBackdropCapture.unregister(this)
        super.onDetachedFromWindow()
    }
}

class LiquidGlassSliderHost(
    context: Context,
    initialValue: Float,
    private val listener: LiquidGlassSliderListener
) : FrameLayout(context) {
    private val value = mutableFloatStateOf(initialValue.coerceIn(0f, 100f))
    private val sourceImage = mutableStateOf<ImageBitmap?>(null)
    private val compose = ComposeView(context)

    private val captureTask = object : Runnable {
        override fun run() {
            val activity = context.findActivity()
            if (activity != null && width > 0 && height > 0) {
                LiquidGlassBackdropCapture.capture(activity, this@LiquidGlassSliderHost)
                    ?.asImageBitmap()?.let { sourceImage.value = it }
            }
            if (isAttachedToWindow) postDelayed(this, 240L)
        }
    }

    init {
        setBackgroundColor(android.graphics.Color.TRANSPARENT)
        compose.setContent {
            val backdrop = rememberLayerBackdrop()
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                BackdropSource(sourceImage.value, backdrop)
                LiquidSlider(
                    value = { value.floatValue },
                    onValueChange = { next ->
                        value.floatValue = next.coerceIn(0f, 100f)
                        listener.onValueChanged(value.floatValue)
                    },
                    valueRange = 0f..100f,
                    visibilityThreshold = 0.1f,
                    backdrop = backdrop,
                    modifier = Modifier.fillMaxSize().padding(horizontal = 12.dp)
                )
            }
        }
        addView(compose, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        LiquidGlassBackdropCapture.register(this)
        removeCallbacks(captureTask)
        post(captureTask)
    }

    override fun onDetachedFromWindow() {
        removeCallbacks(captureTask)
        LiquidGlassBackdropCapture.unregister(this)
        super.onDetachedFromWindow()
    }
}

class LiquidGlassNavigationHost(
    context: Context,
    initialIndex: Int,
    private val listener: LiquidGlassNavigationListener
) : FrameLayout(context) {
    private val selected = mutableIntStateOf(initialIndex.coerceIn(0, 4))
    private val sourceImage = mutableStateOf<ImageBitmap?>(null)
    private val compose = ComposeView(context)

    private val captureTask = object : Runnable {
        override fun run() {
            val activity = context.findActivity()
            if (activity != null && width > 0 && height > 0) {
                LiquidGlassBackdropCapture.capture(activity, this@LiquidGlassNavigationHost)
                    ?.asImageBitmap()?.let { sourceImage.value = it }
            }
            if (isAttachedToWindow) postDelayed(this, 240L)
        }
    }

    init {
        setBackgroundColor(android.graphics.Color.TRANSPARENT)
        compose.setContent {
            val backdrop = rememberLayerBackdrop()
            val dark = isSystemInDarkTheme()
            val textColor = if (dark) Color.White else Color(0xFF101114)
            val labels = listOf("Home", "Island", "Tweaks", "Lab", "Tools")
            val glyphs = listOf("⌂", "◉", "☷", "✧", "⚙")

            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                BackdropSource(sourceImage.value, backdrop)
                LiquidBottomTabs(
                    selectedTabIndex = { selected.intValue },
                    onTabSelected = { next ->
                        selected.intValue = next
                        listener.onSelect(next)
                    },
                    backdrop = backdrop,
                    tabsCount = 5,
                    modifier = Modifier.fillMaxSize().padding(horizontal = 3.dp, vertical = 1.dp)
                ) {
                    repeat(5) { index ->
                        LiquidBottomTab(
                            onClick = {
                                selected.intValue = index
                                listener.onSelect(index)
                            }
                        ) {
                            BasicText(glyphs[index], style = TextStyle(color = textColor, fontSize = 19.sp))
                            BasicText(labels[index], style = TextStyle(color = textColor, fontSize = 10.sp))
                        }
                    }
                }
            }
        }
        addView(compose, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.MATCH_PARENT))
    }

    fun setSelected(index: Int) {
        selected.intValue = index.coerceIn(0, 4)
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        LiquidGlassBackdropCapture.register(this)
        removeCallbacks(captureTask)
        post(captureTask)
    }

    override fun onDetachedFromWindow() {
        removeCallbacks(captureTask)
        LiquidGlassBackdropCapture.unregister(this)
        super.onDetachedFromWindow()
    }
}
'''
CAPTURE_JAVA = r'''package com.avolu.zynamicisland.settings;

import android.app.Activity;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Rect;
import android.os.SystemClock;
import android.view.View;
import java.util.ArrayList;
import java.util.Map;
import java.util.WeakHashMap;

/** Captures the real view tree below Liquid Glass, with a small shared and downsampled cache. */
public final class LiquidGlassBackdropCapture {
    private static final Map<View, Boolean> HOSTS = new WeakHashMap<>();
    private static Bitmap cachedFrame;
    private static long cachedAt;
    private static float cachedScale;
    private static int cachedWidth;
    private static int cachedHeight;
    private static int cachedOriginX;
    private static int cachedOriginY;
    private static final int MAX_EDGE = 1024;
    private static final long CACHE_MS = 220L;

    private LiquidGlassBackdropCapture() { }

    public static synchronized void register(View host) {
        HOSTS.put(host, Boolean.TRUE);
        cachedAt = 0L;
    }

    public static synchronized void unregister(View host) {
        HOSTS.remove(host);
        cachedAt = 0L;
        if (HOSTS.isEmpty() && cachedFrame != null && !cachedFrame.isRecycled()) {
            cachedFrame.recycle();
            cachedFrame = null;
        }
    }

    public static synchronized Bitmap capture(Activity activity, View target) {
        if (activity == null || target == null || activity.isFinishing() || activity.isDestroyed()
                || activity.getWindow() == null || !target.isAttachedToWindow()) return null;
        View decor = activity.getWindow().getDecorView();
        if (decor == null || decor.getWindowVisibility() != View.VISIBLE) return null;
        Rect targetRect = new Rect();
        if (!target.getGlobalVisibleRect(targetRect) || targetRect.isEmpty()) return null;

        int[] origin = new int[2];
        decor.getLocationOnScreen(origin);
        int width = decor.getWidth();
        int height = decor.getHeight();
        if (width <= 0 || height <= 0) return null;

        long now = SystemClock.elapsedRealtime();
        if (cachedFrame == null || cachedFrame.isRecycled() || now - cachedAt > CACHE_MS ||
                cachedWidth != width || cachedHeight != height ||
                cachedOriginX != origin[0] || cachedOriginY != origin[1]) {
            captureDecor(decor, width, height, origin[0], origin[1]);
            cachedAt = now;
        }
        if (cachedFrame == null) return null;

        int left = Math.round((targetRect.left - cachedOriginX) * cachedScale);
        int top = Math.round((targetRect.top - cachedOriginY) * cachedScale);
        int right = Math.round((targetRect.right - cachedOriginX) * cachedScale);
        int bottom = Math.round((targetRect.bottom - cachedOriginY) * cachedScale);
        left = Math.max(0, Math.min(cachedFrame.getWidth() - 1, left));
        top = Math.max(0, Math.min(cachedFrame.getHeight() - 1, top));
        right = Math.max(left + 1, Math.min(cachedFrame.getWidth(), right));
        bottom = Math.max(top + 1, Math.min(cachedFrame.getHeight(), bottom));

        try {
            return Bitmap.createBitmap(cachedFrame, left, top, right - left, bottom - top);
        } catch (RuntimeException | OutOfMemoryError ignored) {
            return null;
        }
    }

    private static void captureDecor(View decor, int width, int height, int originX, int originY) {
        ArrayList<View> hidden = new ArrayList<>();
        for (View host : new ArrayList<>(HOSTS.keySet())) {
            if (host != null && host.getVisibility() == View.VISIBLE) {
                host.setVisibility(View.INVISIBLE);
                hidden.add(host);
            }
        }

        float scale = Math.min(1f, MAX_EDGE / (float) Math.max(width, height));
        Bitmap frame = null;
        try {
            frame = Bitmap.createBitmap(
                    Math.max(1, Math.round(width * scale)),
                    Math.max(1, Math.round(height * scale)),
                    Bitmap.Config.ARGB_8888);
            Canvas canvas = new Canvas(frame);
            canvas.scale(scale, scale);
            decor.draw(canvas);
        } catch (RuntimeException | OutOfMemoryError ignored) {
            if (frame != null && !frame.isRecycled()) frame.recycle();
            frame = null;
        } finally {
            for (View host : hidden) {
                if (host.getParent() != null) host.setVisibility(View.VISIBLE);
            }
        }

        if (cachedFrame != null && cachedFrame != frame && !cachedFrame.isRecycled()) cachedFrame.recycle();
        cachedFrame = frame;
        cachedScale = scale;
        cachedWidth = width;
        cachedHeight = height;
        cachedOriginX = originX;
        cachedOriginY = originY;
    }
}
'''
TUNING_JAVA = r'''package com.avolu.zynamicisland.settings;

import android.content.SharedPreferences;
import android.widget.LinearLayout;
import android.widget.TextView;

/** Uses the original Backdrop catalog LiquidSlider for live material calibration. */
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

        int initial = Math.max(0, Math.min(100, prefs.getInt(key, fallback)));
        TextView label = ui.text(title + "  ·  " + initial + "%", 15, ui.textColor);
        row.addView(label);

        LiquidGlassSliderHost slider = new LiquidGlassSliderHost(activity, initial, amount -> {
            int progress = Math.max(0, Math.min(100, Math.round(amount)));
            label.setText(title + "  ·  " + progress + "%");
            prefs.edit().putInt(key, progress).apply();
            ModuleSettings.configurePreview(prefs);
            activity.refreshPreview(LivePreview.MUSIC);
        });
        row.addView(slider, new LinearLayout.LayoutParams(-1, ui.dp(52)));
        group.addView(row, new LinearLayout.LayoutParams(-1, -2));
    }
}
'''

def copy_original_lens_shader(vendor: Path, app: Path) -> None:
    source = vendor / "backdrop/src/commonMain/kotlin/com/kyant/backdrop/internal/Shaders.kt"
    if not source.is_file():
        raise RuntimeError("Original Backdrop shader source is missing: " + str(source))
    raw = source.read_text(encoding="utf-8")
    import re
    sdf_match = re.search(r'private const val RoundedRectSDF = """(.*?)"""', raw, re.S)
    lens_match = re.search(r'internal val RoundedRectRefractionWithDispersionShaderString = """(.*?)"""', raw, re.S)
    if sdf_match is None or lens_match is None:
        raise RuntimeError("Could not extract the original Backdrop rounded-rect dispersion shader")
    shader = lens_match.group(1).replace("$RoundedRectSDF", sdf_match.group(1))
    if "$RoundedRectSDF" in shader or "chromaticAberration" not in shader or "gradSdRoundedRect" not in shader:
        raise RuntimeError("Original Backdrop lens shader expansion is incomplete")
    target = app / "src/main/java/com/avolu/zynamicisland/island/material/BackdropLensShaderSource.kt"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        "package com.avolu.zynamicisland.island.material\\n\\n"
        "/** Original AndroidLiquidGlass 2.0.1 rounded-rectangle refraction and dispersion shader. */\\n"
        "internal object BackdropLensShaderSource {\\n"
        "    const val SOURCE: String = \"\"\"\\n" + shader + "\\n\"\"\"\\n"
        "}\\n",
        encoding="utf-8"
    )

def copy_original(vendor: Path, app: Path) -> None:
    component_source = vendor / "app/src/commonMain/kotlin/com/kyant/backdrop/catalog/components"
    utility_source = vendor / "app/src/commonMain/kotlin/com/kyant/backdrop/catalog/utils"
    component_target = app / "src/main/java/com/kyant/backdrop/catalog/components"
    utility_target = app / "src/main/java/com/kyant/backdrop/catalog/utils"
    component_target.mkdir(parents=True, exist_ok=True)
    utility_target.mkdir(parents=True, exist_ok=True)
    for name in COMPONENTS:
        src = component_source / name
        if not src.is_file():
            raise RuntimeError(f"AndroidLiquidGlass 2.0.1 component missing: {src}")
        shutil.copyfile(src, component_target / name)
    for name in UTILITIES:
        src = utility_source / name
        if not src.is_file():
            raise RuntimeError(f"AndroidLiquidGlass 2.0.1 helper missing: {src}")
        shutil.copyfile(src, utility_target / name)
    for name in COMPONENTS:
        if (component_target / name).read_bytes() != (component_source / name).read_bytes():
            raise RuntimeError(f"Component was altered during copy: {name}")
    for name in UTILITIES:
        if (utility_target / name).read_bytes() != (utility_source / name).read_bytes():
            raise RuntimeError(f"Helper was altered during copy: {name}")
    # DampedDragAnimation is the exact upstream file; its KMP expect function is supplied
    # by this Android-only frame-clock adapter because the host app is not a KMP project.
    (utility_target / "AndroidFrameClock.kt").write_text(ANDROID_FRAME_CLOCK, encoding="utf-8")

def append_notice(root: Path) -> None:
    notice = root / "THIRD_PARTY_NOTICES.md"
    current = notice.read_text(encoding="utf-8") if notice.is_file() else "# Third-party notices\n"
    section = (
        "\n## AndroidLiquidGlass 2.0.1 catalog components\n"
        "Copyright 2025 Kyant (Kyant0). LiquidBottomTabs, LiquidBottomTab, LiquidToggle, "
        "LiquidSlider, LiquidButton and their gesture/highlight helpers are copied verbatim "
        "from https://github.com/Kyant0/AndroidLiquidGlass, tag 2.0.1.\n"
        "Licensed under the Apache License, Version 2.0. The Backdrop renderer is provided "
        "by io.github.kyant0:backdrop:2.0.1.\n"
    )
    if "## AndroidLiquidGlass 2.0.1 catalog components" not in current:
        notice.write_text(current.rstrip() + "\n" + section, encoding="utf-8")

def apply(root: Path, vendor: Path) -> None:
    if not (root / "app/build.gradle").is_file():
        raise RuntimeError("The first argument must be the patched Zynamic upstream project.")
    if not (vendor / "backdrop/src/commonMain/kotlin/com/kyant/backdrop/Backdrop.kt").is_file():
        raise RuntimeError("The second argument must be the AndroidLiquidGlass 2.0.1 checkout.")
    if not (vendor / "backdrop/src/commonMain/kotlin/com/kyant/backdrop/internal/Shaders.kt").is_file():
        raise RuntimeError("The AndroidLiquidGlass 2.0.1 original shader source is missing.")
    app = root / "app"
    copy_original(vendor, app)
    copy_original_lens_shader(vendor, app)

    settings = app / "src/main/java/com/avolu/zynamicisland/settings"
    settings.mkdir(parents=True, exist_ok=True)
    (settings / "LiquidGlassComposeBridge.kt").write_text(BRIDGE, encoding="utf-8")
    (settings / "LiquidGlassBackdropCapture.java").write_text(CAPTURE_JAVA, encoding="utf-8")
    (settings / "LiquidGlassTuningScreen.java").write_text(TUNING_JAVA, encoding="utf-8")
    append_notice(root)

    bridge = (settings / "LiquidGlassComposeBridge.kt").read_text(encoding="utf-8")
    for token in ("LiquidBottomTabs(", "LiquidBottomTab(", "LiquidToggle(", "LiquidSlider(", "layerBackdrop(", "LiquidGlassBackdropCapture.capture("):
        if token not in bridge:
            raise RuntimeError("Original Backdrop component integration missing: " + token)
    for forbidden in ("Brush.linearGradient", "drawCircle(", "LiquidNavigation(", "LiquidSwitch("):
        if forbidden in bridge:
            raise RuntimeError("Handmade glass replacement remains: " + forbidden)

    print("Copied original AndroidLiquidGlass 2.0.1 catalog components byte-for-byte.")
    print("Connected original LiquidBottomTabs, LiquidToggle and LiquidSlider to live Settings captures.")

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("liquidglass_source", type=Path)
    args = parser.parse_args()
    try:
        apply(args.source.resolve(), args.liquidglass_source.resolve())
    except (OSError, RuntimeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
