"""设置窗口模块"""
import tkinter as tk
from tkinter import ttk
from config import load_config, save_config


class SettingsWindow:
    def __init__(self, parent, on_save_callback=None):
        self.parent = parent
        self.on_save_callback = on_save_callback
        self.config = load_config()

        self.window = tk.Toplevel(parent)
        self.window.title("设置")
        self.window.geometry("400x450")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.grab_set()

        # 居中显示
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - 200
        y = (self.window.winfo_screenheight() // 2) - 225
        self.window.geometry(f"400x450+{x}+{y}")

        self._create_widgets()

    def _create_widgets(self):
        """创建界面元素"""
        main_frame = ttk.Frame(self.window, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        ttk.Label(main_frame, text="⏱ 计时设置", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=(0, 10))

        # 时长设置
        settings_frame = ttk.LabelFrame(main_frame, text="时长设置（分钟）", padding=10)
        settings_frame.pack(fill=tk.X, pady=5)

        # 工作时长
        row1 = ttk.Frame(settings_frame)
        row1.pack(fill=tk.X, pady=3)
        ttk.Label(row1, text="工作时长:").pack(side=tk.LEFT)
        self.work_var = tk.StringVar(value=str(self.config["work_duration"]))
        ttk.Spinbox(row1, from_=1, to=90, textvariable=self.work_var, width=8).pack(side=tk.RIGHT)

        # 短休息
        row2 = ttk.Frame(settings_frame)
        row2.pack(fill=tk.X, pady=3)
        ttk.Label(row2, text="短休息时长:").pack(side=tk.LEFT)
        self.short_break_var = tk.StringVar(value=str(self.config["short_break"]))
        ttk.Spinbox(row2, from_=1, to=30, textvariable=self.short_break_var, width=8).pack(side=tk.RIGHT)

        # 长休息
        row3 = ttk.Frame(settings_frame)
        row3.pack(fill=tk.X, pady=3)
        ttk.Label(row3, text="长休息时长:").pack(side=tk.LEFT)
        self.long_break_var = tk.StringVar(value=str(self.config["long_break"]))
        ttk.Spinbox(row3, from_=1, to=60, textvariable=self.long_break_var, width=8).pack(side=tk.RIGHT)

        # 长休息间隔
        row4 = ttk.Frame(settings_frame)
        row4.pack(fill=tk.X, pady=3)
        ttk.Label(row4, text="长休息间隔:").pack(side=tk.LEFT)
        self.interval_var = tk.StringVar(value=str(self.config["long_break_interval"]))
        ttk.Spinbox(row4, from_=2, to=10, textvariable=self.interval_var, width=8).pack(side=tk.RIGHT)
        ttk.Label(row4, text="个番茄后").pack(side=tk.RIGHT, padx=5)

        # 提醒设置
        ttk.Label(main_frame, text="🔔 提醒设置", font=('微软雅黑', 12, 'bold')).pack(anchor=tk.W, pady=(15, 10))

        remind_frame = ttk.LabelFrame(main_frame, text="提醒选项", padding=10)
        remind_frame.pack(fill=tk.X, pady=5)

        self.sound_var = tk.BooleanVar(value=self.config["sound_enabled"])
        ttk.Checkbutton(remind_frame, text="启用声音提醒", variable=self.sound_var).pack(anchor=tk.W, pady=3)

        self.auto_break_var = tk.BooleanVar(value=self.config["auto_start_break"])
        ttk.Checkbutton(remind_frame, text="工作结束后自动开始休息", variable=self.auto_break_var).pack(anchor=tk.W, pady=3)

        self.auto_work_var = tk.BooleanVar(value=self.config["auto_start_work"])
        ttk.Checkbutton(remind_frame, text="休息结束后自动开始工作", variable=self.auto_work_var).pack(anchor=tk.W, pady=3)

        # 按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(20, 0))

        ttk.Button(btn_frame, text="保存", command=self._save).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="取消", command=self.window.destroy).pack(side=tk.RIGHT)
        ttk.Button(btn_frame, text="恢复默认", command=self._reset_default).pack(side=tk.LEFT)

    def _save(self):
        """保存设置"""
        try:
            self.config["work_duration"] = int(self.work_var.get())
            self.config["short_break"] = int(self.short_break_var.get())
            self.config["long_break"] = int(self.long_break_var.get())
            self.config["long_break_interval"] = int(self.interval_var.get())
            self.config["sound_enabled"] = self.sound_var.get()
            self.config["auto_start_break"] = self.auto_break_var.get()
            self.config["auto_start_work"] = self.auto_work_var.get()

            save_config(self.config)

            if self.on_save_callback:
                self.on_save_callback(self.config)

            self.window.destroy()
        except ValueError:
            tk.messagebox.showerror("错误", "请输入有效的数字")

    def _reset_default(self):
        """恢复默认设置"""
        self.work_var.set("25")
        self.short_break_var.set("5")
        self.long_break_var.set("15")
        self.interval_var.set("4")
        self.sound_var.set(True)
        self.auto_break_var.set(False)
        self.auto_work_var.set(False)
