# src/audio_generator.py
from gtts import gTTS
import os
from pydub import AudioSegment
from typing import Optional, Tuple
import tempfile

class AudioGenerator:
    """音声生成を管理するクラス"""
    
    def __init__(self, lang: str = 'ja', slow: bool = False):
        """
        初期化
        
        Args:
            lang (str): 言語コード（デフォルト: 'ja'）
            slow (bool): 読み上げ速度を遅くするかどうか
        """
        self.lang = lang
        self.slow = slow
    
    def create_audio(self, text: str, output_path: str) -> Tuple[bool, Optional[float]]:
        """
        テキストから音声ファイルを生成する

        Args:
            text (str): 音声に変換するテキスト
            output_path (str): 出力する音声ファイルのパス（.mp3または.wav）
            
        Returns:
            Tuple[bool, Optional[float]]: (成功フラグ, 音声の長さ（秒）)
        """
        try:
            # 出力ディレクトリが存在しない場合は作成
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # 一時ファイルを作成
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as temp_file:
                temp_path = temp_file.name
            
            # gTTSで音声を生成
            tts = gTTS(text=text, lang=self.lang, slow=self.slow)
            tts.save(temp_path)
            
            # 音声の長さを取得
            audio = AudioSegment.from_mp3(temp_path)
            duration_seconds = len(audio) / 1000.0  # ミリ秒から秒に変換
            
            # 出力形式に応じて変換
            if output_path.lower().endswith('.wav'):
                audio.export(output_path, format='wav')
            else:
                audio.export(output_path, format='mp3')
            
            # 一時ファイルを削除
            os.unlink(temp_path)
            
            print(f"音声ファイルを {output_path} に保存しました。（長さ: {duration_seconds:.2f}秒）")
            return True, duration_seconds
            
        except Exception as e:
            print(f"音声ファイルの生成中にエラーが発生しました: {e}")
            return False, None

def test_audio_generator():
    """音声生成のテスト用関数"""
    # 出力ディレクトリの準備
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output')
    os.makedirs(output_dir, exist_ok=True)
    
    # テスト用テキスト
    sample_text = "こんにちは、これはテスト用の音声です。AutoVideoCraftプロジェクトで生成されました。"
    
    # 音声生成の実行
    audio_gen = AudioGenerator(lang='ja', slow=False)
    audio_path = os.path.join(output_dir, "test_audio.mp3")
    success, duration = audio_gen.create_audio(sample_text, audio_path)
    
    if success:
        print(f"音声生成に成功しました。長さ: {duration:.2f}秒")
    else:
        print("音声生成に失敗しました。")

if __name__ == '__main__':
    test_audio_generator()