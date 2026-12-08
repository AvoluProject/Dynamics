#!/usr/bin/env python3
"""Apply the 1.1.0 floating navigation and Experimental Lab UI to the standalone source tree."""
from __future__ import annotations
import re
from pathlib import Path
import xml.etree.ElementTree as ET

PACKAGE = "com.avolu.zynamicisland"
JAVA = "app/src/main/java/com/avolu/zynamicisland/settings"

def replace_once(path: Path, old: str, new: str) -> None:
    if not path.is_file():
        raise RuntimeError(f"Missing file: {path}")
    data = path.read_text(encoding="utf-8")
    count = data.count(old)
    if count != 1:
        raise RuntimeError(f"Patch guard failed for {path}: expected exactly one match, found {count}")
    path.write_text(data.replace(old, new, 1), encoding="utf-8")

def apply(source: Path) -> None:
    gradle = source / "app/build.gradle"
    replace_once(gradle, "versionCode 128", "versionCode 129")
    replace_once(gradle,
        "versionName providers.gradleProperty('localVersionName').getOrElse('1.0.0 Zynamic Island')",
        "versionName providers.gradleProperty('localVersionName').getOrElse('1.1.0 Zynamic Island')")

    brand = source / JAVA / "ZynamicBrand.java"
    replace_once(brand, 'VERSION="1.0.0"', 'VERSION="1.1.0"')
    replace_once(brand, 'VERSION_NAME="1.0.0 Zynamic Island"', 'VERSION_NAME="1.1.0 Zynamic Island"')
    test = source / "app/src/test/java/com/avolu/zynamicisland/settings/ZynamicBrandingTest.java"
    replace_once(test, '"1.0.0",ZynamicBrand.VERSION', '"1.1.0",ZynamicBrand.VERSION')
    replace_once(test, '"1.0.0 Zynamic Island",ZynamicBrand.VERSION_NAME', '"1.1.0 Zynamic Island",ZynamicBrand.VERSION_NAME')

    floating_nav = r'''package com.avolu.zynamicisland.settings;

import android.content.Context;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.View;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.List;

/** A compact floating capsule navigation bar for the four top-level Settings destinations. */
final class FloatingPillNavigation extends FrameLayout {
    interface Listener { void onSelected(int index); }

    private static final String[] LABELS = {"Beranda", "Island", "Lab", "Setelan"};
    private static final String[] GLYPHS = {"⌂", "◉", "✧", "⚙"};
    private final OneUi ui;
    private final List<LinearLayout> tabs = new ArrayList<>();
    private final List<TextView> icons = new ArrayList<>();
    private final List<TextView> labels = new ArrayList<>();
    private int selected = -1;

    FloatingPillNavigation(Context context, OneUi ui, int initial, Listener listener) {
        super(context);
        this.ui = ui;
        setClipChildren(false);
        setClipToPadding(false);
        GradientDrawable capsule = new GradientDrawable();
        capsule.setColor(ui.dark ? 0xF21A1B20 : 0xF8FFFFFF);
        capsule.setCornerRadius(ui.dp(34));
        capsule.setStroke(Math.max(1, ui.dp(1)), ui.dark ? 0x443D4350 : 0x55FFFFFF);
        setBackground(capsule);
        setElevation(ui.dp(18));
        setPadding(ui.dp(7), ui.dp(6), ui.dp(7), ui.dp(6));

        LinearLayout row = new LinearLayout(context);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER);
        addView(row, new FrameLayout.LayoutParams(-1, -1));

        for (int i = 0; i < LABELS.length; i++) {
            final int index = i;
            LinearLayout tab = new LinearLayout(context);
            tab.setGravity(Gravity.CENTER);
            tab.setOrientation(LinearLayout.HORIZONTAL);
            tab.setPadding(ui.dp(5), 0, ui.dp(5), 0);
            TextView icon = ui.text(GLYPHS[i], 20, ui.textColor);
            icon.setGravity(Gravity.CENTER);
            TextView label = ui.text(LABELS[i], 10, ui.textColor);
            label.setGravity(Gravity.CENTER);
            label.setSingleLine(true);
            label.setVisibility(View.GONE);
            tab.addView(icon, new LinearLayout.LayoutParams(-2, -1));
            LinearLayout.LayoutParams labelParams = new LinearLayout.LayoutParams(-2, -1);
            labelParams.leftMargin = ui.dp(4);
            tab.addView(label, labelParams);
            tab.setFocusable(true);
            tab.setClickable(true);
            tab.setContentDescription(LABELS[i]);
            tab.setOnClickListener(v -> {
                v.performHapticFeedback(android.view.HapticFeedbackConstants.KEYBOARD_TAP);
                v.animate().cancel();
                v.setScaleX(.965f);
                v.setScaleY(.965f);
                v.animate().scaleX(1f).scaleY(1f).setDuration(150).start();
                listener.onSelected(index);
            });
            LinearLayout.LayoutParams tabParams = new LinearLayout.LayoutParams(0, -1, 1f);
            tabParams.leftMargin = ui.dp(2);
            tabParams.rightMargin = ui.dp(2);
            row.addView(tab, tabParams);
            tabs.add(tab);
            icons.add(icon);
            labels.add(label);
        }
        setSelected(initial, false);
    }

    void setSelected(int index) { setSelected(index, true); }

    private void setSelected(int index, boolean animate) {
        if (index < 0 || index >= tabs.size() || index == selected) return;
        selected = index;
        for (int i = 0; i < tabs.size(); i++) {
            boolean active = i == selected;
            LinearLayout tab = tabs.get(i);
            GradientDrawable shape = new GradientDrawable();
            shape.setCornerRadius(ui.dp(26));
            shape.setColor(active ? (ui.dark ? 0xFF303A50 : 0xFFE7EEFF) : 0x00000000);
            tab.setBackground(shape);
            labels.get(i).setVisibility(active ? View.VISIBLE : View.GONE);
            icons.get(i).setTextColor(active ? ui.accent : ui.muted);
            labels.get(i).setTextColor(active ? ui.accent : ui.muted);
            tab.setSelected(active);
            if (animate) {
                tab.animate().cancel();
                tab.setAlpha(.82f);
                tab.animate().alpha(1f).setDuration(180).start();
            } else {
                tab.setAlpha(1f);
            }
        }
    }
}
'''
    (source / JAVA / "FloatingPillNavigation.java").write_text(floating_nav, encoding="utf-8")

    experimental = r'''package com.avolu.zynamicisland.settings;

import android.app.Activity;
import android.content.SharedPreferences;
import android.widget.LinearLayout;
import android.widget.Switch;
import android.widget.TextView;

/**
 * Experimental queue only. These switches save ideas for later testing; they deliberately do not
 * enable System UI hooks or claim that an experiment is implemented.
 */
final class ExperimentalLab {
    private static final class Feature {
        final String key, title, summary;
        Feature(String key, String title, String summary) {
            this.key = "lab_queue_" + key;
            this.title = title;
            this.summary = summary;
        }
    }

    private static final String[] GROUP_NAMES = {
        "Visual & Liquid Glass", "Motion & Animation", "Touch & Interaction",
        "Live Activities", "System Hooks", "Layout & Adaptation"
    };

    private static final Feature[][] GROUPS = {
        {
            new Feature("glass_v2", "Liquid Glass 2.0", "Material blur bertingkat dengan fallback saat performa turun."),
            new Feature("depth_layers", "Depth Layer Cards", "Kedalaman kartu dan pemisahan lapisan pill secara dinamis."),
            new Feature("edge_glow", "Adaptive Edge Glow", "Glow tipis yang mengikuti warna konten aktif."),
            new Feature("app_accent", "Per-app Accent", "Aksen island mengikuti aplikasi sumber notifikasi."),
            new Feature("dynamic_palette", "Dynamic Palette Sampling", "Palet warna diperbarui saat artwork atau sumber berubah.")
        },
        {
            new Feature("fluid_spring", "Fluid Spring 2.0", "Kurva respons lebih lentur untuk ekspansi dan kolaps."),
            new Feature("shape_morph", "Morphing Shape Engine", "Bentuk pill berubah mengikuti jenis kartu secara bertahap."),
            new Feature("tap_bounce", "Micro Bounce", "Pantulan halus setelah ketuk dan pelepasan sentuhan."),
            new Feature("magnetic_dismiss", "Magnetic Dismiss", "Kartu tertarik ke tepi sebelum ditutup."),
            new Feature("card_handoff", "Seamless Card Handoff", "Perpindahan antaraktivitas tanpa jeda visual.")
        },
        {
            new Feature("double_tap", "Double-tap Shortcut", "Aksi cepat saat pill diketuk dua kali."),
            new Feature("long_press_menu", "Long-press Quick Menu", "Menu ringkas yang muncul melalui tekan lama."),
            new Feature("two_finger", "Two-finger Gesture", "Gestur dua jari untuk berpindah mode tampilan."),
            new Feature("drag_reposition", "Drag to Reposition", "Pemindahan posisi island dengan kontrol sentuhan."),
            new Feature("context_swipe", "Context-aware Swipe", "Arah usapan menyesuaikan jenis konten yang tampil.")
        },
        {
            new Feature("live_timer", "Live Timer Activity", "Timer ringkas yang tetap terlihat saat aplikasi berpindah."),
            new Feature("navigation_turn", "Navigation Turn Card", "Petunjuk belokan dan jarak dalam kartu kompak."),
            new Feature("delivery_progress", "Delivery Progress Card", "Tahapan progres pesanan dari notifikasi aplikasi."),
            new Feature("media_timeline", "Media Timeline", "Kontrol media dengan penanda posisi yang lebih detail."),
            new Feature("download_stack", "Download Stack", "Beberapa progres unduhan dalam satu kartu bertumpuk.")
        },
        {
            new Feature("quick_settings", "Quick Settings Bridge", "Jembatan aksi dari island ke panel Quick Settings."),
            new Feature("charging_eta", "Charging ETA", "Estimasi waktu pengisian berdasarkan data sistem yang tersedia."),
            new Feature("bluetooth_battery", "Bluetooth Battery Detail", "Informasi baterai perangkat Bluetooth yang didukung."),
            new Feature("audio_route", "Audio Route Switcher", "Pilihan perangkat keluaran audio dari kartu media."),
            new Feature("privacy_sessions", "Privacy Session Chips", "Ringkasan sesi kamera, mikrofon, dan lokasi dari indikator sistem.")
        },
        {
            new Feature("camera_mask", "Camera Cutout Mask", "Penyesuaian bentuk island untuk variasi kamera depan."),
            new Feature("foldable_layout", "Foldable Layout Profile", "Profil layout terpisah saat perangkat dilipat atau dibuka."),
            new Feature("landscape_mode", "Landscape Island", "Tata letak island khusus orientasi lanskap."),
            new Feature("one_hand", "One-hand Reach", "Posisi interaksi yang lebih mudah dijangkau satu tangan."),
            new Feature("adaptive_density", "Adaptive Density", "Skala kartu menyesuaikan ukuran layar dan kepadatan.")
        }
    };

    private ExperimentalLab() {}

    static int featureCount() {
        int count = 0;
        for (Feature[] group : GROUPS) count += group.length;
        return count;
    }

    private static int queuedCount(SharedPreferences prefs) {
        int count = 0;
        for (Feature[] group : GROUPS) for (Feature feature : group)
            if (prefs.getBoolean(feature.key, false)) count++;
        return count;
    }

    static void addTo(Activity activity, OneUi ui, LinearLayout page, SharedPreferences prefs) {
        ui.title(page, "Experimental Lab", "Eksperimen yang sedang dirancang dan belum dikonfirmasi berhasil.", 22);
        LinearLayout status = ui.card(page);
        status.setPadding(ui.dp(18), ui.dp(15), ui.dp(18), ui.dp(15));
        TextView badge = ui.text("PREVIEW QUEUE  •  " + featureCount() + " EXPERIMENTS", 11, ui.warn);
        badge.setTypeface(android.graphics.Typeface.create("sans-serif-medium", android.graphics.Typeface.NORMAL));
        status.addView(badge);
        TextView explanation = ui.text(
                "Semua opsi di sini hanya masuk antrean pengujian lokal. Belum ada yang mengubah renderer atau hook System UI. Statusnya akan dinaikkan setelah implementasi dan pengujian perangkat berhasil.",
                13, ui.muted);
        explanation.setPadding(0, ui.dp(7), 0, ui.dp(10));
        status.addView(explanation);
        TextView count = ui.text("Diantrekan: " + queuedCount(prefs) + " / " + featureCount(), 13, ui.textColor);
        status.addView(count);
        ui.actionRow(status, "Kosongkan antrean", "Hapus semua pilihan eksperimen yang disimpan secara lokal.", () -> {
            SharedPreferences.Editor editor = prefs.edit();
            for (Feature[] group : GROUPS) for (Feature feature : group) editor.remove(feature.key);
            editor.apply();
            count.setText("Diantrekan: 0 / " + featureCount());
        });

        for (int g = 0; g < GROUPS.length; g++) {
            Feature[] group = GROUPS[g];
            ui.category(page, GROUP_NAMES[g] + "  ·  " + group.length);
            LinearLayout card = ui.card(page);
            for (Feature feature : group) {
                Switch toggle = ui.switchRow(card, feature.title,
                        feature.summary + " Antrean uji saja, belum aktif di System UI.",
                        prefs.getBoolean(feature.key, false),
                        enabled -> {
                            prefs.edit().putBoolean(feature.key, enabled).apply();
                            count.setText("Diantrekan: " + queuedCount(prefs) + " / " + featureCount());
                        });
                toggle.setContentDescription("Masukkan " + feature.title + " ke antrean uji");
            }
        }
        ui.note(page, "Catatan: eksperimen hanya akan dipindahkan ke fitur aktif setelah hook, kontrol, dan fallback-nya lolos pengujian pada perangkat nyata.");
    }
}
'''
    (source / JAVA / "ExperimentalLab.java").write_text(experimental, encoding="utf-8")

    activity = source / JAVA / "SettingsActivity.java"
    data = activity.read_text(encoding="utf-8")
    data = data.replace("import android.view.View;\n", "import android.view.View;\nimport android.view.Gravity;\n")
    data = data.replace("import android.widget.LinearLayout;\n", "import android.widget.LinearLayout;\nimport android.widget.FrameLayout;\n")
    if "import android.view.Gravity;" not in data or "import android.widget.FrameLayout;" not in data:
        raise RuntimeError("Unable to add floating navigation imports")
    field_marker = "    private SharedPreferences prefs;\n"
    if data.count(field_marker) != 1:
        raise RuntimeError("SettingsActivity field insertion guard failed")
    data = data.replace(field_marker, field_marker + "    private FloatingPillNavigation floatingNav;\n    private int selectedTab;\n", 1)

    old_layout = '''        page.setPadding(ui.dp(14), 0, ui.dp(14), ui.dp(40));
        scroll.addView(page);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(ui.background);
        root.setFitsSystemWindows(true);
        previewFrame = new LinearLayout(this);
        previewFrame.setOrientation(LinearLayout.VERTICAL);
        previewFrame.setPadding(ui.dp(14), 0, ui.dp(14), ui.dp(8));
        previewFrame.setVisibility(View.GONE);
        previewHeader = new LinearLayout(this);
        previewHeader.setOrientation(LinearLayout.VERTICAL);
        previewFrame.addView(previewHeader, new LinearLayout.LayoutParams(-1, -2));
        root.addView(previewFrame, new LinearLayout.LayoutParams(-1, -2));
        root.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));
        setContentView(root);'''
    new_layout = '''        page.setPadding(ui.dp(14), 0, ui.dp(14), ui.dp(118));
        scroll.setClipToPadding(false);
        scroll.addView(page);
        LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setBackgroundColor(ui.background);
        content.setFitsSystemWindows(true);
        previewFrame = new LinearLayout(this);
        previewFrame.setOrientation(LinearLayout.VERTICAL);
        previewFrame.setPadding(ui.dp(14), 0, ui.dp(14), ui.dp(8));
        previewFrame.setVisibility(View.GONE);
        previewHeader = new LinearLayout(this);
        previewHeader.setOrientation(LinearLayout.VERTICAL);
        previewFrame.addView(previewHeader, new LinearLayout.LayoutParams(-1, -2));
        content.addView(previewFrame, new LinearLayout.LayoutParams(-1, -2));
        content.addView(scroll, new LinearLayout.LayoutParams(-1, 0, 1));
        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(ui.background);
        root.setFitsSystemWindows(true);
        root.addView(content, new FrameLayout.LayoutParams(-1, -1));
        selectedTab = savedInstanceState == null ? 0 : Math.max(0, Math.min(3, savedInstanceState.getInt("settings.selectedTab", 0)));
        floatingNav = new FloatingPillNavigation(this, ui, selectedTab, this::selectTab);
        FrameLayout.LayoutParams navParams = new FrameLayout.LayoutParams(-1, ui.dp(66), Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL);
        navParams.leftMargin = ui.dp(16);
        navParams.rightMargin = ui.dp(16);
        navParams.bottomMargin = ui.dp(12);
        root.addView(floatingNav, navParams);
        setContentView(root);'''
    if data.count(old_layout) != 1:
        raise RuntimeError(f"SettingsActivity layout patch guard failed: {data.count(old_layout)}")
    data = data.replace(old_layout, new_layout, 1)
    data = data.replace("        open(this::hub);\n", "        open(tabBuilder(selectedTab));\n", 1)
    save_marker = '        state.putString("settings.recommendation",recommendations.currentId());\n'
    if data.count(save_marker) != 1:
        raise RuntimeError("Saved-state insertion point not found")
    data = data.replace(save_marker, save_marker + '        state.putInt("settings.selectedTab",selectedTab);\n', 1)

    navigation_marker = "    void open(Runnable builder) {\n"
    nav_methods = '''    private Runnable tabBuilder(int tab) {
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

'''
    if data.count(navigation_marker) != 1:
        raise RuntimeError("Navigation methods insertion point not found")
    data = data.replace(navigation_marker, nav_methods + navigation_marker, 1)

    display_marker = "    private void displayPage() {\n"
    experimental_page = '''    private void experimentalPage() {
        showPreview();
        ExperimentalLab.addTo(this, ui, page, prefs);
    }

    private void settingsTab() {
        ui.title(page, "Pengaturan", "Semua kontrol modul dalam satu tempat.", 22);
        ui.searchEntry(page, search::launch);
        LinearLayout group = ui.card(page);
        ui.linkRow(group, getString(R.string.ui_notifications), getString(R.string.ui_notifications_summary), () -> open(this::notificationsPage));
        ui.linkRow(group, getString(R.string.ui_behavior), getString(R.string.ui_behavior_summary), () -> open(this::behaviorPage));
        ui.linkRow(group, getString(R.string.ui_performance), getString(R.string.ui_performance_summary), () -> open(this::performancePage));
        ui.linkRow(group, getString(R.string.ui_advanced), getString(R.string.ui_advanced_summary), () -> open(this::advancedPage));
        ui.linkRow(group, getString(R.string.ui_about), getString(R.string.ui_about_summary), () -> open(this::aboutPage));
        ui.note(page, "Pilih salah satu kategori untuk membuka kontrol lengkapnya.");
    }

'''
    if data.count(display_marker) != 1:
        raise RuntimeError("Experimental page insertion point not found")
    data = data.replace(display_marker, experimental_page + display_marker, 1)
    activity.write_text(data, encoding="utf-8")

    import html
    for target in [source / "app/src/main/res/values/strings.xml",
                   source / "app/src/main/res/values-id/strings.xml"]:
        if not target.is_file():
            continue
        body = ("ZYNAMIC ISLAND 1.1.0\n\n"
                "• Floating pill navigation with Beranda, Island, Lab and Setelan tabs.\n"
                "• Experimental Lab with 30 queued prototype ideas across visuals, animation, interaction, live activities, system hooks and adaptive layouts.\n"
                "• Experimental switches only save a local test queue; they do not yet activate System UI features.\n"
                "• Same application ID, provider authority and namespace as 1.0.0; versionCode 129.\n"
                "• Persistent debug signing supported through the optional ZYNAMIC_DEBUG_KEYSTORE_B64 GitHub Actions secret.\n"
                "• Existing iMotion renderer, notification sources, Xposed scope and Settings controls retained.")
        if target.parent.name == "values-id":
            body = ("ZYNAMIC ISLAND 1.1.0\n\n"
                    "• Navigasi floating pill dengan tab Beranda, Island, Lab, dan Setelan.\n"
                    "• Experimental Lab berisi 30 ide prototipe untuk visual, animasi, interaksi, live activities, hook sistem, dan layout adaptif.\n"
                    "• Sakelar eksperimen hanya menyimpan antrean uji lokal, belum mengaktifkan fitur di System UI.\n"
                    "• Application ID, authority provider, dan namespace tetap sama seperti 1.0.0; versionCode 129.\n"
                    "• Signing debug permanen didukung melalui secret GitHub Actions ZYNAMIC_DEBUG_KEYSTORE_B64.\n"
                    "• Renderer iMotion, sumber notifikasi, scope Xposed, dan kontrol Settings tetap tersedia.")
        encoded = html.escape(body)
        raw = target.read_text(encoding="utf-8")
        updated, count = re.subn(r'<string name="changelog_body">.*?</string>',
                                '<string name="changelog_body">' + encoded + '</string>',
                                raw, count=1, flags=re.S)
        if count != 1:
            raise RuntimeError("Could not update changelog resource " + str(target))
        target.write_text(updated, encoding="utf-8")

    notes = source / "docs/release-notes/1.1.0-zynamic-island.md"
    notes.parent.mkdir(parents=True, exist_ok=True)
    notes.write_text(
        "# Zynamic Island 1.1.0\n\n"
        "## New interface\n"
        "- Four-destination floating pill navigation: Home, Island, Experimental Lab and Settings.\n"
        "- Content area reserves space for the floating bar; selected tab uses an animated capsule state.\n"
        "- Selected top-level tab is restored after Activity recreation.\n\n"
        "## Experimental Lab\n"
        "- 30 prototype ideas in six groups: visual/material, motion, touch, live activities, system hooks and adaptive layouts.\n"
        "- Each switch only adds/removes an item from a local test queue. No experimental flag is connected to System UI yet.\n"
        "- Queue can be cleared at once; count updates immediately.\n\n"
        "## Update compatibility\n"
        "- applicationId, Java namespace and provider authority remain com.avolu.zynamicisland.\n"
        "- versionCode is 129 and versionName is 1.1.0.\n"
        "- The workflow imports a stable debug keystore from the optional GitHub Actions secret ZYNAMIC_DEBUG_KEYSTORE_B64. Without that secret, each hosted runner uses a temporary key and APKs cannot be updated over one another. The previous 1.0.0 debug artifact used a temporary runner key; it may require a one-time reinstall. Configure the secret before creating the long-lived 1.1.0 installation so future builds share its signing identity.\n",
        encoding="utf-8")

    test_root = source / "app/src/test/java/com/avolu/zynamicisland/settings"
    test_root.mkdir(parents=True, exist_ok=True)
    (test_root / "ExperimentalLabCatalogTest.java").write_text(
        "package com.avolu.zynamicisland.settings;\n\n"
        "import static org.junit.Assert.assertEquals;\n"
        "import org.junit.Test;\n\n"
        "public class ExperimentalLabCatalogTest {\n"
        "    @Test public void catalogContainsThirtyQueuedExperiments() {\n"
        "        assertEquals(30, ExperimentalLab.featureCount());\n"
        "    }\n"
        "}\n",
        encoding="utf-8")

    manifest = ET.parse(source / "app/src/main/AndroidManifest.xml").getroot()
    provider = manifest.find("application/provider")
    android = "{http://schemas.android.com/apk/res/android}"
    if provider is None or provider.get(android + "authorities") != PACKAGE + ".settings":
        raise RuntimeError("Package/provider identity changed; in-place upgrade would break")
    if "ExperimentalLab.addTo(this, ui, page, prefs);" not in activity.read_text(encoding="utf-8"):
        raise RuntimeError("Experimental tab is not connected to SettingsActivity")

def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    apply(args.source.resolve())
    print("Applied Zynamic Island 1.1.0 floating pill navigation and 30-item Experimental Lab.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
