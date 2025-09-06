"""Application bootstrap for the wxPython version of Ready.

This module provides :class:`ReadyApp` which mirrors the behaviour of the
C++ ``MyApp`` class found in ``src/gui/app.cpp``.  Only a tiny subset of the
original functionality is implemented; the goal of this module is to provide
an initial working skeleton that can be extended to match the features of the
original wxWidgets application.
"""

from __future__ import annotations

import wx

from .frame import ReadyFrame


class ReadyApp(wx.App):
    """Minimal wxPython application.

    The class creates a :class:`ReadyFrame` on startup and shows it.  Further
    application wide initialisation from the C++ version can be added here as
    the port progresses.
    """

    def OnInit(self) -> bool:  # type: ignore[override]
        self.SetAppName("Ready")
        self.frame = ReadyFrame(None, title="Ready")
        self.frame.Show(True)
        self.SetTopWindow(self.frame)
        return True


def main() -> None:
    """Convenience wrapper used by ``python -m`` execution."""

    app = ReadyApp(False)
    app.MainLoop()


if __name__ == "__main__":
    main()