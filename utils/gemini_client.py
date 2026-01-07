"""
Gemini API クライアントモジュール
画像群を送信してMarkdownログを生成する
"""
import os
import re
import shutil
import time
import json
from pathlib import Path
from typing import List, Optional, Tuple
from datetime import datetime
import google.generativeai as genai
from google.api_core import exceptions as google_exceptions

import config
from utils.logger import setup_logger, log_error_code

logger = setup_logger(__name__)


class GeminiClient:
    """Gemini API クライアントクラス"""
    
    def __init__(self, api_key: str):
        """
        初期化
        
        Args:
            api_key: Gemini APIキー
        """
        if not api_key:
            log_error_code(logger, "E001", "APIキーが設定されていません")
            raise ValueError("GOOGLE_API_KEY is not set")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(config.GEMINI_MODEL)
        logger.info(f"Gemini API initialized with model: {config.GEMINI_MODEL}")
    
    def generate_log(
        self,
        image_paths: List[Path],
        output_path: Path
    ) -> Tuple[bool, Optional[str]]:
        """
        画像群からMarkdownログを生成する（v1.4拡張）
        
        Args:
            image_paths: 画像ファイルのパスリスト
            output_path: 出力先のパス（v1.4では使用せず、セッションディレクトリから生成）
            
        Returns:
            (成功フラグ, エラーメッセージ)
        """
        if not image_paths:
            logger.warning("No images to process")
            return False, "No images provided"
        
        logger.info(f"Processing {len(image_paths)} images...")
        
        try:
            # 画像データを読み込む
            images_data = []
            for idx, img_path in enumerate(image_paths, 1):
                try:
                    with open(img_path, 'rb') as f:
                        image_data = f.read()
                    
                    # メタデータを取得
                    timestamp = self._extract_timestamp_from_path(img_path)
                    
                    # JSONメタデータファイルを読み込み
                    metadata_path = img_path.with_suffix('.json')
                    event_info = None
                    annotated_image_data = None
                    annotated_image_path = None
                    
                    if metadata_path.exists():
                        try:
                            with open(metadata_path, 'r', encoding='utf-8') as f:
                                event_info = json.load(f)
                            
                            # アノテーション画像がある場合は読み込む（v1.3+）
                            if event_info and event_info.get('annotated_image'):
                                annotated_path = Path(event_info['annotated_image'])
                                if annotated_path.exists():
                                    with open(annotated_path, 'rb') as f:
                                        annotated_image_data = f.read()
                                    annotated_image_path = annotated_path
                                    logger.debug(f"Loaded annotated image: {annotated_path.name}")
                                    
                        except Exception as e:
                            logger.debug(f"Failed to load metadata for {img_path.name}: {e}")
                    
                    images_data.append({
                        'data': image_data,
                        'timestamp': timestamp,
                        'filename': img_path.name,
                        'index': idx,
                        'event_info': event_info,
                        'annotated_data': annotated_image_data,
                        'original_path': img_path,
                        'annotated_path': annotated_image_path
                    })
                    
                    logger.debug(f"Loaded image {idx}/{len(image_paths)}: {img_path.name}")
                    
                except Exception as e:
                    log_error_code(logger, "E006", f"{img_path.name}: {e}")
                    continue
            
            if not images_data:
                return False, "Failed to load any images"
            
            # プロンプトを生成
            prompt = self._create_prompt(images_data)
            
            # APIリクエストを送信（リトライ付き）
            response_text = self._send_request_with_retry(images_data, prompt)
            
            if response_text is None:
                return False, "API request failed after retries"
            
            # v1.4: ログディレクトリ構造を作成
            # output_pathから親ディレクトリ（logs/）を取得し、タイムスタンプディレクトリを作成
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_dir = output_path.parent / timestamp
            images_dir = log_dir / "images"
            
            # ディレクトリを作成
            log_dir.mkdir(parents=True, exist_ok=True)
            images_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created log directory: {log_dir}")
            
            # v1.4: 画像をコピー（annotated画像を優先）
            copied_images = self._copy_images_to_log_dir(images_data, images_dir)
            
            # v1.4: Markdown内の画像参照を相対パスに変換
            markdown_content = self._convert_image_references(response_text, copied_images)
            
            # Markdownファイルとして保存
            final_output_path = log_dir / "work_log.md"
            with open(final_output_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            
            logger.info(f"✅ Log generated: {final_output_path}")
            return True, None
            
        except Exception as e:
            logger.error(f"Log generation failed: {e}", exc_info=True)
            return False, str(e)
    
    def _create_prompt(self, images_data: List[dict]) -> str:
        """
        システムプロンプトを生成する
        
        Args:
            images_data: 画像データのリスト
            
        Returns:
            プロンプト文字列
        """
        # タイムスタンプとイベント情報を含む説明を生成
        image_details = []
        for img in images_data:
            detail = f"- {img['filename']}: {img['timestamp']}"
            
            # イベント情報を追加
            if img.get('event_info'):
                event = img['event_info']
                event_type = event.get('event_type', 'unknown')
                
                if event_type == 'keyboard' and 'key' in event:
                    key_name = event['key']
                    is_shortcut = event.get('is_shortcut', False)
                    modifiers = event.get('modifiers', [])
                    
                    # ショートカットキーかどうかを明示
                    if is_shortcut:
                        detail += f" [Shortcut: {key_name}]"
                    else:
                        detail += f" [Key: {key_name}]"
                    
                elif event_type == 'mouse':
                    button = event.get('button', 'left')
                    x = event.get('mouse_x', 0)
                    y = event.get('mouse_y', 0)
                    modifiers = event.get('modifiers', [])
                    
                    # 修飾キー付きクリックの表示（v1.3+）
                    if modifiers:
                        mod_str = '+'.join([m.capitalize() for m in modifiers])
                    # 修飾キー付きクリックの表示（v1.3+）
                    if modifiers:
                        mod_str = '+'.join([m.capitalize() for m in modifiers])
                        detail += f" [Click: {mod_str}+{button} at ({x}, {y})]"  
                    else:
                        detail += f" [Click: {button} at ({x}, {y})]"
                    
                    # アノテーション画像がある場合は注記（v1.3+）
                    if img.get('annotated_data'):
                        detail += " (※次の画像でクリック位置を可視化)"
            
            image_details.append(detail)
        
        timestamp_info = "\n".join(image_details)
        
        prompt = f"""あなたは優秀なテクニカルライターです。
提供された画像と時刻データ、そして各スクリーンショット撮影時のキー操作やマウスクリック情報に基づき、エンジニアの作業ログを作成してください。

## 画像と時刻・操作の対応
{timestamp_info}

注: [Shortcut: Ctrl+S] のように表記されているものはキーボードショートカットです。
    [Key: Enter] のように表記されているものは単独の特殊キー操作です。
    [Click: Ctrl+left at (x, y)] のように表記されているものは修飾キー付きクリックです。
    「※次の画像でクリック位置を可視化」とある場合、その次の画像は元画像にクリック位置を示す円を描画したものです（左クリック=青、右クリック=赤、中クリック=緑）。

## 出力形式
以下の構造でMarkdown形式のログを作成してください：

1. **作業概要**
   - ゴールと全体の所要時間

2. **最短手順 (Happy Path)**
   - 成功に至る手順のみをタイムスタンプ付きで記述
   - 各ステップには必ず対応する画像の参照を含めること
   - 画像参照は `![操作の説明](images/img_0001.jpg)` のようなMarkdown形式で記述すること
   - 画像番号は1から始まる連番（img_0001.jpg, img_0002.jpg, ...）
   - ショートカットキー操作（例: Ctrl+S で保存）や特殊キー操作（例: Enter で確定）も明記すること

3. **トラブルシューティング**
   - 直面したエラー内容とその解決策
   - エラー発生時刻と解決時刻を明記
   - 該当する画像がある場合は必ず参照すること

4. **参照資料**
   - 画面上に表示されていたドキュメントやWebサイトのURL等

## 画像参照の重要な注意事項
- 画像は必ず `![説明文](images/img_XXXX.jpg)` 形式で参照してください
- 画像番号は4桁のゼロパディング（0001, 0002, ...）で指定してください
- 各操作ステップには必ず対応する画像を含めてください
- 画像の説明文は具体的な操作内容を記述してください

## 制約事項
- 各ステップには必ず対応する画像の参照と時刻を含めること
- 画像から確証が得られない情報は推測で書かず「不明」とすること
- 機密情報（パスワード、トークン等）が画面に表示されている場合は `[機密情報]` と置換すること
- タイムスタンプは `[HH:MM:SS]` 形式で記載すること

それでは、作業ログを作成してください。"""
        
        return prompt
    
    def _send_request_with_retry(
        self,
        images_data: List[dict],
        prompt: str
    ) -> Optional[str]:
        """
        リトライ機能付きでAPIリクエストを送信する
        
        Args:
            images_data: 画像データのリスト
            prompt: プロンプト
            
        Returns:
            レスポンステキスト、失敗時はNone
        """
        for attempt in range(config.MAX_RETRY):
            try:
                logger.info(f"Sending request to Gemini API (attempt {attempt + 1}/{config.MAX_RETRY})...")
                
                # コンテンツを準備
                contents = [prompt]
                
                # 画像を追加（元画像とアノテーション画像）
                for img_data in images_data:
                    # 元画像
                    contents.append({
                        'mime_type': 'image/jpeg',
                        'data': img_data['data']
                    })
                    
                    # アノテーション画像がある場合は追加（v1.3+）
                    if img_data.get('annotated_data'):
                        contents.append({
                            'mime_type': 'image/jpeg',
                            'data': img_data['annotated_data']
                        })
                
                # APIリクエスト
                response = self.model.generate_content(contents)
                
                if response.text:
                    logger.info("API request successful")
                    return response.text
                else:
                    logger.warning("API returned empty response")
                    
            except google_exceptions.ResourceExhausted as e:
                log_error_code(logger, "E003", str(e))
                if attempt < config.MAX_RETRY - 1:
                    delay = self._calculate_backoff_delay(attempt)
                    logger.info(f"Rate limit exceeded. Retrying in {delay}s...")
                    time.sleep(delay)
                else:
                    logger.error("Max retries reached for rate limit")
                    return None
                    
            except google_exceptions.GoogleAPIError as e:
                log_error_code(logger, "E002", str(e))
                if attempt < config.MAX_RETRY - 1:
                    delay = self._calculate_backoff_delay(attempt)
                    logger.warning(f"API error. Retrying in {delay}s...")
                    time.sleep(delay)
                else:
                    logger.error("Max retries reached for API error")
                    return None
                    
            except Exception as e:
                logger.error(f"Unexpected error: {e}", exc_info=True)
                if attempt < config.MAX_RETRY - 1:
                    delay = self._calculate_backoff_delay(attempt)
                    logger.warning(f"Retrying in {delay}s...")
                    time.sleep(delay)
                else:
                    return None
        
        return None
    
    def _calculate_backoff_delay(self, attempt: int) -> float:
        """
        指数バックオフの遅延時間を計算する
        
        Args:
            attempt: 試行回数（0始まり）
            
        Returns:
            遅延時間（秒）
        """
        return config.RETRY_BASE_DELAY * (2 ** attempt)
    
    def _extract_timestamp_from_path(self, path: Path) -> str:
        """
        ファイルパスから時刻情報を抽出する
        
        Args:
            path: ファイルパス
            
        Returns:
            時刻文字列（HH:MM:SS形式）
        """
        try:
            # ファイルの更新時刻を取得
            mtime = path.stat().st_mtime
            dt = datetime.fromtimestamp(mtime)
            return dt.strftime("%H:%M:%S")
        except:
            return "00:00:00"
    
    def _copy_images_to_log_dir(
        self,
        images_data: List[dict],
        images_dir: Path
    ) -> dict:
        """
        画像をログディレクトリにコピーする（v1.4+）
        annotated画像がある場合はそちらを優先してコピー
        
        Args:
            images_data: 画像データのリスト
            images_dir: コピー先のディレクトリ
            
        Returns:
            コピーされた画像のマッピング {元のファイル名: コピー後のファイル名}
        """
        copied_images = {}
        
        for img_data in images_data:
            original_path = img_data['original_path']
            annotated_path = img_data.get('annotated_path')
            
            # コピー元を決定（annotated画像があればそちらを優先）
            if annotated_path and annotated_path.exists():
                source_path = annotated_path
                logger.debug(f"Using annotated image: {annotated_path.name}")
            else:
                source_path = original_path
                logger.debug(f"Using original image: {original_path.name}")
            
            # コピー先のファイル名を生成（img_XXXX.jpg形式）
            dest_filename = original_path.name  # img_0001.jpg
            dest_path = images_dir / dest_filename
            
            # 画像をコピー
            try:
                shutil.copy2(source_path, dest_path)
                copied_images[original_path.name] = dest_filename
                logger.debug(f"Copied image: {dest_filename}")
            except Exception as e:
                logger.error(f"Failed to copy image {source_path.name}: {e}")
        
        logger.info(f"Copied {len(copied_images)} images to {images_dir}")
        return copied_images
    
    def _convert_image_references(
        self,
        markdown_content: str,
        copied_images: dict
    ) -> str:
        """
        Markdown内の画像参照を相対パスに変換する（v1.4+）
        
        Args:
            markdown_content: 元のMarkdownコンテンツ
            copied_images: コピーされた画像のマッピング
            
        Returns:
            画像参照を変換したMarkdownコンテンツ
        """
        # [Image_01], [Image_02] のような参照を画像リンクに変換
        # AIが生成する可能性のある様々なパターンに対応
        
        # パターン1: [Image_XX] または [Image XX] を ![Image XX](images/img_XXXX.jpg) に変換
        def replace_image_ref(match):
            image_num = int(match.group(1))
            # img_0001.jpg 形式のファイル名を生成
            filename = f"img_{image_num:04d}.jpg"
            if filename in copied_images:
                return f"![Image {image_num:02d}](images/{filename})"
            return match.group(0)  # 変換できない場合はそのまま
        
        # [Image_01] や [Image 01] などのパターンをマッチ
        markdown_content = re.sub(
            r'\[Image[_ ](\d+)\]',
            replace_image_ref,
            markdown_content
        )
        
        # パターン2: すでに画像リンク形式だが、パスを修正する必要がある場合
        # ![...](img_XXXX.jpg) を ![...](images/img_XXXX.jpg) に変換
        markdown_content = re.sub(
            r'!\[([^\]]*)\]\((img_\d{4}\.jpg)\)',
            r'![\1](images/\2)',
            markdown_content
        )
        
        logger.debug("Converted image references to relative paths")
        return markdown_content


def create_client(api_key: Optional[str] = None) -> GeminiClient:
    """
    Gemini APIクライアントを作成する
    
    Args:
        api_key: APIキー（Noneの場合は環境変数から取得）
        
    Returns:
        GeminiClientインスタンス
    """
    if api_key is None:
        api_key = os.getenv("GOOGLE_API_KEY")
    
    return GeminiClient(api_key)
