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

    def test_global_speed_scales_time_not_the_path(self):
        import os, random
        from unittest.mock import patch
        rng = random.Random
        def run(speed, duration=None):
            with patch.dict(os.environ, GIF_CURSOR_SPEED=speed), patch('ghost_path.random.Random', side_effect=lambda: rng(47)):
                return path((30,30),(700,450),total_ms=duration)
        base,bt=run('1'); fast,ft=run('1.25'); slow,st=run('0.5'); baseline,et=run('1.25',625)
        self.assertEqual([sum(x) for x in (bt,ft,st,et)], [1000,800,2000,500])
        for a,b in zip(base[::5],fast[::4]):
            self.assertEqual(a,b)
        for a,b in zip(base,slow[::2]): self.assertEqual(a,b)
        for bad in ['0','-1','nan','inf','fast']:
            with self.assertRaises(ValueError): run(bad)
