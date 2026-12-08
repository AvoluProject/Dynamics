package dev.android.dynamicisland.island.view;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

/** Locks the intentional gesture feel of the 0.1.19 Cinematic profile. */
public class CinematicBehaviorTest {
    @Test
    public void gestureSensitivityScalesTravelPredictably() {
        assertEquals(110.0f, Director.gestureDistance(110.0f, 100), 0.001f);
        assertTrue(Director.gestureDistance(110.0f, 140) < 110.0f);
        assertTrue(Director.gestureDistance(110.0f, 60) > 110.0f);
        assertEquals(140, dev.android.dynamicisland.settings.ModuleSettings.GESTURE_SENSITIVITY_MAX);
        assertEquals(60, dev.android.dynamicisland.settings.ModuleSettings.GESTURE_SENSITIVITY_MIN);
    }

    @Test
    public void pullToOpenIsMoreResponsiveButStillBounded() {
        assertEquals(104.0f, Director.PULL_OPEN_DISTANCE_DP, 0.001f);
        assertEquals(0.36f, Director.PULL_OPEN_COMMIT, 0.001f);
        assertEquals(610.0f, Director.PULL_OPEN_FLICK_DP_PER_S, 0.001f);
        assertEquals(0.10f, Director.PULL_OPEN_STAGGER, 0.001f);
        assertEquals(2.35f, Director.PULL_OPEN_MAX_SPEED_PER_S, 0.001f);
        assertEquals(0.14f, Director.PULL_OPEN_RUBBER, 0.001f);
        assertEquals(0.02f, Director.PULL_OPEN_MAX_STRETCH, 0.001f);
        assertTrue("stretch must remain a subtle fraction", Director.PULL_OPEN_MAX_STRETCH <= 0.03f);
    }
}
