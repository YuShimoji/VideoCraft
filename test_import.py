# test_import.py
try:
    from moviepy.editor import TextClip
    print("moviepy.editorのインポートに成功しました！")
except ImportError as e:
    print(f"インポートに失敗しました: {e}")
    import sys
    print("\n--- Python環境情報 ---")
    print("実行パス:", sys.executable)
    print("モジュール検索パス:", sys.path)