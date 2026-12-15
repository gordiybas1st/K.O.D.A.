import unittest
from firmware.shared_protocol.frames import encode, Receiver


class Protocol(unittest.TestCase):
    def setUp(self):
        self.receiver = Receiver(17,35,100)
        self.frame = encode(17,1,35,"stand")

    def test_roundtrip_and_duplicate(self):
        self.assertEqual(self.receiver.receive(self.frame,180),"stand")
        with self.assertRaises(ValueError):
            self.receiver.receive(self.frame,180)

    def test_expired_or_wrong_session(self):
        for frame, now in [(self.frame,300),(encode(16,1,35,"stand"),100),(encode(17,2,34,"stand"),110)]:
            with self.assertRaises(ValueError):
                self.receiver.receive(frame,now)

    def test_integrity(self):
        for i in range(len(self.frame)):
            damaged = bytearray(self.frame)
            damaged[i] ^= 4
            with self.assertRaises(ValueError):
                self.receiver.receive(damaged,100)
        self.assertEqual(self.receiver.last_sequence,-1)
