"""
AI Work Logger - メインエントリポイント
操作イベントに基づいてスクリーンショットを撮影し、AIでログを生成する
"""
import os
import sys
import signal
import time
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

import config
from utils.logger import setup_logger, log_error_code
from utils.capture import create_session_directory
from utils.monitor import start_monitoring
from utils.gemini_client import create_client

logger = setup_logger(__name__)


class WorkLogger:
    """作業ログアプリケーションのメインクラス"""
    
    def __init__(self):
        """初期化"""
        self.session_dir = None
        self.monitor = None
        self.is_shutting_down = False
    
    def setup(self):
        """アプリケーションのセットアップ"""
        try:
            # .envファイルを読み込む
            load_dotenv()
            
            # 必要なディレクトリを作成
            config.ensure_directories()
            
            # APIキーのチェック
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                log_error_code(logger, "E001", ".envファイルにGOOGLE_API_KEYを設定してください")
                return False
            
            # セッションディレクトリを作成
            self.session_dir = create_session_directory()
            
            logger.info("="*60)
            logger.info("AI Work Logger v1.5.0")
            logger.info("="*60)
            logger.info(f"Session directory: {self.session_dir}")
            logger.info(f"Capture mode: {config.CAPTURE_MODE}")
            logger.info(f"Excluded apps: {', '.join(config.EXCLUDED_APPS)}")
            
            # デバッグUIの状態を表示（v1.5+）
            if config.ENABLE_DEBUG_OVERLAY:
                logger.info(f"Debug UI: Enabled (position: {config.DEBUG_OVERLAY_POSITION})")
            else:
                logger.info("Debug UI: Disabled")
            
            logger.info("="*60)
            
            return True
            
        except Exception as e:
            logger.error(f"Setup failed: {e}", exc_info=True)
            return False
    
    def start_recording(self):
        """録画を開始する"""
        try:
            # イベント監視を開始
            self.monitor = start_monitoring(self.session_dir)
            
            # シグナルハンドラを設定（Windowsでは SIGINT のみ）
            signal.signal(signal.SIGINT, self._signal_handler)
            if hasattr(signal, 'SIGTERM'):
                signal.signal(signal.SIGTERM, self._signal_handler)
            
            # 監視を継続（メインスレッドで待機）
            logger.info("Press Ctrl+C to stop recording...")
            try:
                while self.monitor.is_running:
                    time.sleep(0.1)
            except KeyboardInterrupt:
                logger.info("\nKeyboard interrupt detected")
                self.stop_recording()
            
        except KeyboardInterrupt:
            # Ctrl+Cで正常終了
            logger.info("\nKeyboard interrupt detected")
            self.stop_recording()
        except Exception as e:
            logger.error(f"Recording error: {e}", exc_info=True)
    
    def stop_recording(self):
        """録画を停止する"""
        if self.monitor:
            self.monitor.stop()
    
    def generate_log(self):
        """AIログを生成する"""
        try:
            logger.info("")
            logger.info("="*60)
            logger.info("[Ctrl+C detected] 解析を開始します...")
            logger.info("="*60)
            
            # セッションディレクトリ内の画像を取得
            image_paths = sorted(self.session_dir.glob("*.jpg"))
            
            if not image_paths:
                logger.warning("No images found. No log will be generated.")
                return False
            
            logger.info(f"Found {len(image_paths)} images")
            
            # Gemini APIクライアントを作成
            client = create_client()
            
            # 出力ファイル名を生成
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = config.LOGS_DIR / f"work_log_{timestamp}.md"
            
            # ログを生成
            logger.info(f"🔄 Sending {len(image_paths)} images to Gemini API...")
            success, error = client.generate_log(image_paths, output_path)
            
            if success:
                logger.info("")
                logger.info("="*60)
                logger.info(f"✅ Log generated successfully!")
                logger.info(f"📄 Output: {output_path}")
                logger.info("="*60)
                return True
            else:
                logger.error(f"Log generation failed: {error}")
                return False
                
        except Exception as e:
            logger.error(f"Log generation error: {e}", exc_info=True)
            return False
    
    def cleanup(self):
        """クリーンアップ処理"""
        logger.info("Cleaning up...")
        
        # 一時ファイルの削除（オプション）
        # ここでは保持しておく
        
        logger.info("Cleanup completed")
    
    def _signal_handler(self, signum, frame):
        """
        シグナルハンドラ
        
        Args:
            signum: シグナル番号
            frame: フレーム
        """
        if self.is_shutting_down:
            return
        
        self.is_shutting_down = True
        logger.info(f"\nReceived signal {signum}")
        
        # 録画を停止
        self.stop_recording()
    
    def run(self):
        """アプリケーションを実行する"""
        try:
            # セットアップ
            if not self.setup():
                return 1
            
            # 録画を開始
            self.start_recording()
            
            # ログを生成
            if not self.generate_log():
                return 1
            
            # クリーンアップ
            self.cleanup()
            
            return 0
            
        except Exception as e:
            logger.error(f"Application error: {e}", exc_info=True)
            return 1


def main():
    """メイン関数"""
    app = WorkLogger()
    exit_code = app.run()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
