"""声音管理模块"""
import winsound
import threading


def play_work_finished():
    """播放工作结束提示音"""
    threading.Thread(target=_play_work_sound, daemon=True).start()


def play_break_finished():
    """播放休息结束提示音"""
    threading.Thread(target=_play_break_sound, daemon=True).start()


def _play_work_sound():
    """工作结束 - 欢快提示音"""
    try:
        # 三声短促的提示音
        for _ in range(3):
            winsound.Beep(800, 200)
            winsound.Beep(1000, 200)
    except Exception:
        pass


def _play_break_sound():
    """休息结束 - 柔和提示音"""
    try:
        # 两声柔和的提示音
        for _ in range(2):
            winsound.Beep(600, 300)
            winsound.Beep(800, 300)
    except Exception:
        pass


def play_click():
    """点击音效"""
    threading.Thread(target=lambda: winsound.Beep(500, 50), daemon=True).start()
