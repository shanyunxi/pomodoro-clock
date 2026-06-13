"""配置管理模块"""
import json
import os

DEFAULT_CONFIG = {
    "work_duration": 25,  # 工作时长（分钟）
    "short_break": 5,     # 短休息时长
    "long_break": 15,     # 长休息时长
    "long_break_interval": 4,  # 长休息间隔（每N个番茄后）
    "sound_enabled": True,
    "auto_start_break": False,
    "auto_start_work": False,
    "theme": "light"
}

CONFIG_FILE = "config.json"


def load_config():
    """加载配置"""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                # 合并默认配置（防止缺少新增字段）
                for key, value in DEFAULT_CONFIG.items():
                    if key not in config:
                        config[key] = value
                return config
        except Exception:
            return DEFAULT_CONFIG.copy()
    return DEFAULT_CONFIG.copy()


def save_config(config):
    """保存配置"""
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False
