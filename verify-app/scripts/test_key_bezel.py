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

        from record_app import send_key

        keyboard, recorder = Mock(), Mock()
        recorder.elapsed.side_effect = [0.7, 0.82, 0.93]
        events = []
        send_key(keyboard, "h", recorder, events)
        send_key(keyboard, " ", recorder, events, typed=True)
        keyboard.press.assert_called_once_with("h")
        keyboard.type.assert_called_once_with(" ")
        keyboard.press.side_effect = ValueError
        with self.assertRaises(ValueError):
            send_key(keyboard, "invalid", recorder, events)
        self.assertEqual(events, [(0.7, "h", True), (0.82, "␣", True)])

    def test_multiline_insert_keeps_trailing_return(self):
        from unittest.mock import Mock

        keyboard = Mock()
        bezel = Bezel()
        bezel.insert_text(keyboard, "one\r\ntwo\n", 0)
        keyboard.insert_text.assert_called_once_with("one\r\ntwo\n")
        self.assertEqual(bezel.rows, [("one↩two↩", 0)])
