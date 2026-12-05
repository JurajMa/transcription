import threading
import unittest
from unittest.mock import Mock
from desktop import DesktopController


class RecordingIndicatorTests(unittest.TestCase):
    def controller(self):
        controller = DesktopController.__new__(DesktopController)
        controller._lock = threading.Lock()
        controller._hotkey_state = 'recording'
        controller._indicator_recording_id = None
        controller._indicator = Mock()
        controller._evaluate_js = Mock()
        return controller

    def test_silence_and_recovery(self):
        controller = self.controller()
        controller.recording_monitor_start(1, True)
        controller.recording_monitor_signal(1, True)
        controller._indicator.show_silent.assert_called_once()
        controller.recording_monitor_signal(1, False)
        self.assertEqual(controller._indicator.show_recording.call_count, 2)
        controller.recording_monitor_stop(1)
        controller._indicator.hide.assert_called_once()
        controller.recording_monitor_signal(1, True)
        controller._indicator.show_silent.assert_called_once()

    def test_old_session_cannot_replace_new_indicator(self):
        controller = self.controller()
        controller.recording_monitor_start(1, True)
        controller.recording_monitor_start(2, True)
        controller.recording_monitor_signal(1, True)
        controller.recording_monitor_stop(1)
        controller._indicator.show_silent.assert_not_called()
        controller._indicator.hide.assert_not_called()

    def test_late_stop_cannot_hide_completion(self):
        controller = self.controller()
        controller.recording_monitor_start(1, True)
        controller.on_hotkey_transcription_success()
        controller.recording_monitor_stop(1)
        controller.recording_monitor_signal(1, True)
        controller._indicator.hide.assert_not_called()
        controller._indicator.show_silent.assert_not_called()

    def test_stale_start_after_stop_is_ignored(self):
        controller = self.controller()
        controller._hotkey_state = 'processing'
        controller.recording_monitor_start(1, True)
        controller._indicator.show_recording.assert_not_called()

    def test_manual_recording_uses_same_indicator(self):
        controller = self.controller()
        controller._hotkey_state = 'idle'
        controller.recording_monitor_start(1, False)
        controller.recording_monitor_signal(1, True)
        controller._indicator.show_silent.assert_called_once()
