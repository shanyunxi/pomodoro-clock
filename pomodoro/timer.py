"""计时器逻辑模块"""
import threading
import time


class PomodoroTimer:
    def __init__(self):
        self.work_duration = 25 * 60  # 默认25分钟，单位秒
        self.short_break = 5 * 60
        self.long_break = 15 * 60
        self.long_break_interval = 4

        self.is_running = False
        self.is_paused = False
        self.is_work_time = True  # True=工作时间, False=休息时间
        self.remaining_seconds = self.work_duration
        self.completed_pomodoros = 0

        self._timer_thread = None
        self._callback = None  # 状态更新回调
        self._finish_callback = None  # 完成回调

    def set_durations(self, work, short_break, long_break, interval):
        """设置时长"""
        self.work_duration = work * 60
        self.short_break = short_break * 60
        self.long_break = long_break * 60
        self.long_break_interval = interval
        if not self.is_running:
            self.remaining_seconds = self.work_duration if self.is_work_time else self._get_break_duration()

    def _get_break_duration(self):
        """获取当前应该的休息时长"""
        if self.completed_pomodoros > 0 and self.completed_pomodoros % self.long_break_interval == 0:
            return self.long_break
        return self.short_break

    def start(self, callback=None, finish_callback=None):
        """开始计时"""
        if self.is_running and not self.is_paused:
            return

        self._callback = callback
        self._finish_callback = finish_callback

        if self.is_paused:
            self.is_paused = False
        else:
            self.is_running = True

        self._timer_thread = threading.Thread(target=self._run, daemon=True)
        self._timer_thread.start()

    def _run(self):
        """计时器主循环"""
        while self.is_running and self.remaining_seconds > 0:
            if not self.is_paused:
                time.sleep(1)
                self.remaining_seconds -= 1
                if self._callback:
                    self._callback(self.remaining_seconds, self.is_work_time)
            else:
                time.sleep(0.1)

        if self.is_running and self.remaining_seconds <= 0:
            self._on_finish()

    def _on_finish(self):
        """计时完成"""
        self.is_running = False
        if self.is_work_time:
            self.completed_pomodoros += 1
            self.is_work_time = False
            self.remaining_seconds = self._get_break_duration()
        else:
            self.is_work_time = True
            self.remaining_seconds = self.work_duration

        if self._finish_callback:
            self._finish_callback(self.is_work_time, self.completed_pomodoros)

    def pause(self):
        """暂停"""
        if self.is_running:
            self.is_paused = True

    def reset(self):
        """重置"""
        self.is_running = False
        self.is_paused = False
        self.is_work_time = True
        self.remaining_seconds = self.work_duration

    def skip(self):
        """跳过当前阶段"""
        self.is_running = False
        self.is_paused = False
        self._on_finish()

    def get_formatted_time(self):
        """获取格式化的时间字符串"""
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        return f"{minutes:02d}:{seconds:02d}"

    def get_progress(self):
        """获取进度百分比 0-100"""
        if self.is_work_time:
            total = self.work_duration
        else:
            total = self._get_break_duration()

        if total == 0:
            return 0
        return ((total - self.remaining_seconds) / total) * 100
