"""
ロギング設定モジュール
アプリケーション全体のログ設定を管理する
"""
import logging
import sys
from pathlib import Path
from datetime import datetime
import config


def setup_logger(name: str = "ai_work_logger") -> logging.Logger:
    """
    ロガーのセットアップ
    
    Args:
        name: ロガー名
        
    Returns:
        設定済みのロガーインスタンス
    """
    logger = logging.getLogger(name)
    
    # 既に設定済みの場合はそのまま返す
    if logger.handlers:
        return logger
    
    # ログレベルの設定
    log_level = getattr(logging, config.LOG_LEVEL.upper(), logging.INFO)
    logger.setLevel(log_level)
    
    # コンソールハンドラの設定
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    
    # フォーマッタの設定
    console_formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    
    # ハンドラの追加
    logger.addHandler(console_handler)
    
    # ファイルハンドラの設定（エラーログ用）
    try:
        config.ensure_directories()
        error_log_path = config.LOGS_DIR / f"error_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(error_log_path, encoding='utf-8')
        file_handler.setLevel(logging.ERROR)
        
        file_formatter = logging.Formatter(
            '[%(asctime)s] %(levelname)s - %(name)s - %(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        logger.warning(f"エラーログファイルの作成に失敗しました: {e}")
    
    return logger


def log_error_code(logger: logging.Logger, error_code: str, details: str = ""):
    """
    エラーコードをログに記録する
    
    Args:
        logger: ロガーインスタンス
        error_code: エラーコード (E001-E006)
        details: 詳細情報
    """
    error_message = config.ERROR_CODES.get(error_code, "不明なエラー")
    full_message = f"[{error_code}] {error_message}"
    if details:
        full_message += f": {details}"
    logger.error(full_message)
