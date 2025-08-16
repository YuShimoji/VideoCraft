# src/video_composer.py
from moviepy.editor import ColorClip, TextClip, CompositeVideoClip, AudioFileClip, concatenate_videoclips
from moviepy.config import change_settings
from typing import Optional, List, Tuple, Dict, Any, Union
import os
import tempfile
from pathlib import Path

class VideoComposer:
    """動画を合成するクラス"""
    
    def __init__(self, width: int = 1920, height: int = 1080, bg_color: str = 'black', 
                 font: str = 'Arial', font_size: int = 70, font_color: str = 'white'):
        """
        初期化
        
        Args:
            width (int): 動画の幅
            height (int): 動画の高さ
            bg_color (str): 背景色
            font (str): フォント名
            font_size (int): フォントサイズ
            font_color (str): フォントの色
        """
        self.screen_size = (width, height)
        self.bg_color = bg_color
        self.font = font
        self.font_size = font_size
        self.font_color = font_color
        
        # ImageMagickのパスを設定
        self._setup_imagemagick()
    
    def _setup_imagemagick(self):
        """ImageMagickの設定を行う"""
        # 一般的なImageMagickのパスをチェック
        possible_paths = [
            r"C:\\Program Files\\ImageMagick-7.1.2-Q16-HDRI\\magick.exe",
            r"C:\\Program Files\\ImageMagick-7.1.2-Q16\\magick.exe",
            r"C:\\Program Files\\ImageMagick\\magick.exe"
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                try:
                    change_settings({"IMAGEMAGICK_BINARY": path})
                    print(f"ImageMagickのパスを設定しました: {path}")
                    return
                except Exception as e:
                    print(f"ImageMagickのパス設定でエラー ({path}): {e}")
        
        print("警告: ImageMagickが見つかりません。テキストレンダリングが正しく動作しない可能性があります。")
    
    def create_text_clip(self, text: str, duration: float, position: str = 'center', 
                        font: Optional[str] = None, font_size: Optional[int] = None, 
                        color: Optional[str] = None, **kwargs) -> TextClip:
        """
        テキストクリップを作成する
        
        Args:
            text (str): 表示するテキスト
            duration (float): 表示時間（秒）
            position (str): テキストの位置 ('center', 'top', 'bottom' など)
            font (str, optional): フォント名
            font_size (int, optional): フォントサイズ
            color (str, optional): フォントの色
            **kwargs: TextClipに渡す追加の引数
            
        Returns:
            TextClip: 作成されたテキストクリップ
        """
        font = font or self.font
        font_size = font_size or self.font_size
        color = color or self.font_color
        
        try:
            txt_clip = TextClip(
                text, 
                fontsize=font_size, 
                color=color, 
                font=font,
                method='caption',  # 自動改行を有効化
                size=(self.screen_size[0] * 0.9, None),  # 画面幅の90%に制限
                **kwargs
            )
        except Exception as e:
            print(f"フォント '{font}' の読み込みに失敗しました。デフォルトフォントを使用します。エラー: {e}")
            txt_clip = TextClip(
                text, 
                fontsize=font_size, 
                color=color,
                method='caption',
                size=(self.screen_size[0] * 0.9, None)
            )
        
        # テキストを中央に配置
        txt_clip = txt_clip.set_position(position).set_duration(duration)
        return txt_clip
    
    def create_background_clip(self, duration: float, color: Optional[str] = None, 
                             size: Optional[Tuple[int, int]] = None) -> ColorClip:
        """
        背景クリップを作成する
        
        Args:
            duration (float): 表示時間（秒）
            color (str, optional): 背景色
            size (tuple, optional): サイズ (幅, 高さ)
            
        Returns:
            ColorClip: 作成された背景クリップ
        """
        color = color or self.bg_color
        size = size or self.screen_size
        return ColorClip(size=size, color=color, duration=duration)
    
    def create_video_with_audio(self, text: str, audio_path: str, output_path: str, 
                              **text_kwargs) -> bool:
        """
        テキストと音声から動画を生成する
        
        Args:
            text (str): 表示するテキスト
            audio_path (str): 音声ファイルのパス
            output_path (str): 出力する動画ファイルのパス
            **text_kwargs: create_text_clipに渡す追加の引数
            
        Returns:
            bool: 成功したかどうか
        """
        try:
            # 出力ディレクトリが存在しない場合は作成
            os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
            
            # 音声ファイルを読み込み
            audio = AudioFileClip(audio_path)
            duration = audio.duration
            
            # 背景とテキストクリップを作成
            bg_clip = self.create_background_clip(duration)
            txt_clip = self.create_text_clip(text, duration, **text_kwargs)
            
            # 合成
            final_clip = CompositeVideoClip([bg_clip, txt_clip])
            final_clip = final_clip.set_audio(audio)
            
            # 動画を書き出し
            final_clip.write_videofile(
                output_path, 
                fps=24, 
                codec='libx264', 
                audio_codec='aac',
                temp_audiofile=os.path.join(tempfile.gettempdir(), 'temp_audio.m4a'),
                remove_temp=True
            )
            
            print(f"動画を {output_path} に保存しました。（長さ: {duration:.2f}秒）")
            return True
            
        except Exception as e:
            print(f"動画の生成中にエラーが発生しました: {e}")
            return False

def test_video_composer():
    """動画生成のテスト用関数"""
    # 出力ディレクトリの準備
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output')
    os.makedirs(output_dir, exist_ok=True)
    
    # テスト用テキストと音声
    sample_text = "こんにちは、これはテスト用の動画です。AutoVideoCraftプロジェクトで生成されました。"
    audio_path = os.path.join(output_dir, "test_audio.mp3")
    output_path = os.path.join(output_dir, "test_video.mp4")
    
    # 音声が存在しない場合は作成
    if not os.path.exists(audio_path):
        from audio_generator import AudioGenerator
        audio_gen = AudioGenerator(lang='ja', slow=False)
        audio_gen.create_audio(sample_text, audio_path)
    
    # 動画生成の実行
    composer = VideoComposer(
        width=1280,
        height=720,
        bg_color='#1a1a2e',  # ダークブルー
        font='Meiryo',
        font_size=48,
        font_color='#ffffff'  # 白
    )
    
    success = composer.create_video_with_audio(
        text=sample_text,
        audio_path=audio_path,
        output_path=output_path,
        position='center',
        font_size=48
    )
    
    if success:
        print(f"動画生成に成功しました: {output_path}")
    else:
        print("動画生成に失敗しました。")

if __name__ == '__main__':
    test_video_composer()