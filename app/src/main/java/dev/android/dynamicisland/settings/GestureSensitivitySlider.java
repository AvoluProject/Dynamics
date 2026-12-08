package dev.android.dynamicisland.settings;

import android.content.SharedPreferences;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;
import dev.android.dynamicisland.R;

/** Adjusts how much travel and velocity a gesture needs before it commits. */
final class GestureSensitivitySlider {
    private static final int STEP = 5;
    private final SettingsActivity activity;
    private final OneUi ui;
    private final SharedPreferences prefs;

    GestureSensitivitySlider(SettingsActivity activity, OneUi ui, SharedPreferences prefs) {
        this.activity = activity;
        this.ui = ui;
        this.prefs = prefs;
    }

    private static int progressFor(int percent) {
        return (percent - ModuleSettings.GESTURE_SENSITIVITY_MIN) / STEP;
    }

    private static int percentFor(int progress) {
        return ModuleSettings.GESTURE_SENSITIVITY_MIN + progress * STEP;
    }

    void addTo(LinearLayout group) {
        int initial = ModuleSettings.readGestureSensitivity(prefs);
        LinearLayout box = new LinearLayout(activity);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setTag(activity.getString(R.string.gesture_sensitivity));
        box.setPadding(ui.dp(22), ui.dp(14), ui.dp(22), ui.dp(8));
        TextView value = ui.text(activity.getString(R.string.gesture_sensitivity_format, initial), 17, ui.textColor);
        box.addView(value);
        SeekBar slider = new SeekBar(activity);
        slider.setMax(progressFor(ModuleSettings.GESTURE_SENSITIVITY_MAX));
        slider.setProgress(progressFor(initial));
        slider.setContentDescription(activity.getString(R.string.gesture_sensitivity));
        box.addView(slider, new LinearLayout.LayoutParams(-1, ui.dp(48)));
        group.addView(box, new LinearLayout.LayoutParams(-1, -2));
        slider.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            public void onStartTrackingTouch(SeekBar bar) { }
            public void onProgressChanged(SeekBar bar, int progress, boolean fromUser) {
                int percent = percentFor(progress);
                value.setText(activity.getString(R.string.gesture_sensitivity_format, percent));
                if (fromUser) save(percent);
            }
            public void onStopTrackingTouch(SeekBar bar) {
                save(percentFor(bar.getProgress()));
                activity.refreshPreview(LivePreview.RING);
            }
            private void save(int percent) {
                prefs.edit().putInt(ModuleSettings.KEY_GESTURE_SENSITIVITY, percent).apply();
                ModuleSettings.applyGestureSensitivity(prefs);
            }
        });
    }
}
