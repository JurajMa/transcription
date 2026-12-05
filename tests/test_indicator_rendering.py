import queue
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
from desktop import _indicator_process_main


class IndicatorRenderingTests(unittest.TestCase):
    def test_silent_symbol_is_persistent_and_has_no_text(self):
        pending = {}
        cancelled = []
        root = Mock()
        root.winfo_screenwidth.return_value = 1920
        root.winfo_screenheight.return_value = 1080
        next_id = iter(range(100))
        def after(delay, callback):
            timer = next(next_id)
            pending[timer] = (delay, callback)
            return timer
        def cancel(timer):
            cancelled.append(timer)
            pending.pop(timer, None)
        root.after.side_effect = after
        root.after_cancel.side_effect = cancel
        drawings = []
        canvas = Mock()
        canvas.delete.side_effect = lambda *_: drawings.clear()
        for name in ['create_line', 'create_arc', 'create_oval', 'create_text']:
            getattr(canvas, name).side_effect = lambda *a, kind=name, **kw: drawings.append(kind)
        tkinter = SimpleNamespace(Tk=lambda: root, Frame=Mock(), Canvas=lambda *a, **kw: canvas,
                                  ROUND='round', ARC='arc')
        commands = queue.Queue()
        for command in ['success', 'recording', 'silent']:
            commands.put((command, None))
        with patch.dict('sys.modules', {'tkinter': tkinter}):
            _indicator_process_main(commands)
        self.assertEqual(len(cancelled), 2) # Old completion and dot timers cancelled.
        self.assertNotIn('create_text', drawings)
        self.assertEqual(drawings, ['create_oval'] * 3)
        self.assertEqual([delay for delay, callback in pending.values()], [80])
        # Recovering starts exactly one flash timer, with no old hide timer.
        commands.put(('recording', None))
        timer, (_, callback) = next(iter(pending.items()))
        pending.pop(timer)
        callback()
        self.assertEqual(sorted(delay for delay, _ in pending.values()), [80, 420])
        self.assertEqual(drawings, ['create_oval'])
