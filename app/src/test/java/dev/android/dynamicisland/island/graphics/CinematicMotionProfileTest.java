package dev.android.dynamicisland.island.graphics;

import org.junit.Test;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

public class CinematicMotionProfileTest {

    @Test
    public void orbitMotionProfileHasItsExpectedCharacter() {
        assertEquals(0.32f, Motion.PILL_GROW.response, 0.0001f);
        assertEquals(0.76f, Motion.PILL_GROW.damping, 0.0001f);
        assertEquals(0.34f, Motion.PILL_DROP.response, 0.0001f);
        assertEquals(0.92f, Motion.PILL_SHRINK.damping, 0.0001f);
        assertEquals(0.39f, Motion.CARD_DROP.response, 0.0001f);
        assertEquals(0.98f, Motion.CARD_FOLD.damping, 0.0001f);
        assertEquals(0.15f, Motion.PRESS_DOWN.response, 0.0001f);
        assertEquals(0.76f, Motion.PRESS_UP.damping, 0.0001f);
    }

    @Test
    public void retargetingPreservesVelocityForContinuousTransitions() {
        Spring spring = new Spring(0.0f, Motion.PILL_GROW.response, Motion.PILL_GROW.damping);
        spring.setValueThreshold(0.0001f); // keep the short opening sample alive long enough to inspect its velocity
        spring.animateTo(1.0f);
        for (int frame = 0; frame < 8; frame++) spring.step(1.0f / 60.0f);
        float velocityBeforeRetarget = spring.velocity();
        assertTrue("the opening spring should have momentum", velocityBeforeRetarget > 0.1f);
        spring.animateTo(0.45f, Motion.CARD_RETURN.response, Motion.CARD_RETURN.damping);
        assertEquals("retargeting must not erase the current velocity", velocityBeforeRetarget,
                spring.velocity(), 0.0001f);
        for (int frame = 0; frame < 600 && !spring.isAtRest(); frame++) spring.step(1.0f / 60.0f);
        assertTrue("interrupted transition should settle", spring.isAtRest());
        assertEquals(0.45f, spring.value(), 0.001f);
    }

    @Test
    public void profilesHaveDistinctFrequencyDampingAndTiming() {
        int before = Motion.profile();
        try {
            Motion.setProfile(Motion.PROFILE_CINEMATIC);
            float cinematicFrequency = Motion.frequencyScale();
            float cinematicDamping = Motion.dampingScale();
            long cinematicDelay = Spring.paced(100);
            Motion.setProfile(Motion.PROFILE_LIQUID);
            assertTrue(Motion.frequencyScale() < cinematicFrequency);
            assertTrue(Motion.dampingScale() < cinematicDamping);
            assertTrue(Spring.paced(100) > cinematicDelay);
            Motion.setProfile(Motion.PROFILE_SNAPPY);
            assertTrue(Motion.frequencyScale() > cinematicFrequency);
            assertTrue(Motion.dampingScale() > cinematicDamping);
            assertTrue(Spring.paced(100) < cinematicDelay);
        } finally {
            Motion.setProfile(before);
        }
    }

    @Test
    public void selectedProfileChangesTheActualSpringTrajectory() {
        int before = Motion.profile();
        try {
            Motion.setProfile(Motion.PROFILE_CINEMATIC);
            Spring cinematic = new Spring(0.0f, 0.40f, 0.80f).setValueThreshold(0.00001f);
            cinematic.animateTo(1.0f);
            cinematic.step(1.0f / 60.0f);
            float cinematicValue = cinematic.value();

            Motion.setProfile(Motion.PROFILE_LIQUID);
            Spring liquid = new Spring(0.0f, 0.40f, 0.80f).setValueThreshold(0.00001f);
            liquid.animateTo(1.0f);
            liquid.step(1.0f / 60.0f);
            assertTrue("Liquid changes the actual spring trajectory", liquid.value() < cinematicValue);

            Motion.setProfile(Motion.PROFILE_SNAPPY);
            Spring snappy = new Spring(0.0f, 0.40f, 0.80f).setValueThreshold(0.00001f);
            snappy.animateTo(1.0f);
            snappy.step(1.0f / 60.0f);
            assertTrue("Snappy advances faster than Cinematic", snappy.value() > cinematicValue);
        } finally {
            Motion.setProfile(before);
        }
    }

    @Test
    public void motionProfilesStayWithinStableRanges() {
        Motion[] profiles = {
                Motion.PILL_GROW, Motion.PILL_DROP, Motion.PILL_RESIZE,
                Motion.PILL_SHRINK, Motion.PILL_GATHER, Motion.PILL_REGROW,
                Motion.CARD_DROP, Motion.CARD_WIDEN, Motion.CARD_GROW,
                Motion.CARD_RETURN, Motion.CARD_FOLD, Motion.BUBBLE_SPLIT,
                Motion.BUBBLE_MERGE, Motion.RUBBER_RELEASE,
                Motion.PRESS_DOWN, Motion.PRESS_UP
        };
        for (Motion profile : profiles) {
            assertTrue("response must remain positive", profile.response > 0.10f);
            assertTrue("response must remain bounded", profile.response < 0.70f);
            assertTrue("damping must remain positive", profile.damping >= 0.50f);
            assertTrue("damping must remain bounded", profile.damping <= 1.0f);
        }
    }

    @Test
    public void cinematicSpringSettlesAtItsTarget() {
        Spring spring = new Spring(0.0f, Motion.PILL_GROW.response, Motion.PILL_GROW.damping);
        spring.animateTo(1.0f);
        for (int frame = 0; frame < 600 && !spring.isAtRest(); frame++) {
            spring.step(1.0f / 60.0f);
        }
        assertTrue("spring should settle", spring.isAtRest());
        assertEquals(1.0f, spring.value(), 0.001f);
        assertFalse(Float.isNaN(spring.value()));
    }
}
