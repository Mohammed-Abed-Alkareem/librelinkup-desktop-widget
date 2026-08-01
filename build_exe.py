import sys
import subprocess
import os
import shutil

def build():
    print("=" * 60)
    print("  LibreLinkUp Glucose Monitor - Nuitka EXE Builder")
    print("=" * 60)

    # 1. Check/Install Nuitka and zstandard
    try:
        import nuitka
        print("[✔] Nuitka compiler is installed.")
    except ImportError:
        print("[!] Nuitka not found. Installing Nuitka & zstandard...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "nuitka", "zstandard"])

    # 2. Check icon file
    icon_path = os.path.abspath("icon.ico")
    png_path = os.path.abspath("icon.png")
    icon_flag = []
    if os.path.exists(icon_path):
        icon_flag.append(f"--windows-icon-from-ico={icon_path}")
        icon_flag.append(f"--include-data-files={icon_path}=icon.ico")
        print(f"[✔] Found icon.ico file: {icon_path}")
    if os.path.exists(png_path):
        icon_flag.append(f"--include-data-files={png_path}=icon.png")
        print(f"[✔] Found icon.png file: {png_path}")

    # 3. Nuitka build flags
    cmd = [
        sys.executable, "-m", "nuitka",
        "--standalone",
        "--onefile",
        "--enable-plugin=pyqt6",
        "--windows-console-mode=disable",
        "--include-package=pylibrelinkup",
        "--product-name=LibreLinkUp Widget",
        "--windows-icon-from-ico=icon.ico",
        "--file-version=1.0.0",
        "--product-version=1.0.0",
        "--file-description=Desktop glucose monitor for LibreLinkUp",
        "--copyright=Copyright (c) 2026",
        "--assume-yes-for-downloads",
        "--output-dir=.",
        "--output-filename=LibreLinkUpWidget.exe",
    ] + icon_flag + ["main.py"]

    print("\n[INFO] Starting Nuitka Compilation. Command:")
    print(" ".join(cmd))
    print("-" * 60)

    # 4. Execute build
    result = subprocess.run(cmd)

    # 5. Verify & relocate executable if placed in subfolder
    target_exe = "LibreLinkUpWidget.exe"
    if not os.path.exists(target_exe):
        print("[INFO] Checking subdirectories for created executable...")
        for search_dir in ["main.dist", "main.onefile-build"]:
            if os.path.exists(search_dir):
                for f in os.listdir(search_dir):
                    if f.endswith(".exe"):
                        src = os.path.join(search_dir, f)
                        print(f"[INFO] Moving executable from {src} to {target_exe}...")
                        shutil.move(src, target_exe)
                        break

    if os.path.exists(target_exe):
        exe_path = os.path.abspath(target_exe)
        print("\n" + "=" * 60)
        print("  🎉 BUILD SUCCESSFUL!")
        print(f"  Standalone Executable created at:\n  {exe_path}")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print(f"  ❌ BUILD FAILED: {target_exe} was not found after compilation.")
        print("  Check if Windows Defender / Antivirus quarantined the binary.")
        print("=" * 60)

if __name__ == "__main__":
    build()
