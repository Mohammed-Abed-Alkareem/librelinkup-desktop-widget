<p align="center">
  <img src="icon.png" width="160" height="160" alt="LibreLinkUp Desktop Widget Icon">
</p>

# 🩸 LibreLinkUp Glucose Desktop Monitor

A sleek, frameless desktop widget and Windows system tray application for real-time Continuous Glucose Monitoring (CGM) via **LibreLinkUp**. 

Designed with a modern dark glassmorphic UI, smooth antialiased graphs, dynamic taskbar tray badges, and persistent credential management.

---

## ✨ Features

- **📈 Real-Time Glucose Tracking**: Shows current glucose reading (mg/dL), update timestamp, and directional trend arrows (`↑`, `↑↑`, `→`, `↓`, `↓↓`).
- **🎨 Dynamic High-DPI Taskbar Tray Icon**: Live system tray badge displaying your current glucose value with color-coded alerts (*Green* for Target, *Yellow* for High, *Red* for Low).
- **📊 Interactive Glucose Graph**: Smooth cubic curve canvas with target range band (70–180 mg/dL), reference gridlines, and mouse hover tooltips showing exact readings and timestamps.
- **🔒 Secure "Remember Me" Credentials**: Built-in GUI Settings dialog that saves your LibreLinkUp account securely to system configuration (`QSettings` / Windows Registry) so you don't have to re-enter them on launch.
- **🪟 Frameless & Draggable Widget**: Floating, dark glassmorphic window that stays on top of your desktop. Easily drag it anywhere on screen.
- **⚙️ Context & Tray Menus**: Quick right-click actions for Settings, Manual Refresh, Graph Toggle, Hide to Tray, and Clean Shutdown.
- **📦 Single-File Executable (`.exe`) Builder**: Bundles into a standalone `.exe` using **Nuitka** with a single click.

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10 or higher
- Windows 10/11 (or macOS / Linux with PyQt6 support)

### 2. Installation

Clone the repository and install required dependencies:

```bash
# Clone repository
git clone https://github.com/your-username/librelinkup-desktop-widget.git
cd librelinkup-desktop-widget

# Install dependencies
pip install -r requirements.txt
```

### 3. Running the App

```bash
python main.py
```

- On first launch, a **Settings Dialog** will prompt you for your **LibreLinkUp Email & Password**.
- Check **"Remember Me"** to save your credentials for future launches.

---

## 🛠️ Building Standalone Executable (`.exe`)

You can compile the app into a standalone Windows `.exe` using **Nuitka**:

```bash
python build_exe.py
```
*Or double-click `build.bat` on Windows.*

The compiled single-file executable will be saved in your project root as `LibreLinkUpWidget.exe`.

---

## 🖥️ Usage & Controls

| Action | How to Trigger |
| :--- | :--- |
| **Move Widget** | Click and drag anywhere on the widget card |
| **Toggle Graph** | Click the **📈** button or right-click -> *Toggle Graph View* |
| **Configure Account** | Right-click widget or system tray icon -> *⚙️ Settings / Account* |
| **Manual Refresh** | Right-click -> *🔄 Refresh Now* |
| **Hide to Tray** | Right-click -> *🙈 Hide to Tray* (or click system tray icon) |
| **Quit App** | Right-click -> *❌ Exit App* |

---

## 🧰 Technology Stack

- **[PyQt6](https://www.riverbankcomputing.com/software/pyqt/)**: Desktop GUI framework & custom `QPainter` graphics.
- **[PyLibreLinkUp](https://github.com/alex-s-github/pylibrelinkup)**: Python client for LibreLinkUp API connection.
- **[Nuitka](https://nuitka.net/)**: Python-to-C compiler for building standalone Windows executables.

---

## 📄 License & Attribution

This project is licensed under the **MIT License** with attribution to **Mohammed Abed Alkareem**.

Anyone is free to use, modify, edit, distribute, and build upon this software, provided that the original copyright notice and author attribution (**Mohammed Abed Alkareem**) are preserved in all copies or derivative works. See the [LICENSE](LICENSE) file for full details.
