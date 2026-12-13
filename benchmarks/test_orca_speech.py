"""Synthetic log examples. No desktop or screen reader is required."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from orca_speech import announced_controls, speech


class OrcaSpeechTest(unittest.TestCase):
    def test_combined_speech(self):
        self.assertEqual(announced_controls([
            "Reply entry Hi Zoë,", "Cancel push button.", "Simulate → push button.",
            "◐ Theme F6 push button.", "← Prev button.", "Next → button."
        ]), {"Reply", "Cancel", "Simulate", "Theme", "Prev", "Next"})

    def test_voice_change(self):
        with TemporaryDirectory() as tmp:
            log = Path(tmp) / "orca.log"
            log.write_text("SPEECH OUTPUT: 'Cancel push button.' {}\n", encoding="utf-8")
            start = log.stat().st_size
            with log.open("a", encoding="utf-8") as stream:
                for text in ["Reply", "entry", "◐   Theme   F6", "button.",
                             "Simulate   →", "button.", "←   Prev", "button.", "Next   →", "button."]:
                    stream.write(f"00:01 - SPEECH OUTPUT: '{text}' {{'established': False}}\n")
            self.assertEqual(announced_controls(speech(log, start)),
                             {"Reply", "Theme", "Simulate", "Prev", "Next"})

    def test_reject_unrelated_or_incomplete_announcements(self):
        for lines in [["Cancel"], ["button."], ["Cancel", "tab", "button."],
                      ["Cancel", "", "button."], ["Reply", "button."],
                      ["Cancel", "entry"], ["Reply", "tab", "entry"],
                      ["Cancel this action", "button."], ["Unrelated Reply entry"]]:
            with self.subTest(lines=lines):
                self.assertFalse(announced_controls(lines))

    def test_do_not_pair_across_tabs(self):
        self.assertFalse(announced_controls(["Reply"]) | announced_controls(["entry"]))

    def test_ignore_voice_metadata(self):
        with TemporaryDirectory() as tmp:
            log = Path(tmp) / "orca.log"
            log.write_text("SPEECH OUTPUT: 'tab' {'name': 'Cancel button.'}\n"
                           "SPEECH OUTPUT: 'Cancel' {}\nSPEECH OUTPUT: malformed\n"
                           "SPEECH OUTPUT: 'button.' {}\n", encoding="utf-8")
            self.assertFalse(announced_controls(speech(log)))
