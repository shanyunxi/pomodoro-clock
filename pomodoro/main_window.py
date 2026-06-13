"""主窗口模块"""
import tkinter as tk
from tkinter import ttk, messagebox
from timer import PomodoroTimer
from config import load_config
from data_manager import add_pomodoro_record, get_today_count
from settings_window import SettingsWindow
from statistics_window import StatisticsWindow
from sound import play_work_finished, play_break_finished
from tray import SystemTray


class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🍅 番茄钟")
        self.root.geometry("380x500")
        self.root.resizable(False, False)

        # 配色
        self.colors = {
            'bg': '#FFFFFF',
            'fg': '#2C3E50',
            'accent': '#E74C3C',
            'secondary': '#ECF0F1',
            'green': '#27AE60',
            'text_light': '#7F8C8D'
        }

        self.root.configure(bg=self.colors['bg'])

        # 加载配置
        self.config = load_config()

        # 初始化计时器
        self.timer = PomodoroTimer()
        self._apply_config()

        # 系统托盘
        self.tray = None
        self.is_minimized = False

        # 创建界面
        self._create_widgets()

        # 居中显示
        self._center_window()

        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _apply_config(self):
        """应用配置到计时器"""
        self.timer.set_durations(
            self.config["work_duration"],
            self.config["short_break"],
            self.config["long_break"],
            self.config["long_break_interval"]
        )
        self.timer.remaining_seconds = self.timer.work_duration

    def _center_window(self):
        """窗口居中"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _create_widgets(self):
        """创建界面"""
        # 主容器
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)

        # 状态标签
        self.status_label = tk.Label(
            main_frame,
            text="🍅 工作时间",
            font=('微软雅黑', 14),
            bg=self.colors['bg'],
            fg=self.colors['accent']
        )
        self.status_label.pack(pady=(0, 5))

        # 计时器显示
        self.time_label = tk.Label(
            main_frame,
            text="25:00",
            font=('Consolas', 64, 'bold'),
            bg=self.colors['bg'],
            fg=self.colors['fg']
        )
        self.time_label.pack(pady=10)

        # 进度条
        style = ttk.Style()
        style.configure('Custom.Horizontal.TProgressbar',
                        troughcolor=self.colors['secondary'],
                        background=self.colors['accent'])

        self.progress = ttk.Progressbar(
            main_frame,
            length=300,
            mode='determinate',
            style='Custom.Horizontal.TProgressbar'
        )
        self.progress.pack(pady=15)

        # 按钮容器
        btn_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        btn_frame.pack(pady=20)

        # 开始按钮
        self.start_btn = tk.Button(
            btn_frame,
            text="▶ 开始",
            font=('微软雅黑', 11),
            bg=self.colors['accent'],
            fg='white',
            relief='flat',
            padx=25,
            pady=8,
            command=self._on_start
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)

        # 暂停按钮
        self.pause_btn = tk.Button(
            btn_frame,
            text="⏸ 暂停",
            font=('微软雅黑', 11),
            bg=self.colors['secondary'],
            fg=self.colors['fg'],
            relief='flat',
            padx=25,
            pady=8,
            command=self._on_pause,
            state='disabled'
        )
        self.pause_btn.pack(side=tk.LEFT, padx=5)

        # 重置按钮
        self.reset_btn = tk.Button(
            btn_frame,
            text="⏹ 重置",
            font=('微软雅黑', 11),
            bg=self.colors['secondary'],
            fg=self.colors['fg'],
            relief='flat',
            padx=25,
            pady=8,
            command=self._on_reset
        )
        self.reset_btn.pack(side=tk.LEFT, padx=5)

        # 番茄计数
        self.count_label = tk.Label(
            main_frame,
            text=f"🍅 今日已完成: {get_today_count()} 个",
            font=('微软雅黑', 11),
            bg=self.colors['bg'],
            fg=self.colors['text_light']
        )
        self.count_label.pack(pady=10)

        # 底部按钮
        bottom_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(20, 0))

        # 设置按钮
        tk.Button(
            bottom_frame,
            text="⚙ 设置",
            font=('微软雅黑', 9),
            bg=self.colors['secondary'],
            fg=self.colors['fg'],
            relief='flat',
            padx=15,
            pady=5,
            command=self._open_settings
        ).pack(side=tk.LEFT, padx=5)

        # 统计按钮
        tk.Button(
            bottom_frame,
            text="📊 统计",
            font=('微软雅黑', 9),
            bg=self.colors['secondary'],
            fg=self.colors['fg'],
            relief='flat',
            padx=15,
            pady=5,
            command=self._open_statistics
        ).pack(side=tk.LEFT, padx=5)

        # 最小化到托盘按钮
        tk.Button(
            bottom_frame,
            text="📌 托盘",
            font=('微软雅黑', 9),
            bg=self.colors['secondary'],
            fg=self.colors['fg'],
            relief='flat',
            padx=15,
            pady=5,
            command=self._minimize_to_tray
        ).pack(side=tk.RIGHT, padx=5)

    def _on_start(self):
        """开始计时"""
        self.timer.start(
            callback=self._update_display,
            finish_callback=self._on_timer_finish
        )
        self.start_btn.config(state='disabled')
        self.pause_btn.config(state='normal')

    def _on_pause(self):
        """暂停计时"""
        self.timer.pause()
        self.start_btn.config(state='normal', text="▶ 继续")
        self.pause_btn.config(state='disabled')

    def _on_reset(self):
        """重置计时"""
        self.timer.reset()
        self._update_display(self.timer.remaining_seconds, True)
        self.progress['value'] = 0
        self.start_btn.config(state='normal', text="▶ 开始")
        self.pause_btn.config(state='disabled')
        self.status_label.config(text="🍅 工作时间")

    def _update_display(self, remaining, is_work):
        """更新显示"""
        # 更新时间
        minutes = remaining // 60
        seconds = remaining % 60
        self.time_label.config(text=f"{minutes:02d}:{seconds:02d}")

        # 更新进度条
        self.progress['value'] = self.timer.get_progress()

        # 更新托盘提示
        if self.tray:
            status = "工作中" if is_work else "休息中"
            self.tray.update_tooltip(f"番茄钟 - {status} {minutes:02d}:{seconds:02d}")

    def _on_timer_finish(self, is_work, completed_count):
        """计时完成回调"""
        if is_work:
            # 工作时间结束
            if self.config["sound_enabled"]:
                play_work_finished()

            # 记录番茄
            add_pomodoro_record(self.config["work_duration"])

            # 更新计数
            self.count_label.config(text=f"🍅 今日已完成: {get_today_count()} 个")

            # 更新状态
            self.status_label.config(text="☕ 休息时间")
            messagebox.showinfo("番茄钟", f"工作时间结束！已完成 {completed_count} 个番茄\n休息一下吧！")

            # 自动开始休息
            if self.config["auto_start_break"]:
                self._on_start()
            else:
                self.start_btn.config(state='normal', text="▶ 开始休息")
                self.pause_btn.config(state='disabled')
        else:
            # 休息结束
            if self.config["sound_enabled"]:
                play_break_finished()

            self.status_label.config(text="🍅 工作时间")
            messagebox.showinfo("番茄钟", "休息结束！准备好继续工作了吗？")

            # 自动开始工作
            if self.config["auto_start_work"]:
                self._on_start()
            else:
                self.start_btn.config(state='normal', text="▶ 开始工作")
                self.pause_btn.config(state='disabled')

        # 更新显示
        self._update_display(self.timer.remaining_seconds, self.timer.is_work_time)

    def _open_settings(self):
        """打开设置窗口"""
        SettingsWindow(self.root, on_save_callback=self._on_settings_saved)

    def _on_settings_saved(self, new_config):
        """设置保存回调"""
        self.config = new_config
        self._apply_config()
        self._on_reset()

    def _open_statistics(self):
        """打开统计窗口"""
        StatisticsWindow(self.root)

    def _minimize_to_tray(self):
        """最小化到托盘"""
        if not self.tray:
            self.tray = SystemTray()
            self.tray.show_callback = self._restore_from_tray
            self.tray.quit_callback = self._quit_app
            self.tray.run()

        self.root.withdraw()
        self.is_minimized = True

    def _restore_from_tray(self):
        """从托盘恢复"""
        if self.tray:
            self.tray.update_tooltip("番茄钟")
        self.root.deiconify()
        self.is_minimized = False

    def _on_close(self):
        """关闭窗口"""
        if self.tray:
            self._minimize_to_tray()
        else:
            self._quit_app()

    def _quit_app(self):
        """退出应用"""
        self.timer.is_running = False
        if self.tray:
            self.tray.stop()
        self.root.destroy()

    def run(self):
        """运行应用"""
        self.root.mainloop()
