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

    def test_one_forward_speed_peak_at_every_distance(self):
        for dx in (50,169,170,429,430,700):
            pts,_=path((20,100),(20+dx,100),viewport=(800,550))
            speed=[b[0]-a[0] for a,b in zip(pts,pts[1:])]
            self.assertTrue(all(a<=b+1e-9 for a,b in zip(speed[:25],speed[1:25])))
            self.assertTrue(all(a>=b-1e-9 for a,b in zip(speed[25:],speed[26:])))
            self.assertGreaterEqual(min(speed),0.79*dx/50)
