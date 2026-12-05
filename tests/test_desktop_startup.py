import threading
import unittest
from unittest.mock import Mock
from desktop import DesktopController


class StartupTests(unittest.TestCase):
    def controller(self):
        controller = DesktopController.__new__(DesktopController)
        controller._window = Mock()
        controller._enabled = True
        controller._hotkey_registered = True
        controller._startup_complete = threading.Event()
        controller._show_tray = Mock(return_value=True)
        return controller

    def test_hide_only_when_ready(self):
        controller = self.controller()
        self.assertTrue(controller.finish_startup(True))
        controller._window.hide.assert_called_once()
        controller._window.show.assert_not_called()
        self.assertTrue(controller._startup_complete.is_set())

    def test_failure_keeps_window_available(self):
        for failure in ['disabled', 'unregistered', 'tray']:
            controller = self.controller()
            if failure == 'disabled': controller._enabled = False
            if failure == 'unregistered': controller._hotkey_registered = False
            if failure == 'tray': controller._show_tray.return_value = False
            self.assertFalse(controller.finish_startup(True))
            controller._window.show.assert_called_once()
            controller._window.hide.assert_not_called()

    def test_registration_conflict(self):
        controller = self.controller()
        controller._hotkey_registered = False
        user32 = Mock()
        user32.RegisterHotKey.return_value = False
        controller._set_hotkey_registration(user32, True)
        self.assertFalse(controller._hotkey_registered)

    def test_script_failure_fallback(self):
        controller = self.controller()
        controller._startup_complete = Mock()
        controller._startup_complete.wait.return_value = False
        controller._running = True
        controller.startup_fallback()
        controller._window.show.assert_called_once()
