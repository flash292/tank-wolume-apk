# -*- coding: utf-8 -*-
"""舱容计算核心逻辑：与原 tkinter 版算法完全一致，不依赖任何 GUI。"""

import json
import os

import numpy as np

CONFIG_FILE = "tank_setting.json"


class TankCore:
    """舱容数据表 + 插值计算。界面层(Kivy/其他)只调用这里。"""

    def __init__(self):
        # 用 list[dict] 保存，列：测高(cm) + 多个舱室列
        self.columns = []          # 舱室列名（不含“测高(cm)”）
        self.rows = []             # [{"测高(cm)": int, 舱名: float, ...}, ...]
        self.select_col = None     # 当前选中舱室列名
        self.records = []          # 计算记录
        self.voice_on = True

    # ---------- 数据持久化 ----------
    def load_config(self, path):
        if not os.path.exists(path):
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            data = cfg.get("data", [])
            self.rows = []
            for r in data:
                row = {"测高(cm)": int(float(r.get("测高(cm)", 0)))}
                for k, v in r.items():
                    if k == "测高(cm)":
                        continue
                    row[k] = round(float(v), 2)
                self.rows.append(row)
            if self.rows:
                self.columns = [k for k in self.rows[0].keys() if k != "测高(cm)"]
            self.records = cfg.get("records", [])
            self.voice_on = cfg.get("voice_switch", True)
        except Exception:
            pass

    def save_config(self, path):
        cfg = {"data": self.rows, "records": self.records, "voice_switch": self.voice_on}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)

    # ---------- 列(舱室)操作 ----------
    def add_column(self, name):
        name = (name or "").strip()
        if not name or name in self.columns or name == "测高(cm)":
            return False
        self.columns.append(name)
        for row in self.rows:
            row[name] = 0.00
        return True

    def del_column(self, name):
        if name not in self.columns:
            return
        self.columns.remove(name)
        for row in self.rows:
            row.pop(name, None)
        if self.select_col == name:
            self.select_col = None

    def select_column(self, name):
        if name in self.columns:
            self.select_col = name
            return True
        return False

    # ---------- 行操作 ----------
    def add_row(self):
        row = {"测高(cm)": 0}
        for c in self.columns:
            row[c] = 0.00
        self.rows.append(row)

    def del_row(self, idx):
        if 0 <= idx < len(self.rows):
            self.rows.pop(idx)

    def set_cell(self, row_idx, col_name, value):
        if row_idx < 0 or row_idx >= len(self.rows):
            return
        if col_name == "测高(cm)":
            self.rows[row_idx][col_name] = int(float(value))
        else:
            self.rows[row_idx][col_name] = round(float(value), 2)

    # ---------- 排序（插值要求测高升序） ----------
    def sorted_rows(self):
        return sorted(self.rows, key=lambda r: r.get("测高(cm)", 0))

    # ---------- 核心计算：线性插值 ----------
    def calculate(self, h_cm):
        """输入测高(cm)，返回 (volume, tip)。算法与原版一致。"""
        if self.select_col is None:
            return None, "请先选择舱室"
        col = self.select_col
        srows = self.sorted_rows()
        if len(srows) < 2:
            return None, "至少两行刻度数据"
        height_arr = np.array([r["测高(cm)"] for r in srows], dtype=float) / 100.0
        vol_arr = np.array([r.get(col, 0.0) for r in srows], dtype=float)
        h_m = h_cm / 100.0
        if h_m <= height_arr.min():
            return round(float(vol_arr[0]), 3), "低于最小刻度"
        if h_m >= height_arr.max():
            return round(float(vol_arr[-1]), 3), "高于最大刻度"
        pos = int(np.searchsorted(height_arr, h_m) - 1)
        x0, y0 = height_arr[pos], vol_arr[pos]
        x1, y1 = height_arr[pos + 1], vol_arr[pos + 1]
        if x1 == x0:
            return round(float(y0), 3), "刻度异常"
        val = y0 + (h_m - x0) * (y1 - y0) / (x1 - x0)
        return round(float(val), 3), "正常插值"

    def add_record(self, tank_name, h_cm, volume, status):
        self.records.append({
            "tank_name": tank_name,
            "height_cm": h_cm,
            "volume": volume,
            "status": status,
        })

    def del_record(self, idx):
        if 0 <= idx < len(self.records):
            self.records.pop(idx)

    def clear_records(self):
        self.records = []

    def total_volume(self):
        return round(sum(r["volume"] for r in self.records), 3)
