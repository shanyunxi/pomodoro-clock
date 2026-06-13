"""数据管理模块 - 处理番茄钟历史记录"""
import json
import os
from datetime import datetime, timedelta

DATA_FILE = "pomodoro_data.json"


def load_data():
    """加载历史数据"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {"records": [], "total_pomodoros": 0}
    return {"records": [], "total_pomodoros": 0}


def save_data(data):
    """保存数据"""
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


def add_pomodoro_record(duration=25):
    """添加一个番茄记录"""
    data = load_data()
    record = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "time": datetime.now().strftime("%H:%M:%S"),
        "duration": duration,
        "timestamp": datetime.now().isoformat()
    }
    data["records"].append(record)
    data["total_pomodoros"] = len(data["records"])
    save_data(data)
    return record


def get_today_count():
    """获取今日完成的番茄数"""
    data = load_data()
    today = datetime.now().strftime("%Y-%m-%d")
    return sum(1 for r in data["records"] if r["date"] == today)


def get_week_stats():
    """获取本周统计数据"""
    data = load_data()
    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday())

    week_records = []
    for r in data["records"]:
        record_date = datetime.strptime(r["date"], "%Y-%m-%d").date()
        if record_date >= week_start:
            week_records.append(r)

    daily_stats = {}
    for i in range(7):
        day = week_start + timedelta(days=i)
        day_str = day.strftime("%Y-%m-%d")
        count = sum(1 for r in week_records if r["date"] == day_str)
        daily_stats[day_str] = count

    return {
        "total": len(week_records),
        "daily": daily_stats
    }


def get_month_stats():
    """获取本月统计数据"""
    data = load_data()
    today = datetime.now()
    month_start = today.replace(day=1).strftime("%Y-%m-%d")

    month_records = [r for r in data["records"] if r["date"] >= month_start]
    return {
        "total": len(month_records),
        "total_minutes": sum(r.get("duration", 25) for r in month_records)
    }


def get_recent_records(limit=20):
    """获取最近的记录"""
    data = load_data()
    return data["records"][-limit:][::-1]  # 倒序返回
