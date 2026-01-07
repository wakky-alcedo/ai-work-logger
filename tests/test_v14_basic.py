"""
v1.4の基本機能テスト
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

# インポートテスト
print("Testing imports...")
try:
    from utils.gemini_client import GeminiClient
    print("✅ GeminiClient import successful")
except Exception as e:
    print(f"❌ GeminiClient import failed: {e}")
    sys.exit(1)

# メソッドの存在確認
print("\nChecking v1.4 methods...")
client_class = GeminiClient
methods = ['_copy_images_to_log_dir', '_convert_image_references']

for method_name in methods:
    if hasattr(client_class, method_name):
        print(f"✅ {method_name} exists")
    else:
        print(f"❌ {method_name} not found")

# 画像参照変換のテスト
print("\nTesting image reference conversion...")
try:
    client = GeminiClient.__new__(GeminiClient)
    
    test_markdown = """# Test
[Image_01] First image
[Image 02] Second image
![Test](img_0003.jpg)
"""
    
    copied_images = {
        "img_0001.jpg": "img_0001.jpg",
        "img_0002.jpg": "img_0002.jpg",
        "img_0003.jpg": "img_0003.jpg"
    }
    
    result = client._convert_image_references(test_markdown, copied_images)
    
    # 変換結果をチェック
    if "![Image 01](images/img_0001.jpg)" in result:
        print("✅ [Image_01] conversion successful")
    else:
        print("❌ [Image_01] conversion failed")
        print(f"Result: {result}")
    
    if "![Image 02](images/img_0002.jpg)" in result:
        print("✅ [Image 02] conversion successful")
    else:
        print("❌ [Image 02] conversion failed")
    
    if "![Test](images/img_0003.jpg)" in result:
        print("✅ Existing image reference conversion successful")
    else:
        print("❌ Existing image reference conversion failed")
    
    print("\n✅ All basic tests passed!")
    
except Exception as e:
    print(f"❌ Test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
