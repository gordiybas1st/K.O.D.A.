import unittest
from firmware.shared_protocol.motion_model import Motion, State


class MotionTest(unittest.TestCase):
    def test_disconnect(self):
        motion = Motion()
        motion.initialize(True)
        self.assertFalse(motion.accept("walk_forward", 0, True))
        self.assertTrue(motion.accept("stand", 0, True))
        self.assertTrue(motion.accept("walk_forward", 50, True))
        self.assertFalse(motion.accept("walk_forward", 250, True))
        self.assertIs(motion.state, State.SAFE_STOP)

    def test_hard_stop(self):
        motion = Motion()
        motion.update(100, emergency=True)
        motion.update(110, low_cell=True)
        motion.local_reset(True, False)
        self.assertIs(motion.state, State.EMERGENCY_STOP)

    def test_disallowed(self):
        motion = Motion()
        motion.initialize(True)
        self.assertFalse(motion.accept("stand", 0, False))
        self.assertFalse(motion.accept("angle", 0, True))
        motion.update(10, low_cell=True)
        self.assertFalse(motion.accept("stand", 10, True))
