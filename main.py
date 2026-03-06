import sys
import os
import win32gui
import win32con
import win32api
import win32process
import psutil
from win11toast import toast
import time
import ctypes
import threading
from PIL import Image
import pystray
from pystray import MenuItem as item


class WeChatNotifier:
    def __init__(self):
        if getattr(sys, 'frozen', False):
            self.base_dir = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
        else:
            self.base_dir = os.path.dirname(os.path.abspath(__file__))

        # 定义两个不同的图标路径
        self.tray_icon_path = os.path.join(self.base_dir, "wechat.ico")  # 用于托盘
        self.toast_icon_path = os.path.join(self.base_dir, "doro.webp")  # 用于通知

        # 创建隐藏窗口用于接收系统消息
        wc = win32gui.WNDCLASS()
        wc.hInstance = win32api.GetModuleHandle(None)
        wc.lpszClassName = "WeChatNotifierHiddenWindow"
        wc.lpfnWndProc = self.wnd_proc
        try:
            win32gui.RegisterClass(wc)
        except:
            pass

        self.hwnd = win32gui.CreateWindow(
            wc.lpszClassName, "WeChatNotifierHidden",
            0, 0, 0, 0, 0, 0, 0, wc.hInstance, None
        )

        # 注册系统事件监听
        ctypes.windll.user32.RegisterShellHookWindow(self.hwnd)
        self.WM_SHELLHOOKMESSAGE = win32gui.RegisterWindowMessage("SHELLHOOK")

        # 状态变量
        self.is_wechat_flashing = False
        self.last_flash_time = 0
        self.running = True

    def wnd_proc(self, hwnd, msg, wparam, lparam):
        if msg == self.WM_SHELLHOOKMESSAGE:
            if wparam == 0x8006:  # 闪烁
                self.on_window_flash(lparam)
            elif wparam == 4 or wparam == 0x8004:  # 激活
                self.on_window_activated(lparam)
        elif msg == win32con.WM_DESTROY:
            win32gui.PostQuitMessage(0)
        return win32gui.DefWindowProc(hwnd, msg, wparam, lparam)

    def on_window_activated(self, hwnd):
        if not self.is_wechat_flashing: return
        try:
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            proc = psutil.Process(pid)
            if "weixin" in proc.name().lower() or "wechat" in proc.name().lower():
                self.is_wechat_flashing = False
        except:
            pass

    def on_window_flash(self, hwnd):
        try:
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            proc = psutil.Process(pid)
            p_name = proc.name().lower()
            if "weixin" in p_name or "wechat" in p_name:
                now = time.time()
                if self.is_wechat_flashing and (now - self.last_flash_time > 10.0):
                    self.is_wechat_flashing = False
                self.last_flash_time = now
                if not self.is_wechat_flashing:
                    self.show_windows_toast()
                    self.is_wechat_flashing = True
        except:
            pass

    def show_windows_toast(self):
        try:
            toast(
                "💬 人~ 来微信啦！",
                "别忘了查看微信消息哦~",
                duration="short",
                scenario="alarm",
                icon=self.toast_icon_path,
                app_id="去微信整点儿哦润吉~"
            )
        except:
            pass

    def quit_app(self, icon, item):
        """退出程序的逻辑"""
        self.running = False
        icon.stop()  # 停止托盘
        win32gui.PostMessage(self.hwnd, win32con.WM_CLOSE, 0, 0)  # 关闭窗口循环
        os._exit(0)  # 强制结束进程


def run_tray(app_instance):
    """启动托盘图标"""
    try:
        # 托盘使用 wechat.ico
        image = Image.open(app_instance.tray_icon_path)
    except:
        image = Image.new('RGB', (64, 64), color=(0, 200, 0))

    menu = (
        item('状态: 正在监听...', lambda: None, enabled=False),
        item('退出助手', app_instance.quit_app),
    )

    icon = pystray.Icon("WeChatNotifier", image, "微信通知助手", menu)
    icon.run()


if __name__ == '__main__':
    app = WeChatNotifier()

    # 启动托盘图标
    tray_thread = threading.Thread(target=run_tray, args=(app,), daemon=True)
    tray_thread.start()

    # 主线程运行 Windows 消息循环
    win32gui.PumpMessages()