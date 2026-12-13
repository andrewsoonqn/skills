import unittest
from PIL import Image
from key_bezel import Bezel, label


class DisplayTests(unittest.TestCase):
    def test_upstream_conversion_examples(self):
        for key, expected in [
            ("Tab", "⇥"),
            ("Shift+Tab", "⇤"),
            ("Shift+Alt+ArrowUp", "⌥⇧⇡"),
            ("Meta+ß", "⌘ß"),
        ]:
            with self.subTest(key=key):
                self.assertEqual(label(key), expected)

    def test_group_and_reset_fade(self):
        b = Bezel()
        b.add("a", 0, True)
        b.add("b", 490, True)
        self.assertEqual(b.rows, [("ab", 490)])
        b.add("c", 990, True)
        self.assertEqual(b.rows, [("ab", 490), ("c", 990)])
        base = Image.new("RGB", (180, 120), "white")
        frames = list(b.frames(base, 990, 2300))
        self.assertEqual(sum(ms for _, ms in frames), 2300)
        self.assertEqual(frames[-1][0].tobytes(), base.tobytes())
        self.assertNotEqual(frames[0][0].tobytes(), base.tobytes())

    def test_recorder_tracks_successful_inputs_on_frame_clock(self):
        from unittest.mock import Mock
        from demo_components import Recorder

        keyboard = Mock()
        rec = Recorder()
        base = Image.new("RGB", (320, 180), "white")
        rec.add(base, 700)
        rec.press(keyboard, "h")
        rec.add(base, 120)
        rec.insert_text(keyboard, "ello")
        self.assertEqual(rec.keys.rows, [("hello", 820)])
        keyboard.press.assert_called_once_with("h")
        keyboard.insert_text.assert_called_once_with("ello")
        rec.hold(base, 2500)
        self.assertEqual(sum(rec.durations), 3320)
        self.assertEqual(rec.frames[-1], base)
        self.assertNotEqual(rec.frames[1], base)
        keyboard.press.side_effect = ValueError
        with self.assertRaises(ValueError):
            rec.press(keyboard, "invalid")
        self.assertEqual(rec.keys.rows, [])

    def test_multiline_insert_keeps_trailing_return(self):
        from unittest.mock import Mock

        keyboard = Mock()
        bezel = Bezel()
        bezel.insert_text(keyboard, "one\r\ntwo\n", 0)
        keyboard.insert_text.assert_called_once_with("one\r\ntwo\n")
        self.assertEqual(bezel.rows, [("one↩two↩", 0)])
