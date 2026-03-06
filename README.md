# 💬 微信全屏通知助手

AI项目，这是一个基于 Python 编写的 Windows 桌面实用工具。当你的电脑收到微信新消息（任务栏微信图标闪烁）时，它会在 Windows 系统右下角弹出原生的 Toast 通知提醒你，并通过系统托盘在后台静默运行。

## ✨ 功能特点

- **原生通知体验**：使用 Windows 11/10 原生的 Toast 通知弹窗。
- **智能防打扰**：内置 10 秒冷却时间，防止消息连续轰炸导致通知刷屏；当微信窗口被激活时，自动重置通知状态。
- **系统托盘驻留**：程序启动后隐藏在系统右下角托盘，不占用任务栏空间，提供“退出助手”的便捷菜单。
- **低资源占用**：通过 Windows API 的 `SHELLHOOK` 事件进行监听，而不是死循环轮询，极大降低 CPU 占用。
- **支持打包部署**：代码已针对 PyInstaller 进行适配，可轻松打包为独立的 `.exe` 可执行文件。

## 📦 依赖环境

- **操作系统**：仅支持 Windows 10 / Windows 11
- **Python 版本**：Python 3.7+

### 安装第三方库
在运行代码之前，请确保安装了以下必需的 Python 依赖库：

```bash
pip install pypiwin32 psutil win11toast Pillow pystray
```

## 📂 文件结构与资源准备

代码运行需要依赖两个图片文件作为图标，请确保它们与你的 Python 脚本（如 `main.py`）放在**同一目录下**：

- `wechat.ico`：用于 Windows 任务栏右下角系统托盘显示的图标。
- `doro.webp`：用于 Toast 弹窗通知上显示的头像/插图。

*注：如果没有放入 `wechat.ico`，托盘图标将默认显示为一个绿色的纯色方块。*

## 🚀 运行方式

### 方式一：直接运行脚本
确保图片资源准备好后，直接运行 Python 脚本：
```bash
python main.py
```

### 方式二：打包为 EXE 可执行文件 (推荐)
代码中已经处理好了 PyInstaller 打包后的资源路径问题。你可以使用以下命令将脚本和图片一起打包成一个没有任何控制台黑框的单独 `.exe` 文件：

```bash
pip install pyinstaller

pyinstaller --noconsole --onefile --add-data "wechat.ico;." --add-data "doro.webp;." main.py
```
打包完成后，在 `dist` 文件夹中找到生成的 `.exe` 文件，双击运行即可，还可以将其添加到 Windows 的开机启动项中。

## 💡 使用说明

1. 启动程序后，系统右下角托盘会出现微信通知助手的图标。
2. 右键点击托盘图标，可以查看当前状态（正在监听...）或选择 **“退出助手”**。
3. 当你的微信在后台收到新消息（任务栏发生闪烁）时，屏幕右下角会弹出如下提示：
   > ![image-20260306223114566](C:\Users\Phunzage\Documents\Code\Python\pythonWork08\src\assets\image-20260306223114566.png)
4. 点击微信窗口处理消息后，工具会自动重置监听状态。

## ⚙️ 核心技术说明

- **win32gui / win32api**：用于创建隐藏窗口并注册 `RegisterShellHookWindow`，以最高效的方式捕获 Windows 底层窗口闪烁 (`0x8006`) 和窗口激活 (`0x8004` / `4`) 事件。
- **psutil / win32process**：通过进程 PID 判断发生闪烁的窗口是否为 `weixin.exe` 或 `wechat.exe`。
- **pystray**：实现跨平台的系统托盘图标管理。
- **win11toast**：调用 Windows 现代通知 API 发送带有声音和图片的系统级通知。

---

### 建议与提示
如果你想修改通知的文案或者弹窗图片，只需在代码中的 `show_windows_toast` 方法中修改对应的字符串，或者替换掉同级目录下的 `doro.webp` 图片即可。