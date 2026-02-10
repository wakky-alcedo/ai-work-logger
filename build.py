"""
build.py - AI Work Logger リリースビルドスクリプト

使い方:
    python build.py                    # ビルド + リリースパッケージ作成
    python build.py --clean            # フルリビルド
    python build.py --release          # ビルド + zip + GitHub Releases 公開
    python build.py --clean --release  # フルリビルド + GitHub Releases 公開
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

# バージョンを main.py から自動取得する
MAIN_PY = Path(__file__).parent / "main.py"
VERSION_PATTERN = re.compile(r"AI Work Logger v(\d+\.\d+\.\d+)")

SPEC_FILE = Path(__file__).parent / "ai_work_logger.spec"
DIST_EXE = Path(__file__).parent / "dist" / "ai-work-logger.exe"
RELEASE_DIR = Path(__file__).parent / "release"


def get_version() -> str:
    """main.py からバージョン文字列を抽出する.

    Returns:
        バージョン文字列 (例: "1.5.0")

    Raises:
        SystemExit: バージョンが見つからない場合
    """
    text = MAIN_PY.read_text(encoding="utf-8")
    match = VERSION_PATTERN.search(text)
    if not match:
        print("[ERROR] main.py からバージョンを取得できませんでした．")
        sys.exit(1)
    return match.group(1)


def run_pyinstaller(clean: bool) -> None:
    """PyInstaller でビルドを実行する.

    Args:
        clean: True の場合 --clean オプションを付けてビルドする
    """
    python = Path(__file__).parent / "myenv" / "Scripts" / "python.exe"
    cmd = [str(python), "-m", "PyInstaller", str(SPEC_FILE)]
    if clean:
        cmd.append("--clean")

    print(f"[BUILD] {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=Path(__file__).parent)
    if result.returncode != 0:
        print("[ERROR] PyInstaller のビルドに失敗しました．")
        sys.exit(1)
    print("[BUILD] ビルド成功")


def create_release_package(version: str) -> Path:
    """リリースパッケージディレクトリを作成する.

    Args:
        version: バージョン文字列 (例: "1.5.0")

    Returns:
        作成したリリースディレクトリのパス
    """
    pkg_dir = RELEASE_DIR / f"ai-work-logger-v{version}"

    # 既存のリリースディレクトリを上書き
    if pkg_dir.exists():
        shutil.rmtree(pkg_dir)
    pkg_dir.mkdir(parents=True)

    # exe をコピー
    shutil.copy2(DIST_EXE, pkg_dir / "ai-work-logger.exe")
    print(f"[RELEASE] コピー: {DIST_EXE.name} -> {pkg_dir}")

    # .env.example をコピー
    env_example_src = Path(__file__).parent / ".env.example"
    if env_example_src.exists():
        shutil.copy2(env_example_src, pkg_dir / ".env.example")
    else:
        # テンプレートをインラインで生成
        (pkg_dir / ".env.example").write_text(
            "# AI Work Logger - 環境変数設定ファイル\n"
            "# このファイルを .env にリネームしてAPIキーを設定してください\n\n"
            "# Google Gemini APIキー（必須）\n"
            "# 取得方法: https://aistudio.google.com/app/apikey\n"
            "GOOGLE_API_KEY=your_api_key_here\n\n"
            "# ログレベル（省略可）: DEBUG, INFO, WARNING, ERROR\n"
            "# LOG_LEVEL=INFO\n",
            encoding="utf-8",
        )

    # QUICKSTART.txt をコピー
    qs_src = Path(__file__).parent / "QUICKSTART.txt"
    if qs_src.exists():
        shutil.copy2(qs_src, pkg_dir / "QUICKSTART.txt")

    # 空のディレクトリを作成
    (pkg_dir / "logs").mkdir(exist_ok=True)
    (pkg_dir / "temp").mkdir(exist_ok=True)

    return pkg_dir


def create_zip(pkg_dir: Path, version: str) -> Path:
    """リリースパッケージを zip に圧縮する.

    Args:
        pkg_dir: リリースパッケージディレクトリのパス
        version: バージョン文字列 (例: "1.5.0")

    Returns:
        作成した zip ファイルのパス
    """
    zip_path = RELEASE_DIR / f"ai-work-logger-v{version}"
    shutil.make_archive(str(zip_path), "zip", RELEASE_DIR, pkg_dir.name)
    final_zip = Path(str(zip_path) + ".zip")
    print(f"[ZIP] 作成: {final_zip} ({final_zip.stat().st_size / 1_048_576:.1f} MB)")
    return final_zip


def publish_github_release(version: str, zip_path: Path) -> None:
    """GitHub Releases にリリースを公開する.

    gh コマンドが必要（GitHub CLI）．
    既存タグが存在する場合は上書きする．

    Args:
        version: バージョン文字列 (例: "1.5.0")
        zip_path: アップロードする zip ファイルのパス

    Raises:
        SystemExit: gh コマンドが見つからない，またはリリース失敗の場合
    """
    # gh コマンドの存在確認
    result = subprocess.run(["gh", "--version"], capture_output=True)
    if result.returncode != 0:
        print("[ERROR] GitHub CLI (gh) が見つかりません．")
        print("        https://cli.github.com/ からインストールしてください．")
        sys.exit(1)

    tag = f"v{version}"

    # 既存リリースが存在する場合は削除してから再作成
    existing = subprocess.run(
        ["gh", "release", "view", tag],
        capture_output=True,
    )
    if existing.returncode == 0:
        print(f"[GITHUB] 既存リリース {tag} を削除して再作成します．")
        subprocess.run(["gh", "release", "delete", tag, "--yes", "--cleanup-tag"], check=True)

    # リリースを作成してアセットをアップロード
    cmd = [
        "gh", "release", "create", tag,
        str(zip_path),
        "--title", f"AI Work Logger {tag}",
        "--notes", f"## AI Work Logger {tag}\n\n### インストール方法\n1. `ai-work-logger-{tag}.zip` をダウンロードして展開\n2. `.env.example` を `.env` にリネームし，`GOOGLE_API_KEY` を設定\n3. `ai-work-logger.exe` を実行\n\n詳細は `QUICKSTART.txt` を参照してください．",
    ]
    print(f"[GITHUB] gh release create {tag} ...")
    result = subprocess.run(cmd, cwd=Path(__file__).parent)
    if result.returncode != 0:
        print("[ERROR] GitHub Releases の公開に失敗しました．")
        sys.exit(1)
    print(f"[GITHUB] リリース公開完了: {tag}")


def main() -> None:
    """メイン処理."""
    clean = "--clean" in sys.argv
    do_release = "--release" in sys.argv

    version = get_version()
    print(f"[INFO] バージョン: v{version}")

    run_pyinstaller(clean)

    pkg_dir = create_release_package(version)

    print()
    print("=" * 60)
    print(f"  リリースパッケージ作成完了: {pkg_dir}")
    print("=" * 60)
    for f in sorted(pkg_dir.rglob("*")):
        rel = f.relative_to(pkg_dir)
        size = f.stat().st_size if f.is_file() else 0
        label = f"({size / 1_048_576:.1f} MB)" if size > 0 else ""
        print(f"  {rel}  {label}")
    print()

    if do_release:
        zip_path = create_zip(pkg_dir, version)
        publish_github_release(version, zip_path)


if __name__ == "__main__":
    main()
