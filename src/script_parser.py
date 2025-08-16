# src/script_parser.py
from typing import Dict, List, Any, Optional, Tuple
import os
import re

class ScriptParser:
    """台本を解析するクラス"""
    
    def __init__(self):
        # デフォルトのスタイル設定
        self.default_style = {
            'font': 'Meiryo',
            'font_size': 48,
            'color': '#ffffff',
            'bg_color': 'transparent',
            'position': 'center',
            'align': 'center'
        }
        
        # スタイルタグの正規表現
        self.style_pattern = re.compile(
            r'<style[^>]*>([\s\S]*?)</style>', 
            re.IGNORECASE | re.MULTILINE
        )
        
        # セクションの正規表現
        self.section_pattern = re.compile(
            r'^##\s*(.+?)\s*$', 
            re.MULTILINE
        )
        
        # コマンドの正規表現
        self.command_pattern = re.compile(
            r'^@(\w+)(?:\s+(.+?))?$', 
            re.MULTILINE | re.IGNORECASE
        )
    
    def parse_style(self, style_text: str) -> Dict[str, Any]:
        """スタイルテキストを解析してスタイル辞書を返す
        
        Args:
            style_text (str): スタイル定義テキスト
            
        Returns:
            Dict[str, Any]: スタイル設定
        """
        style = self.default_style.copy()
        
        # スタイルプロパティを抽出
        for line in style_text.split('\n'):
            line = line.strip()
            if ':' in line:
                key, value = [x.strip() for x in line.split(':', 1)]
                style[key] = value.strip('"\'')
        
        return style
    
    def parse_commands(self, text: str) -> Tuple[str, List[Dict[str, Any]]]:
        """テキストからコマンドを抽出して処理する
        
        Args:
            text (str): 入力テキスト
            
        Returns:
            Tuple[str, List[Dict[str, Any]]]: (コマンドを除去したテキスト, コマンドのリスト)
        """
        commands = []
        lines = text.split('\n')
        result_lines = []
        
        for line in lines:
            # コマンド行かどうかチェック
            match = self.command_pattern.match(line)
            if match:
                cmd = match.group(1).lower()
                args = match.group(2) if match.group(2) else ''
                commands.append({'command': cmd, 'args': args})
            else:
                result_lines.append(line)
        
        return '\n'.join(result_lines), commands
    
    def parse_sections(self, text: str) -> List[Dict[str, Any]]:
        """テキストをセクションに分割する
        
        Args:
            text (str): 入力テキスト
            
        Returns:
            List[Dict[str, Any]]: セクションのリスト
        """
        sections = []
        current_section = {'title': '', 'content': ''}
        
        for line in text.split('\n'):
            # セクションヘッダー
            match = self.section_pattern.match(line)
            if match:
                if current_section['content'].strip():
                    sections.append(current_section)
                current_section = {'title': match.group(1), 'content': ''}
            else:
                current_section['content'] += line + '\n'
        # 最後のセクションを追加
        if current_section['content'].strip():
            sections.append(current_section)
        
        return sections
    
    def parse_script(self, script_path: str) -> Dict[str, Any]:
        """
        台本ファイルを解析する

        Args:
            script_path (str): 台本ファイルのパス

        Returns:
            Dict[str, Any]: 解析結果
        """
        try:
            with open(script_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # スタイル定義を抽出
            styles = {}
            style_matches = self.style_pattern.finditer(content)
            for match in style_matches:
                style_text = match.group(1)
                style_name = 'default'
                
                # スタイル名を抽出（例: <style name="title">）
                name_match = re.search(r'name\s*=\s*["\'](.+?)["\']', match.group(0))
                if name_match:
                    style_name = name_match.group(1)
                
                styles[style_name] = self.parse_style(style_text)
            
            # スタイル定義を削除
            content = self.style_pattern.sub('', content)
            
            # コマンドを抽出
            content, commands = self.parse_commands(content)
            
            # セクションに分割
            sections = self.parse_sections(content)
            
            return {
                'styles': styles,
                'sections': sections,
                'commands': commands,
                'raw_text': content.strip()
            }
            
        except FileNotFoundError:
            print(f"エラー: 台本ファイルが見つかりません: {script_path}")
            return None
        except Exception as e:
            print(f"台本の解析中にエラーが発生しました: {e}")
            import traceback
            traceback.print_exc()
            return None

# 後方互換性のための関数
def parse_script(script_path: str) -> Optional[str]:
    """
    台本ファイルからテキストを読み込む（後方互換性のための関数）

    Args:
        script_path (str): 台本ファイルのパス

    Returns:
        Optional[str]: 読み込んだテキスト全体（エラーの場合はNone）
    """
    try:
        with open(script_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"エラー: 台本ファイルが見つかりません: {script_path}")
        return None