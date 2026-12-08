#!/usr/bin/env python3
"""Apply Dynamic Island 0.2.0 Motion Studio and gesture behavior to the pinned source."""
from __future__ import annotations
import argparse
from pathlib import Path
import sys

def replace_once(root: Path, rel: str, old: str, new: str) -> None:
    path=root/rel
    if not path.is_file(): raise RuntimeError(f"Missing upstream file: {rel}")
    text=path.read_text(encoding="utf-8")
    n=text.count(old)
    if n != 1: raise RuntimeError(f"Patch guard failed for {rel}: expected one match, found {n}")
    path.write_text(text.replace(old,new,1),encoding="utf-8")

def replace_all(root: Path, rel: str, old: str, new: str) -> None:
    path=root/rel
    if not path.is_file(): raise RuntimeError(f"Missing upstream file: {rel}")
    text=path.read_text(encoding="utf-8")
    n=text.count(old)
    if n < 1: raise RuntimeError(f"Patch guard failed for {rel}: expected matches, found {n}")
    path.write_text(text.replace(old,new),encoding="utf-8")

def apply(source: Path, recipe: Path) -> None:
    replace_once(source,"app/build.gradle","versionCode 125","versionCode 126")
    replace_once(source,"app/build.gradle",
        "versionName providers.gradleProperty('localVersionName').getOrElse('0.1.19 Cinematic')",
        "versionName providers.gradleProperty('localVersionName').getOrElse('0.2.0 Cinematic')")

    motion="app/src/main/java/dev/android/dynamicisland/island/graphics/Motion.java"
    profile_code="""    /** Global motion character presets. */
    public static final int PROFILE_CINEMATIC = 0;
    public static final int PROFILE_LIQUID = 1;
    public static final int PROFILE_SNAPPY = 2;
    public static final int PROFILE_SOFT = 3;
    private static volatile int activeProfile = PROFILE_CINEMATIC;

    public static void setProfile(int profile) {
        activeProfile = Math.max(PROFILE_CINEMATIC, Math.min(PROFILE_SOFT, profile));
    }

    public static int profile() { return activeProfile; }

    public static float frequencyScale() {
        switch (activeProfile) {
            case PROFILE_LIQUID: return 0.84f;
            case PROFILE_SNAPPY: return 1.26f;
            case PROFILE_SOFT: return 0.92f;
            default: return 1.0f;
        }
    }

    public static float dampingScale() {
        switch (activeProfile) {
            case PROFILE_LIQUID: return 0.78f;
            case PROFILE_SNAPPY: return 1.18f;
            case PROFILE_SOFT: return 1.16f;
            default: return 1.0f;
        }
    }

    public static float durationScale() {
        switch (activeProfile) {
            case PROFILE_LIQUID: return 1.12f;
            case PROFILE_SNAPPY: return 0.86f;
            case PROFILE_SOFT: return 1.08f;
            default: return 1.0f;
        }
    }

"""
    replace_once(source,motion,"public final class Motion {\n","public final class Motion {\n"+profile_code)

    spring="app/src/main/java/dev/android/dynamicisland/island/graphics/Spring.java"
    replace_once(source,spring,"return Math.round(ms / (double) pace);",
        "return Math.round((ms / (double) pace) * Motion.durationScale());")
    replace_once(source,spring,
        "        double offset = value - target;\n"
        "        if (zeta > 1.0d) {\n"
        "            evolveOverdamped(offset, velocity, dt);\n"
        "        } else if (zeta < 1.0d) {\n"
        "            evolveUnderdamped(offset, velocity, dt);\n"
        "        } else {\n"
        "            evolveCritical(offset, velocity, dt);\n"
        "        }",
        "        double offset = value - target;\n"
        "        // Profile the analytic spring step; restore authored parameters for the next frame.\n"
        "        double baseOmega = omega;\n"
        "        double baseZeta = zeta;\n"
        "        omega = baseOmega * Motion.frequencyScale();\n"
        "        zeta = Math.max(MIN_DAMPING_RATIO, baseZeta * Motion.dampingScale());\n"
        "        if (zeta > 1.0d) {\n"
        "            evolveOverdamped(offset, velocity, dt);\n"
        "        } else if (zeta < 1.0d) {\n"
        "            evolveUnderdamped(offset, velocity, dt);\n"
        "        } else {\n"
        "            evolveCritical(offset, velocity, dt);\n"
        "        }\n"
        "        omega = baseOmega;\n"
        "        zeta = baseZeta;")

    settings="app/src/main/java/dev/android/dynamicisland/settings/ModuleSettings.java"
    replace_once(source,settings,"    public static final int ANIMATION_SPEED_DEFAULT = 100;\n",
        "    public static final int ANIMATION_SPEED_DEFAULT = 100;\n"
        "    public static final String KEY_MOTION_PROFILE = \"motion_profile\";\n"
        "    public static final String KEY_GESTURE_SENSITIVITY = \"gesture_sensitivity\";\n"
        "    public static final int GESTURE_SENSITIVITY_MIN = 60;\n"
        "    public static final int GESTURE_SENSITIVITY_MAX = 140;\n"
        "    public static final int GESTURE_SENSITIVITY_DEFAULT = 100;\n")
    replace_once(source,settings,"    private static volatile boolean legacyAnimation;\n",
        "    private static volatile boolean legacyAnimation;\n"
        "    private static volatile int motionProfile = dev.android.dynamicisland.island.graphics.Motion.PROFILE_CINEMATIC;\n"
        "    private static volatile int gestureSensitivity = GESTURE_SENSITIVITY_DEFAULT;\n")
    replace_once(source,settings,
        "            legacyAnimation = source.getBoolean(KEY_LEGACY_ANIMATION, false);\n"
        "            applyAnimationSpeed(source);",
        "            legacyAnimation = source.getBoolean(KEY_LEGACY_ANIMATION, false);\n"
        "            applyMotionProfile(source);\n"
        "            applyGestureSensitivity(source);\n"
        "            applyAnimationSpeed(source);")
    replace_once(source,settings,
        "        legacyAnimation = settings.getBoolean(KEY_LEGACY_ANIMATION, false);\n"
        "        applyAnimationSpeed(settings);",
        "        legacyAnimation = settings.getBoolean(KEY_LEGACY_ANIMATION, false);\n"
        "        applyMotionProfile(settings);\n"
        "        applyGestureSensitivity(settings);\n"
        "        applyAnimationSpeed(settings);")
    replace_once(source,settings,
        '        return "" + ambientGlow + glowAlbum + glowFollowTheme + glowStrength',
        '        return "" + "motionProfile=" + motionProfile + "/gestureSensitivity=" + gestureSensitivity + "/" + ambientGlow + glowAlbum + glowFollowTheme + glowStrength')
    replace_once(source,settings,"    public static boolean legacyAnimation() {",
        "    public static int readMotionProfile(SharedPreferences source) {\n"
        "        return Math.max(dev.android.dynamicisland.island.graphics.Motion.PROFILE_CINEMATIC,\n"
        "                Math.min(dev.android.dynamicisland.island.graphics.Motion.PROFILE_SOFT,\n"
        "                        source.getInt(KEY_MOTION_PROFILE, dev.android.dynamicisland.island.graphics.Motion.PROFILE_CINEMATIC)));\n"
        "    }\n\n"
        "    public static void applyMotionProfile(SharedPreferences source) {\n"
        "        motionProfile = readMotionProfile(source);\n"
        "        dev.android.dynamicisland.island.graphics.Motion.setProfile(motionProfile);\n"
        "    }\n\n"
        "    public static int motionProfile() { ensureStarted(); return motionProfile; }\n\n"
        "    public static int readGestureSensitivity(SharedPreferences source) {\n"
        "        return Math.max(GESTURE_SENSITIVITY_MIN, Math.min(GESTURE_SENSITIVITY_MAX,\n"
        "                source.getInt(KEY_GESTURE_SENSITIVITY, GESTURE_SENSITIVITY_DEFAULT)));\n"
        "    }\n\n"
        "    public static void applyGestureSensitivity(SharedPreferences source) {\n"
        "        gestureSensitivity = readGestureSensitivity(source);\n"
        "    }\n\n"
        "    public static int gestureSensitivity() { ensureStarted(); return gestureSensitivity; }\n\n"
        "    public static boolean legacyAnimation() {")

    director="app/src/main/java/dev/android/dynamicisland/island/view/Director.java"
    replace_once(source,director,"    private boolean quietOpen;\n",
        "    static float gestureDistance(float baseDp, int sensitivity) {\n"
        "        int safe = Math.max(ModuleSettings.GESTURE_SENSITIVITY_MIN, Math.min(ModuleSettings.GESTURE_SENSITIVITY_MAX, sensitivity));\n"
        "        return baseDp * 100.0f / safe;\n"
        "    }\n\n"
        "    static float pullOpenDistanceDp() { return gestureDistance(PULL_OPEN_DISTANCE_DP, ModuleSettings.gestureSensitivity()); }\n"
        "    static float pullOpenFlickSpeedDpPerS() { return gestureDistance(PULL_OPEN_FLICK_DP_PER_S, ModuleSettings.gestureSensitivity()); }\n"
        "    static float pullOpenFlickMinDp() { return gestureDistance(PULL_OPEN_FLICK_MIN_DP, ModuleSettings.gestureSensitivity()); }\n\n"
        "    private boolean quietOpen;\n")
    replace_once(source,director,"m.dp(PULL_OPEN_DISTANCE_DP)","m.dp(pullOpenDistanceDp())")

    touch="app/src/main/java/dev/android/dynamicisland/island/view/TouchController.java"
    replace_once(source,touch,"    private enum Axis { UNDECIDED, HORIZONTAL, VERTICAL }\n",
        "    private float gesture(float baseDp) {\n"
        "        return Director.gestureDistance(baseDp, ModuleSettings.gestureSensitivity());\n"
        "    }\n\n"
        "    private enum Axis { UNDECIDED, HORIZONTAL, VERTICAL }\n")
    for old,new in [
        ("m.dp(SWIPE_MIN_DP)","m.dp(gesture(SWIPE_MIN_DP))"),
        ("m.dp(SWIPE_UP_CLOSE_DP)","m.dp(gesture(SWIPE_UP_CLOSE_DP))"),
        ("m.dp(SWIPE_UP_DISMISS_DP)","m.dp(gesture(SWIPE_UP_DISMISS_DP))"),
        ("m.dp(FLICK_UP_DP_PER_S)","m.dp(gesture(FLICK_UP_DP_PER_S))"),
        ("m.dp(FLICK_UP_MIN_DP)","m.dp(gesture(FLICK_UP_MIN_DP))"),
        ("m.dp(Director.PULL_OPEN_DISTANCE_DP)","m.dp(Director.pullOpenDistanceDp())"),
        ("m.dp(Director.PULL_OPEN_FLICK_DP_PER_S)","m.dp(Director.pullOpenFlickSpeedDpPerS())"),
        ("m.dp(Director.PULL_OPEN_FLICK_MIN_DP)","m.dp(Director.pullOpenFlickMinDp())"),
    ]:
        replace_all(source,touch,old,new)

    oneui="app/src/main/java/dev/android/dynamicisland/settings/OneUi.java"
    replace_once(source,oneui,
        "    static final int TAG_DEFAULT = 1, TAG_RECOMMENDED = 2;\n\n"
        "    LinearLayout radioGroup(LinearLayout page, CharSequence title, CharSequence description, CharSequence[] labels, int[] tags, int selected, java.util.function.IntConsumer onSelect) {\n"
        "        category(page, title, description);",
        "    static final int TAG_DEFAULT = 1, TAG_RECOMMENDED = 2;\n\n"
        "    LinearLayout radioGroup(LinearLayout page, CharSequence title, CharSequence description, CharSequence[] labels, int[] tags, int selected, java.util.function.IntConsumer onSelect) {\n"
        "        return radioGroupInternal(page, title, description, labels, tags, selected, onSelect, false);\n"
        "    }\n\n"
        "    LinearLayout radioGroupNew(LinearLayout page, CharSequence title, CharSequence description, CharSequence[] labels, int[] tags, int selected, java.util.function.IntConsumer onSelect) {\n"
        "        return radioGroupInternal(page, title, description, labels, tags, selected, onSelect, true);\n"
        "    }\n\n"
        "    private LinearLayout radioGroupInternal(LinearLayout page, CharSequence title, CharSequence description, CharSequence[] labels, int[] tags, int selected, java.util.function.IntConsumer onSelect, boolean isNew) {\n"
        "        if (isNew) categoryNew(page, title, description); else category(page, title, description);")
    replace_once(source,oneui,
        "    void category(LinearLayout page, CharSequence title, CharSequence description) {\n"
        "        category(page, title);\n"
        "        if (description == null || description.length() == 0) return;\n"
        "        TextView sub = text(description, 13, muted);\n"
        "        sub.setPadding(dp(22), dp(2), dp(22), 0);\n"
        "        page.addView(sub);\n"
        "    }",
        "    void category(LinearLayout page, CharSequence title, CharSequence description) {\n"
        "        category(page, title);\n"
        "        if (description == null || description.length() == 0) return;\n"
        "        TextView sub = text(description, 13, muted);\n"
        "        sub.setPadding(dp(22), dp(2), dp(22), 0);\n"
        "        page.addView(sub);\n"
        "    }\n\n"
        "    void categoryNew(LinearLayout page, CharSequence title, CharSequence description) {\n"
        "        LinearLayout line = new LinearLayout(ctx);\n"
        "        line.setGravity(Gravity.CENTER_VERTICAL);\n"
        "        TextView label = text(title, 14, accent);\n"
        "        label.setTypeface(Typeface.create(\"sans-serif-medium\", Typeface.NORMAL));\n"
        "        label.setPadding(dp(22), dp(26), 0, dp(2));\n"
        "        line.addView(label);\n"
        "        TextView stamp = tagPill(ctx.getString(R.string.tag_new), 0xffe53945);\n"
        "        LinearLayout.LayoutParams badgeParams = (LinearLayout.LayoutParams) stamp.getLayoutParams();\n"
        "        badgeParams.topMargin = dp(20);\n"
        "        line.addView(stamp, badgeParams);\n"
        "        page.addView(line);\n"
        "        if (description != null && description.length() > 0) {\n"
        "            TextView sub = text(description, 13, muted);\n"
        "            sub.setPadding(dp(22), dp(2), dp(22), 0);\n"
        "            page.addView(sub);\n"
        "        }\n"
        "    }")

    activity="app/src/main/java/dev/android/dynamicisland/settings/SettingsActivity.java"
    radios_new=(
        "    LinearLayout radiosNew(int title, int desc, int[] labels, int[] tags, int selected, int sample, java.util.function.IntConsumer save) {\n"
        "        CharSequence[] names = new CharSequence[labels.length];\n"
        "        for (int i = 0; i < labels.length; i++) names[i] = getString(labels[i]);\n"
        "        return ui.radioGroupNew(page, getString(title), getString(desc), names, tags, selected, which -> {\n"
        "            save.accept(which);\n"
        "            refreshPreview(sample);\n"
        "        });\n"
        "    }\n\n")
    replace_once(source,activity,"    private void displayPage() {",radios_new+"    private void displayPage() {")
    replace_once(source,activity,
        "        new AnimationSpeedSlider(this, ui, prefs).addTo(ui.card(page));\n"
        "        ui.note(page, getString(R.string.animation_speed_desc));",
        "        new AnimationSpeedSlider(this, ui, prefs).addTo(ui.card(page));\n"
        "        ui.note(page, getString(R.string.animation_speed_desc));\n"
        "        radiosNew(R.string.motion_profile, R.string.motion_profile_desc,\n"
        "                new int[]{R.string.motion_profile_cinematic, R.string.motion_profile_liquid, R.string.motion_profile_snappy, R.string.motion_profile_soft},\n"
        "                new int[]{OneUi.TAG_DEFAULT | OneUi.TAG_RECOMMENDED, 0, 0, 0},\n"
        "                ModuleSettings.readMotionProfile(prefs), LivePreview.RING, selected -> {\n"
        "                    prefs.edit().putInt(ModuleSettings.KEY_MOTION_PROFILE, selected).apply();\n"
        "                    ModuleSettings.applyMotionProfile(prefs);\n"
        "                });")
    replace_once(source,activity,
        "        ui.note(page, getString(landscape == 2 ? R.string.setting_landscape_at_camera_desc : R.string.show_in_landscape_desc));",
        "        ui.note(page, getString(landscape == 2 ? R.string.setting_landscape_at_camera_desc : R.string.show_in_landscape_desc));\n"
        "        ui.categoryNew(page, getString(R.string.gesture_sensitivity), getString(R.string.gesture_sensitivity_desc));\n"
        "        new GestureSensitivitySlider(this, ui, prefs).addTo(ui.card(page));")

    strings="app/src/main/res/values/strings.xml"
    english={
        "tag_new":("NEW",False),
        "motion_profile":("Motion profile",True),
        "motion_profile_desc":("Choose how every island spring behaves. The live preview follows your selection.",True),
        "motion_profile_cinematic":("Cinematic",True),
        "motion_profile_liquid":("Liquid",True),
        "motion_profile_snappy":("Snappy",True),
        "motion_profile_soft":("Soft",True),
        "gesture_sensitivity":("Gesture sensitivity",True),
        "gesture_sensitivity_desc":("Controls how far and how quickly you need to swipe or pull. Higher values react to shorter, slower gestures.",True),
        "gesture_sensitivity_format":("%1$d%%",True),
    }
    en_xml=""
    for key,(value,translatable) in english.items():
        flag="" if translatable else ' translatable="false"'
        en_xml += f'    <string name="{key}"{flag}>{value}</string>\n'
    replace_once(source,strings,"</resources>",en_xml+"</resources>")

    locales={
        "values-ja":{
            "motion_profile":"モーションプロファイル","motion_profile_desc":"Island 全体のスプリング動作を選択します。ライブプレビューにも反映されます。",
            "motion_profile_cinematic":"シネマティック","motion_profile_liquid":"リキッド","motion_profile_snappy":"クイック","motion_profile_soft":"ソフト",
            "gesture_sensitivity":"ジェスチャー感度","gesture_sensitivity_desc":"スワイプやプルに必要な距離と速度を調整します。値を上げると短くゆっくりした操作にも反応します。","gesture_sensitivity_format":"%1$d%%"},
        "values-ko":{
            "motion_profile":"모션 프로필","motion_profile_desc":"아일랜드 전체 스프링 움직임을 선택합니다. 라이브 미리보기에 바로 반영됩니다.",
            "motion_profile_cinematic":"시네마틱","motion_profile_liquid":"리퀴드","motion_profile_snappy":"빠르게","motion_profile_soft":"부드럽게",
            "gesture_sensitivity":"제스처 감도","gesture_sensitivity_desc":"스와이프와 당기기에 필요한 거리와 속도를 조절합니다. 값이 높을수록 짧고 느린 동작에도 반응합니다.","gesture_sensitivity_format":"%1$d%%"},
        "values-pt-rBR":{
            "motion_profile":"Perfil de movimento","motion_profile_desc":"Escolha o comportamento das molas em toda a ilha. A prévia acompanha sua escolha.",
            "motion_profile_cinematic":"Cinemático","motion_profile_liquid":"Líquido","motion_profile_snappy":"Rápido","motion_profile_soft":"Suave",
            "gesture_sensitivity":"Sensibilidade dos gestos","gesture_sensitivity_desc":"Ajusta a distância e a velocidade necessárias para deslizar ou puxar. Valores maiores respondem a gestos mais curtos e lentos.","gesture_sensitivity_format":"%1$d%%"},
        "values-ru":{
            "motion_profile":"Профиль движения","motion_profile_desc":"Выберите работу пружин для всего островка. Предпросмотр сразу отражает выбор.",
            "motion_profile_cinematic":"Кинематографичный","motion_profile_liquid":"Плавный","motion_profile_snappy":"Резкий","motion_profile_soft":"Мягкий",
            "gesture_sensitivity":"Чувствительность жестов","gesture_sensitivity_desc":"Настраивает расстояние и скорость свайпа или потягивания. Высокие значения реагируют на более короткие и медленные жесты.","gesture_sensitivity_format":"%1$d%%"},
        "values-tr":{
            "motion_profile":"Hareket profili","motion_profile_desc":"Ada genelindeki yay davranışını seçin. Canlı önizleme seçiminizi anında yansıtır.",
            "motion_profile_cinematic":"Sinematik","motion_profile_liquid":"Akışkan","motion_profile_snappy":"Atik","motion_profile_soft":"Yumuşak",
            "gesture_sensitivity":"Hareket hassasiyeti","gesture_sensitivity_desc":"Kaydırma ve çekme için gereken mesafeyi ve hızı ayarlar. Yüksek değerler daha kısa ve yavaş hareketlere tepki verir.","gesture_sensitivity_format":"%1$d%%"},
        "values-zh":{
            "motion_profile":"动态效果配置","motion_profile_desc":"选择整个灵动岛的弹簧动画表现，实时预览会同步更新。",
            "motion_profile_cinematic":"电影感","motion_profile_liquid":"流体","motion_profile_snappy":"灵敏","motion_profile_soft":"柔和",
            "gesture_sensitivity":"手势灵敏度","gesture_sensitivity_desc":"调整滑动或下拉所需的距离和速度。数值越高，越容易响应短距离、低速度手势。","gesture_sensitivity_format":"%1$d%%"},
    }
    for directory,values in locales.items():
        xml="".join(f'    <string name="{key}">{value}</string>\n' for key,value in values.items())
        replace_once(source,f"app/src/main/res/{directory}/strings.xml","</resources>",xml+"</resources>")

    slider_relative=Path("app/src/main/java/dev/android/dynamicisland/settings/GestureSensitivitySlider.java")
    slider_source=recipe/slider_relative
    if not slider_source.is_file():
        raise RuntimeError(f"Missing slider source in recipe repository: {slider_relative}")
    slider_target=source/slider_relative
    slider_target.parent.mkdir(parents=True,exist_ok=True)
    slider_target.write_text(slider_source.read_text(encoding="utf-8"),encoding="utf-8")

    replace_once(source,strings,
        "Independent 0.1.19 Cinematic community version based on the original project by sampple-korea.",
        "Independent 0.2.0 Cinematic community version based on the original project by sampple-korea.")
    notes=source/"docs/release-notes/0.2.0-cinematic.md"
    notes.parent.mkdir(parents=True,exist_ok=True)
    notes.write_text(
        "# Dynamic Island 0.2.0 Cinematic\n\n"
        "**Independent community build** based on Dynamic Island by sampple-korea. "
        "This build is not affiliated with or endorsed by the original developer. "
        "The original MIT license and credits are preserved.\n\n"
        "## New features\n\n"
        "- Motion Studio adds four global spring profiles: Cinematic, Liquid, Snappy and Soft. "
        "Each changes spring frequency, damping and choreography timing for the entire island.\n"
        "- Gesture Sensitivity adjusts pull-to-open, flick, horizontal paging and dismissal thresholds. "
        "Higher values require less travel and lower gesture velocity.\n"
        "- New settings carry a red NEW stamp. Motion profile selection updates the existing live preview.\n"
        "- Existing animation speed, Classic animation mode, One UI integration and activity renderers remain available.\n\n"
        "## Compatibility\n\n"
        "Build compatibility is checked in CI. Runtime behavior still requires on-device validation on the target One UI firmware.\n",
        encoding="utf-8")

def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path,help="Pinned upstream Android project root")
    args=parser.parse_args()
    source=args.source.resolve()
    recipe=Path(__file__).resolve().parent.parent
    if not (source/"app/build.gradle").is_file():
        parser.error(f"{source} does not look like the upstream project root")
    try:
        apply(source,recipe)
    except (OSError,RuntimeError) as error:
        print(f"ERROR: {error}",file=sys.stderr)
        return 1
    print("Applied Dynamic Island 0.2.0 Cinematic Motion Studio patchset.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
