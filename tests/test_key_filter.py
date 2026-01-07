"""
キーボードフィルタリング機能のテストスクリプト
v1.2の新機能をテストする
"""
from pynput.keyboard import Key, KeyCode
import sys
sys.path.insert(0, '.')

import config
from utils.monitor import EventMonitor
from pathlib import Path

# テスト用のダミーセッションディレクトリ
test_session = Path("./temp/test_session")
test_session.mkdir(parents=True, exist_ok=True)

# EventMonitorインスタンスを作成
monitor = EventMonitor(test_session)

# テストケース
test_cases = [
    # (key, 説明, 期待される結果)
    (KeyCode.from_char('a'), "通常文字入力 'a'", False),
    (Key.enter, "Enter キー", True),
    (Key.tab, "Tab キー", True),
    (Key.f5, "F5 キー", True),
    (Key.up, "矢印キー", True),
    (Key.ctrl, "Ctrl キー単体", False),
    (Key.shift, "Shift キー単体", False),
]

print("=" * 70)
print("キーボードフィルタリングテスト (v1.2)")
print("=" * 70)
print()

# 修飾キーなしのテスト
print("📋 テストケース1: 修飾キーなし")
print("-" * 70)
for key, description, expected in test_cases:
    # 修飾キーをリセット
    monitor.modifiers = {'ctrl': False, 'alt': False, 'shift': False, 'cmd': False}
    
    result = monitor._should_capture_key(key)
    status = "✅" if result == expected else "❌"
    print(f"{status} {description:30} -> キャプチャ: {result:5} (期待: {expected})")

print()

# Ctrl+S のテスト (ショートカットキー)
print("📋 テストケース2: Ctrl+S (ショートカット)")
print("-" * 70)
monitor.modifiers = {'ctrl': True, 'alt': False, 'shift': False, 'cmd': False}
key = KeyCode.from_char('s')
result = monitor._should_capture_key(key)
expected = True
status = "✅" if result == expected else "❌"
print(f"{status} Ctrl+S                         -> キャプチャ: {result:5} (期待: {expected})")

# キー名のフォーマットテスト
key_name = monitor._format_key_name(key)
print(f"   フォーマット後のキー名: {key_name}")

print()

# Shift+A のテスト (通常入力扱い)
print("📋 テストケース3: Shift+A (通常入力)")
print("-" * 70)
monitor.modifiers = {'ctrl': False, 'alt': False, 'shift': True, 'cmd': False}
key = KeyCode.from_char('A')
result = monitor._should_capture_key(key)
expected = False
status = "✅" if result == expected else "❌"
print(f"{status} Shift+A (大文字入力)           -> キャプチャ: {result:5} (期待: {expected})")

print()

# Alt+F4 のテスト
print("📋 テストケース4: Alt+F4 (ショートカット)")
print("-" * 70)
monitor.modifiers = {'ctrl': False, 'alt': True, 'shift': False, 'cmd': False}
key = Key.f4
result = monitor._should_capture_key(key)
expected = True
status = "✅" if result == expected else "❌"
print(f"{status} Alt+F4                         -> キャプチャ: {result:5} (期待: {expected})")

key_name = monitor._format_key_name(key)
print(f"   フォーマット後のキー名: {key_name}")

print()

# Win+D のテスト
print("📋 テストケース5: Win+D (ショートカット)")
print("-" * 70)
monitor.modifiers = {'ctrl': False, 'alt': False, 'shift': False, 'cmd': True}
key = KeyCode.from_char('d')
result = monitor._should_capture_key(key)
expected = True
status = "✅" if result == expected else "❌"
print(f"{status} Win+D                          -> キャプチャ: {result:5} (期待: {expected})")

key_name = monitor._format_key_name(key)
print(f"   フォーマット後のキー名: {key_name}")

print()

# Ctrl+Shift+Esc のテスト
print("📋 テストケース6: Ctrl+Shift+Esc (複合ショートカット)")
print("-" * 70)
monitor.modifiers = {'ctrl': True, 'alt': False, 'shift': True, 'cmd': False}
key = Key.esc
result = monitor._should_capture_key(key)
expected = True
status = "✅" if result == expected else "❌"
print(f"{status} Ctrl+Shift+Esc                 -> キャプチャ: {result:5} (期待: {expected})")

key_name = monitor._format_key_name(key)
print(f"   フォーマット後のキー名: {key_name}")

print()
print("=" * 70)
print("テスト完了")
print("=" * 70)
