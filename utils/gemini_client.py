"""
Gemini API クライアントモジュール
画像群を送信してMarkdownログを生成する
"""
import os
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
        画像群からMarkdownログを生成する
        
        Args:
            image_paths: 画像ファイルのパスリスト
            output_path: 出力先のパス
            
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
                                    logger.debug(f"Loaded annotated image: {annotated_path.name}")
                                    
                        except Exception as e:
                            logger.debug(f"Failed to load metadata for {img_path.name}: {e}")
                    
                    images_data.append({
                        'data': image_data,
                        'timestamp': timestamp,
                        'filename': img_path.name,
                        'index': idx,
                        'event_info': event_info,
                        'annotated_data': annotated_image_data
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
            
            # Markdownファイルとして保存
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(response_text)
            
            logger.info(f"✅ Log generated: {output_path}")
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
   - 各ステップには必ず対応する画像の参照（例: [Image_01]）を含める
   - ショートカットキー操作（例: Ctrl+S で保存）や特殊キー操作（例: Enter で確定）も明記すること

3. **トラブルシューティング**
   - 直面したエラー内容とその解決策
   - エラー発生時刻と解決時刻を明記

4. **参照資料**
   - 画面上に表示されていたドキュメントやWebサイトのURL等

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
