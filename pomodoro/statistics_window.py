"""统计窗口模块"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime
from data_manager import get_today_count, get_week_stats, get_month_stats, get_recent_records


class StatisticsWindow:
    def __init__(self, parent):
        self.parent = parent

        self.window = tk.Toplevel(parent)
        self.window.title("统计")
        self.window.geometry("500x550")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.grab_set()

        # 居中显示
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - 250
        y = (self.window.winfo_screenheight() // 2) - 275
        self.window.geometry(f"500x550+{x}+{y}")

        self._create_widgets()

    def _create_widgets(self):
        """创建界面元素"""
        main_frame = ttk.Frame(self.window, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        ttk.Label(main_frame, text="📊 番茄统计", font=('微软雅黑', 14, 'bold')).pack(anchor=tk.W, pady=(0, 15))

        # 概览卡片
        overview_frame = ttk.Frame(main_frame)
        overview_frame.pack(fill=tk.X, pady=10)

        # 今日
        today_card = ttk.LabelFrame(overview_frame, text="今日", padding=15)
        today_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        today_count = get_today_count()
        ttk.Label(today_card, text=str(today_count), font=('微软雅黑', 28, 'bold'), foreground='#E74C3C').pack()
        ttk.Label(today_card, text="个番茄").pack()

        # 本周
        week_card = ttk.LabelFrame(overview_frame, text="本周", padding=15)
        week_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        week_stats = get_week_stats()
        ttk.Label(week_card, text=str(week_stats["total"]), font=('微软雅黑', 28, 'bold'), foreground='#E74C3C').pack()
        ttk.Label(week_card, text="个番茄").pack()

        # 本月
        month_card = ttk.LabelFrame(overview_frame, text="本月", padding=15)
        month_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        month_stats = get_month_stats()
        ttk.Label(month_card, text=str(month_stats["total"]), font=('微软雅黑', 28, 'bold'), foreground='#E74C3C').pack()
        ttk.Label(month_card, text=f"{month_stats['total_minutes']}分钟").pack()

        # 本周每日统计
        ttk.Label(main_frame, text="📈 本周每日", font=('微软雅黑', 11, 'bold')).pack(anchor=tk.W, pady=(15, 5))

        daily_frame = ttk.LabelFrame(main_frame, text="每日完成数", padding=10)
        daily_frame.pack(fill=tk.X, pady=5)

        week_daily = week_stats["daily"]
        days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

        bar_frame = ttk.Frame(daily_frame)
        bar_frame.pack(fill=tk.X)

        max_count = max(week_daily.values()) if week_daily else 1
        if max_count == 0:
            max_count = 1

        for i, (date_str, count) in enumerate(week_daily.items()):
            day_frame = ttk.Frame(bar_frame)
            day_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)

            # 柱状图
            bar_height = int((count / max_count) * 100)
            bar = tk.Canvas(day_frame, width=30, height=100, highlightthickness=0)
            bar.pack()
            if bar_height > 0:
                bar.create_rectangle(5, 100 - bar_height, 25, 100, fill='#E74C3C', outline='')
            bar.create_text(15, 105, text=str(count), font=('微软雅黑', 8))

            # 日期标签
            ttk.Label(day_frame, text=days[i], font=('微软雅黑', 8)).pack()

        # 最近记录
        ttk.Label(main_frame, text="📋 最近记录", font=('微软雅黑', 11, 'bold')).pack(anchor=tk.W, pady=(15, 5))

        # 记录列表
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.record_list = ttk.Treeview(list_frame, columns=("time", "duration"), show="headings",
                                         yscrollcommand=scrollbar.set, height=8)
        self.record_list.heading("time", text="完成时间")
        self.record_list.heading("duration", text="时长")
        self.record_list.column("time", width=200)
        self.record_list.column("duration", width=100)
        self.record_list.pack(fill=tk.BOTH, expand=True)

        scrollbar.config(command=self.record_list.yview)

        # 加载记录
        self._load_records()

    def _load_records(self):
        """加载记录列表"""
        records = get_recent_records(30)
        for record in records:
            time_str = f"{record['date']} {record['time']}"
            duration_str = f"{record.get('duration', 25)}分钟"
            self.record_list.insert("", tk.END, values=(time_str, duration_str))
