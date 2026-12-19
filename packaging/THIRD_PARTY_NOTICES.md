# Desktop distribution notices

HypeRate addon and installer code is MIT licensed; see LICENSE.

Standalone desktop downloads include CPython, Tcl/Tk and the PyInstaller
bootloader. Python and Tcl/Tk are used under their respective permissive
licenses. PyInstaller's GPL license includes an exception permitting the
distribution of bundled applications under their own license. Build-time
Pillow creates the application icons and is not imported by the application.

License texts are collected into the bundled `licenses` directory when building:

- CPython: https://github.com/python/cpython/blob/3.12/LICENSE
- Tcl: https://github.com/tcltk/tcl/blob/core-8-6-branch/license.terms
- Tk: https://github.com/tcltk/tk/blob/core-8-6-branch/license.terms
- PyInstaller: https://github.com/pyinstaller/pyinstaller/blob/develop/COPYING.txt
- Pillow: https://github.com/python-pillow/Pillow/blob/main/LICENSE

Linux AppImages also carry the AppImage runtime, distributed by the AppImage
project; see https://github.com/AppImage/type2-runtime and its license.
Operating-system libraries that are not bundled remain system dependencies.

The public HypeRate application key is intentionally included for ID-only setup.
No personal ID or recorded heart-rate data is bundled.
