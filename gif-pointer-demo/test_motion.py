import unittest
from ghost_path import path

class MotionTests(unittest.TestCase):
    def test_default_and_explicit_travel(self):
        for end in [(30,30),(250,150),(740,350)]:
            for ms in (None,621):
                pts, times = path((25,25),end,total_ms=ms,viewport=(800,550))
                self.assertEqual((pts[0],pts[-1]),((25,25),end))
                self.assertEqual(len(pts)-1,len(times))
                self.assertEqual(sum(times),ms or 1000)
                if ms is None: self.assertEqual(times,[20]*50)
