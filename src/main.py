#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AutoVideoCraft - 台本から動画を自動生成するアプリケーション

このモジュールは、AutoVideoCraftのメインエントリーポイントです。
コマンドラインインターフェースを起動します。
"""

import sys

import os
import sys
from pathlib import Path

# プロジェクトのルートディレクトリをPythonパスに追加
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def main():
    """メインエントリーポイント"""
    try:
        # コマンドラインインターフェースを実行
        from interfaces.cli import main as cli_main
        return cli_main()
    except KeyboardInterrupt:
        print("\n処理がユーザーによって中断されました。")
        return 1
    except Exception as e:
        print(f"エラーが発生しました: {e}", file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
