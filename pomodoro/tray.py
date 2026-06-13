"""系统托盘模块"""
import pystray
from PIL import Image, ImageDraw
import threading


def create_icon_image():
    """创建番茄图标"""
    # 创建一个简单的番茄图标
    size = 64
    image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    # 番茄主体（红色圆形）
    draw.ellipse([8, 16, 56, 60], fill='#E74C3C')
    # 番茄顶部（绿色）
    draw.ellipse([24, 8, 40, 24], fill='#27AE60')
    # 叶子
    draw.polygon([(32, 4), (20, 16), (44, 16)], fill='#2ECC71')

    return image


class SystemTray:
    def __init__(self):
        self.icon = None
        self.show_callback = None
        self.quit_callback = None
        self._setup()

    def _setup(self):
        """设置托盘图标"""
        icon_image = create_icon_image()

        menu = pystray.Menu(
            pystray.MenuItem("显示窗口", self._on_show, default=True),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("退出", self._on_quit)
        )

        self.icon = pystray.Icon(
            "pomodoro",
            icon_image,
            "番茄钟",
            menu
        )

    def _on_show(self, icon, item):
        """显示窗口"""
        if self.show_callback:
            self.show_callback()

    def _on_quit(self, icon, item):
        """退出程序"""
        if self.quit_callback:
            self.quit_callback()
        self.icon.stop()

    def update_tooltip(self, text):
        """更新托盘提示文字"""
        if self.icon:
            self.icon.title = text

    def run(self):
        """运行托盘图标（在新线程中）"""
        thread = threading.Thread(target=self.icon.run, daemon=True)
        thread.start()

    def stop(self):
        """停止托盘图标"""
        if self.icon:
            self.icon.stop()
