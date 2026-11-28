#!/usr/bin/env python3
"""Sm4shEasyStageEditor: the window. python editor.py [--project FOLDER [--clone NAME | --vanilla NAME]]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == '__main__':
    try:
        from sm4sheasystageeditor.gui.app import main
    except ImportError as e:
        sys.stderr.write('Sm4shEasyStageEditor needs PySide6, moderngl, numpy and Pillow (run setup.bat, or '
                         'pip install -r requirements.txt): %s\n' % e)
        sys.exit(1)
    sys.exit(main())
