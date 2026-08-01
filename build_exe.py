import sys
import subprocess
import os

def build():
    print("=" * 60)
    print("  LibreLinkUp Glucose Monitor - Nuitka EXE Build Script")
    print("=" * 60)

    # 1. Check/Install Nuitka and zstandard (recommended for compression)
    try:
        import nuitka
        print("[✔] Nuitka compiler is installed.")
    except ImportError:
        print("[!] Nuitka not found. Installing Nuitka & zstandard...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "nuitka", "zstandard"])

    # 2. Define Nuitka build flags
    cmd = [
        sys.executable, "-m", "nuitka",
        "--standalone",
        "--onefile",
        "--enable-plugin=pyqt6",
        "--windows-console-mode=disable",
        "--windows-icon-from-ico=icon.ico",
        "--include-package=pylibrelinkup",
        "--assume-yes-for-downloads",
        "--output-filename=LibreLinkUpWidget.exe",
        "main.py"
    ]

    print("\n[INFO] Starting Nuitka Compilation. Command:")
    print(" ".join(cmd))
    print("-" * 60)

    # 3. Execute build
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        print("\n" + "=" * 60)
        print("  🎉 BUILD SUCCESSFUL!")
        print("  Standalone Executable generated: LibreLinkUpWidget.exe")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print(f"  ❌ BUILD FAILED with exit code: {result.returncode}")
        print("=" * 60)

if __name__ == "__main__":
    build()
