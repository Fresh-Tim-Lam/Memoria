"""Black-screen regression tests for pywebview frameless setup (rev68).

Root cause: pywebview runs ``start(func)`` on a background thread; the frameless
WinForms work used to run directly there and could deadlock the UI thread.  The
shell must BeginInvoke WinForms work to the UI thread, fail-open to a titled
window on any dispatch/step error, and never block startup.
"""

from __future__ import annotations

import threading
import time
from types import SimpleNamespace

import pytest

from memoria.app.shell import pywebview as shell


class FakeUser32:
    def __init__(self):
        self.calls = []
        self.threads = []
        self.style = 0x80000000  # WS_POPUP
        self._install("GetWindowLongW")
        self._install("SetWindowLongW")
        self._install("SetWindowPos")
        self._install("SetWindowLongPtrW")

    def _install(self, name):
        def fn(*args):
            self.calls.append((name, args))
            self.threads.append((name, threading.get_ident()))
            if name == "GetWindowLongW":
                return self.style
            if name == "SetWindowLongW":
                return self.style
            if name == "SetWindowPos":
                return 1
            if name == "SetWindowLongPtrW":
                return 0
            return 0

        setattr(self, name, fn)


class FakeNative:
    def __init__(self, *, execute=True, begin_raises=False, invoke_required=True):
        self.Handle = SimpleNamespace(ToInt64=lambda: 0x1234)
        self.InvokeRequired = invoke_required
        self.MinimizeBox = False
        self.MaximizeBox = False
        self.execute = execute
        self.begin_raises = begin_raises
        self.begin_threads = []
        self.set_minmax_threads = []

    def BeginInvoke(self, delegate):
        self.begin_threads.append(threading.get_ident())
        if self.begin_raises:
            raise RuntimeError("BeginInvoke failed")
        if self.execute:
            t = threading.Thread(target=delegate, name="fake-winforms-ui", daemon=True)
            t.start()
            t.join(2.0)

    def _record_minmax(self):
        self.set_minmax_threads.append(threading.get_ident())

    def __setattr__(self, name, value):
        if name in ("MinimizeBox", "MaximizeBox") and hasattr(self, "set_minmax_threads"):
            self.set_minmax_threads.append(threading.get_ident())
        object.__setattr__(self, name, value)


class FakeWindow:
    def __init__(self, native):
        self.native = native


@pytest.fixture
def shell_env(monkeypatch):
    lines: list[str] = []
    monkeypatch.setattr(shell, "_diag", lambda line: lines.append(line))
    monkeypatch.setattr(shell, "_post_launch_log", lambda stage: lines.append(f"post_launch:{stage}"))
    monkeypatch.setattr(shell, "_disable_browser_accelerator_keys", lambda window: None)
    monkeypatch.setattr(shell, "_ensure_window_visible", lambda window, attempts=40: None)
    monkeypatch.setattr(shell, "_make_ui_delegate", lambda callback: callback)
    return lines


@pytest.fixture
def fake_win32(monkeypatch):
    user32 = FakeUser32()
    monkeypatch.setattr(shell, "_win_user32", lambda: user32)

    import memoria.app.window_win32 as window_win32

    threads = {"subclass": [], "corners": []}
    monkeypatch.setattr(
        window_win32,
        "subclass_nccalcsize",
        lambda window: threads["subclass"].append(threading.get_ident()) or True,
    )
    monkeypatch.setattr(
        window_win32,
        "enable_rounded_corners",
        lambda window: threads["corners"].append(threading.get_ident()) or True,
    )
    return SimpleNamespace(user32=user32, threads=threads)


def test_post_launch_dispatches_frameless_via_begin_invoke(shell_env, fake_win32):
    native = FakeNative(execute=True)
    caller = threading.get_ident()
    shell._post_launch(FakeWindow(native), True, dispatch_timeout_s=1.0)

    assert len(native.begin_threads) == 1, "后台 post_launch 必须调用 BeginInvoke 投递 UI 线程"
    assert native.begin_threads[0] == caller
    assert native.set_minmax_threads and all(
        tid != caller for tid in native.set_minmax_threads
    ), "MinimizeBox/MaximizeBox 必须在 UI 线程（BeginInvoke 回调）执行"
    assert fake_win32.threads["subclass"] and all(
        tid != caller for tid in fake_win32.threads["subclass"]
    )
    assert fake_win32.threads["corners"] and all(
        tid != caller for tid in fake_win32.threads["corners"]
    )
    setpos_threads = [tid for name, tid in fake_win32.user32.threads
                      if name in ("SetWindowLongW", "SetWindowPos")]
    assert setpos_threads and all(tid != caller for tid in setpos_threads)

    # required step-level diag order
    lines = shell_env
    j = lambda s: next(i for i, line in enumerate(lines) if line.startswith(s))
    assert j("post_launch:after_disable_keys") < j("begin_invoke")
    assert j("begin_invoke") < j("apply_frameless:start")
    assert j("step:minmax") < j("step:subclass") < j("step:setpos")
    assert j("step:setpos") < j("apply_frameless:done")
    assert not any("fail-open" in line for line in lines)


def test_post_launch_begin_invoke_failure_fails_open(shell_env, monkeypatch):
    native = FakeNative(begin_raises=True)
    applied = []
    restored = []
    monkeypatch.setattr(shell, "_apply_frameless_native", lambda window: applied.append(threading.get_ident()))
    monkeypatch.setattr(shell, "_restore_native_titlebar", lambda window: restored.append(True) or True)

    shell._post_launch(FakeWindow(native), True, dispatch_timeout_s=0.2)

    assert not applied, "BeginInvoke 失败时不得在后台线程直接改造"
    assert restored, "fail-open 必须恢复有标题栏窗口"
    assert any("begin_invoke failed" in line for line in shell_env)
    assert any("frameless:fail-open" in line for line in shell_env)


def test_post_launch_timeout_fails_open_without_blocking(shell_env, monkeypatch):
    native = FakeNative(execute=False)  # BeginInvoke 受理但 UI 回调永不执行
    applied = []
    restored = []
    monkeypatch.setattr(shell, "_apply_frameless_native", lambda window: applied.append(True))
    monkeypatch.setattr(shell, "_restore_native_titlebar", lambda window: restored.append(True) or True)

    t0 = time.monotonic()
    shell._post_launch(FakeWindow(native), True, dispatch_timeout_s=0.05)
    elapsed = time.monotonic() - t0

    assert elapsed < 0.8, f"超时 fail-open 不得阻塞启动（耗时 {elapsed:.2f}s）"
    assert not applied
    assert restored
    assert any("begin_invoke timeout" in line for line in shell_env)
    assert any("frameless:fail-open reason=begin-invoke-timeout" in line for line in shell_env)


def test_post_launch_ui_callback_exception_fails_open(shell_env, monkeypatch):
    native = FakeNative(execute=True)
    restored = []
    monkeypatch.setattr(
        shell,
        "_apply_frameless_native",
        lambda window: (_ for _ in ()).throw(RuntimeError("winforms boom")),
    )
    monkeypatch.setattr(shell, "_restore_native_titlebar", lambda window: restored.append(True) or True)

    shell._post_launch(FakeWindow(native), True, dispatch_timeout_s=1.0)

    assert restored, "UI 回调异常也必须 fail-open"
    assert any("ui-exception" in line and "fail-open" in line for line in shell_env)
    assert any("after_frameless_fail_open" in line for line in shell_env)


def test_post_launch_committed_step_failure_fails_open(shell_env, fake_win32, monkeypatch):
    native = FakeNative(execute=True)
    restored = []
    monkeypatch.setattr(
        fake_win32.user32,
        "SetWindowPos",
        lambda *args: (_ for _ in ()).throw(RuntimeError("setpos boom")),
    )
    monkeypatch.setattr(shell, "_restore_native_titlebar", lambda window: restored.append(True) or True)

    shell._post_launch(FakeWindow(native), True, dispatch_timeout_s=1.0)

    assert restored
    assert any("step:setpos fail" in line for line in shell_env)
    assert any("fail-open" in line for line in shell_env)


def test_restore_native_titlebar_removes_subclass_and_restores_caption(fake_win32, monkeypatch):
    import memoria.app.window_win32 as window_win32

    old_proc = 0x1111
    window_win32._WNDPROC_CALLBACKS[0x1234] = (old_proc, lambda *a: 0)
    native = FakeNative()
    assert shell._restore_native_titlebar(FakeWindow(native)) is True
    assert 0x1234 not in window_win32._WNDPROC_CALLBACKS
    ptr_calls = [args for name, args in fake_win32.user32.calls if name == "SetWindowLongPtrW"]
    assert ptr_calls and ptr_calls[-1][2] == old_proc
    style_args = [args for name, args in fake_win32.user32.calls if name == "SetWindowLongW"]
    new_style = style_args[-1][2]
    assert new_style & 0x00C00000, "fail-open 样式必须保留 WS_CAPTION"
    assert not (new_style & 0x80000000), "fail-open 必须清除 WS_POPUP"
    setpos_calls = [args for name, args in fake_win32.user32.calls if name == "SetWindowPos"]
    assert setpos_calls and (setpos_calls[-1][-1] & 0x4000), "恢复标题栏样式使用异步 SetWindowPos"
