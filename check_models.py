"""
利用可能なGemini APIモデルを確認するスクリプト
"""
import os
from dotenv import load_dotenv
import google.generativeai as genai

# .envファイルを読み込む
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key or api_key == "your_api_key_here":
    print("エラー: .envファイルにGOOGLE_API_KEYを設定してください")
    exit(1)

print("APIキーを確認中...")
print(f"APIキー: {api_key[:10]}...")
print()

try:
    # APIキーを設定
    genai.configure(api_key=api_key)
    
    print("利用可能なモデル一覧:")
    print("=" * 80)
    
    # 利用可能なモデルをリスト
    for model in genai.list_models():
        # generateContentをサポートするモデルのみ表示
        if 'generateContent' in model.supported_generation_methods:
            print(f"✅ {model.name}")
            print(f"   表示名: {model.display_name}")
            print(f"   説明: {model.description[:100]}..." if len(model.description) > 100 else f"   説明: {model.description}")
            print()
    
    print("=" * 80)
    print()
    print("推奨モデル（x.xを適切に置き換える）:")
    print("- models/gemini-x.x-flash (高速)")
    print("- models/gemini-x.x-pro (高品質)")
    print("- models/gemini-x.x-flash-exp (実験版)")
    print("注: \"models/\" プレフィックスは不要な場合もあります")
    
except Exception as e:
    print(f"エラーが発生しました: {e}")
    print()
    print("よくあるエラー:")
    print("1. APIキーが無効: https://aistudio.google.com/apikey で確認")
    print("2. APIキーの制限: 使用量制限を確認")
    print("3. ネットワークエラー: インターネット接続を確認")
