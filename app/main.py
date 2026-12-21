# -*- coding: utf-8 -*-
"""舱容计算器 - 安卓版 (Kivy)
界面针对手机竖屏触摸优化，计算逻辑见 core.py（与原 tkinter 版一致）。
"""

import os

from kivy.app import App
from kivy.core.text import Label as CoreLabel
from kivy.metrics import dp, sp
from kivy.properties import StringProperty, BooleanProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.switch import Switch
from kivy.uix.textinput import TextInput
from kivy.uix.togglebutton import ToggleButton

from core import TankCore

# ================== 主题配色（海洋/工业蓝，适配竖屏触摸） ==================
C_BG = (0.95, 0.97, 0.99, 1)        # 页面底色：淡蓝灰
C_CARD = (1, 1, 1, 1)              # 卡片白
C_PRIMARY = (0.09, 0.45, 0.80, 1)  # 主色：深蓝
C_ACCENT = (0.00, 0.62, 0.52, 1)   # 强调：青绿（结果/合计）
C_WARN = (0.95, 0.55, 0.10, 1)     # 橙：操作按钮
C_BTN = (0.13, 0.52, 0.85, 1)      # 常规按钮蓝
C_BTN_TXT = (1, 1, 1, 1)
C_TXT = (0.15, 0.20, 0.26, 1)      # 主文字
C_TXT_SUB = (0.45, 0.50, 0.56, 1)  # 次级文字
C_LINE = (0.82, 0.86, 0.90, 1)     # 分隔线/边框
C_SEL = (0.09, 0.45, 0.80, 1)      # 选中高亮
C_HEAD = (0.20, 0.35, 0.50, 1)     # 表头

# 安卓上数据文件放应用可写目录
try:
    from kivy.utils import platform
    if platform == "android":
        from android.storage import app_storage_path
        CONFIG_PATH = os.path.join(app_storage_path(), "tank_setting.json")
    else:
        CONFIG_PATH = "tank_setting.json"
except Exception:
    CONFIG_PATH = "tank_setting.json"


def toast(msg):
    """轻量提示弹窗（安卓原生 toast 在部分环境不可用，用 Popup 兜底）。"""
    content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
    content.add_widget(Label(text=str(msg), font_size=sp(13), color=C_TXT,
                             halign="center", valign="middle"))
    p = Popup(title="提示", title_color=C_PRIMARY, content=content,
              size_hint=(0.72, 0.28), background_color=C_CARD)
    ok = Button(text="知道了", size_hint=(1, None), height=dp(38),
                font_size=sp(13), background_color=C_PRIMARY, color=C_BTN_TXT)
    ok.bind(on_release=p.dismiss)
    content.add_widget(ok)
    p.open()


def flat_button(text, cb, bg=C_BTN, fg=C_BTN_TXT, fs=13, radius=8):
    """统一风格的圆角扁平按钮。"""
    b = Button(text=text, font_size=sp(fs), color=fg,
               background_color=bg, background_normal="",
               size_hint=(1, 1))
    b.bind(on_release=cb)
    return b


def card(padding=8, spacing=6):
    """白色卡片容器。"""
    box = BoxLayout(orientation="vertical",
                    padding=[dp(padding)] * 4 if isinstance(padding, int) else padding,
                    spacing=dp(spacing))
    return box


def section_title(text):
    """分区标题（左侧色条 + 文字）。"""
    row = BoxLayout(size_hint=(1, None), height=dp(22), spacing=dp(6))
    bar = Label(text="", size_hint=(None, 1), width=dp(4),
                color=C_ACCENT)
    bar.canvas_after = None
    row.add_widget(bar)
    row.add_widget(Label(text=text, font_size=sp(12), bold=True,
                         color=C_PRIMARY, halign="left", size_hint=(1, 1)))
    return row


class CellInput(TextInput):
    """表格单元格：仅数字输入。"""
    def insert_text(self, s, from_undo=False):
        cur = self.text
        if cur == "" or cur == "-":
            ok = s in "0123456789.-"
        else:
            ok = s in "0123456789."
        if ok:
            return super().insert_text(s, from_undo=from_undo)


class TankApp(App):
    title = "舱容计算器"
    result_text = StringProperty("结果：—")
    select_tip = StringProperty("未选择舱室，请点选舱室")
    summary_count = StringProperty("总记录数：0 条")
    summary_total = StringProperty("总容积合计：0.000 m³")
    voice_on = BooleanProperty(True)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.core = TankCore()
        self.core.load_config(CONFIG_PATH)
        self.voice_on = self.core.voice_on
        self.root_box = None
        self.table_box = None
        self.record_box = None
        self.tank_spinner = None
        self.height_input = None

    def build(self):
        # 根：淡色背景
        from kivy.core.window import Window
        try:
            Window.clearcolor = C_BG
        except Exception:
            pass

        scroll = ScrollView(do_scroll_x=False, do_scroll_y=True)
        self.root_box = BoxLayout(orientation="vertical", padding=[dp(8), dp(8), dp(8), dp(16)],
                                  spacing=dp(8), size_hint=(1, None))
        self.root_box.bind(minimum_height=self.root_box.setter("height"))

        # ===== 标题栏 =====
        title_bar = BoxLayout(size_hint=(1, None), height=dp(44), spacing=dp(8),
                              padding=[dp(4), 0, dp(4), 0])
        ttl = Label(text="⚓ 舱容计算器", font_size=sp(18), bold=True,
                    color=C_PRIMARY, halign="left", size_hint=(1, 1))
        title_bar.add_widget(ttl)
        voice_box = BoxLayout(size_hint=(None, 1), width=dp(88), spacing=dp(2))
        voice_box.add_widget(Label(text="语音", font_size=sp(11), color=C_TXT_SUB,
                                   size_hint=(None, 1), width=dp(34)))
        sw = Switch(active=self.voice_on)
        sw.bind(active=self.on_voice_switch)
        voice_box.add_widget(sw)
        title_bar.add_widget(voice_box)
        self.root_box.add_widget(title_bar)

        # ===== 卡片1：舱室管理 =====
        c1 = card(padding=10, spacing=6)
        c1.size_hint = (1, None)
        c1.height = dp(96)
        c1.add_widget(section_title("舱室管理"))
        row = BoxLayout(size_hint=(1, None), height=dp(38), spacing=dp(6))
        row.add_widget(flat_button("＋新增", self.on_add_column, bg=C_BTN))
        row.add_widget(flat_button("－删除", self.on_del_column, bg=C_WARN))
        row.add_widget(flat_button("保存表", self.on_save, bg=C_ACCENT))
        row.add_widget(flat_button("载入表", self.on_load, bg=C_ACCENT))
        c1.add_widget(row)
        sel = BoxLayout(size_hint=(1, None), height=dp(34), spacing=dp(6))
        self.select_tip_lbl = Label(text=self.select_tip, font_size=sp(12),
                                    color=C_PRIMARY, bold=True,
                                    size_hint=(0.5, 1), halign="left", valign="middle")
        sel.add_widget(self.select_tip_lbl)
        self.tank_spinner = Spinner(text="选择舱室", values=[], size_hint=(0.5, 1),
                                    font_size=sp(12), background_color=C_CARD,
                                    color=C_TXT)
        self.tank_spinner.bind(text=self.on_spinner_select)
        sel.add_widget(self.tank_spinner)
        c1.add_widget(sel)
        self.root_box.add_widget(c1)

        # ===== 卡片2：计算区 =====
        c2 = card(padding=10, spacing=6)
        c2.size_hint = (1, None)
        c2.height = dp(104)
        c2.add_widget(section_title("容积计算"))
        calc = BoxLayout(size_hint=(1, None), height=dp(44), spacing=dp(6))
        calc.add_widget(Label(text="测高", size_hint=(None, 1), width=dp(38),
                              font_size=sp(13), color=C_TXT))
        self.height_input = TextInput(text="", multiline=False, input_filter="int",
                                      font_size=sp(18), size_hint=(0.34, 1),
                                      hint_text="整数cm", padding=[dp(8), dp(8)],
                                      foreground_color=C_TXT, background_color=(0.96, 0.98, 1, 1),
                                      cursor_color=C_PRIMARY, halign="center")
        calc.add_widget(self.height_input)
        calc.add_widget(Label(text="cm", size_hint=(None, 1), width=dp(26),
                              font_size=sp(12), color=C_TXT_SUB))
        bcalc = flat_button("计算容积", self.on_calculate, bg=C_PRIMARY, fs=14)
        bcalc.size_hint = (0.4, 1)
        calc.add_widget(bcalc)
        c2.add_widget(calc)
        # 结果条
        res_box = BoxLayout(size_hint=(1, None), height=dp(34), padding=[dp(6)] * 2)
        res_lbl = Label(text=self.result_text, font_size=sp(13), bold=True,
                        halign="left", valign="middle", color=C_ACCENT)
        self.bind(result_text=res_lbl.setter("text"))
        res_box.add_widget(res_lbl)
        c2.add_widget(res_box)
        self.root_box.add_widget(c2)

        # ===== 卡片3：舱容表 =====
        c3 = card(padding=10, spacing=6)
        c3.size_hint = (1, None)
        c3.height = dp(280)
        tbar = BoxLayout(size_hint=(1, None), height=dp(24), spacing=dp(6))
        tbar.add_widget(Label(text="舱容表 · 点表头选舱 · 点格改值", font_size=sp(11),
                              color=C_PRIMARY, bold=True, halign="left", size_hint=(0.6, 1)))
        for txt, cb in [("＋行", self.on_add_row), ("－行", self.on_del_row)]:
            bb = flat_button(txt, cb, bg=C_BTN, fs=11)
            bb.size_hint = (0.2, 1)
            tbar.add_widget(bb)
        c3.add_widget(tbar)
        self.table_scroll_h = ScrollView(size_hint=(1, 0.9), do_scroll_x=True, do_scroll_y=False)
        self.table_scroll_v = ScrollView(size_hint=(1, 1), do_scroll_x=False, do_scroll_y=True)
        self.table_box = GridLayout(cols=1, size_hint=(None, None), spacing=dp(1),
                                    padding=[dp(1)])
        self.table_box.bind(minimum_width=self.table_box.setter("width"),
                            minimum_height=self.table_box.setter("height"))
        self.table_scroll_v.add_widget(self.table_box)
        self.table_scroll_h.add_widget(self.table_scroll_v)
        c3.add_widget(self.table_scroll_h)
        self.root_box.add_widget(c3)

        # ===== 卡片4：记录与汇总 =====
        c4 = card(padding=10, spacing=6)
        c4.size_hint = (1, None)
        c4.height = dp(240)
        rbar = BoxLayout(size_hint=(1, None), height=dp(24), spacing=dp(4))
        rbar.add_widget(Label(text="计算记录", font_size=sp(11), color=C_PRIMARY,
                              bold=True, halign="left", size_hint=(0.4, 1)))
        for txt, cb, bgc in [("删记录", self.on_del_record, C_WARN),
                             ("清空", self.on_clear_records, C_WARN),
                             ("导出", self.on_export, C_ACCENT)]:
            bb = flat_button(txt, cb, bg=bgc, fs=10)
            bb.size_hint = (0.2, 1)
            rbar.add_widget(bb)
        c4.add_widget(rbar)
        self.record_box = GridLayout(cols=5, size_hint=(1, None), spacing=dp(1),
                                     row_default_height=dp(26), row_force_default=True,
                                     padding=[dp(1)])
        self.record_box.bind(minimum_height=self.record_box.setter("height"))
        rec_scroll = ScrollView(size_hint=(1, 0.78))
        rec_scroll.add_widget(self.record_box)
        c4.add_widget(rec_scroll)
        # 汇总条
        srow = BoxLayout(size_hint=(1, None), height=dp(28), spacing=dp(6),
                         padding=[dp(4), 0, dp(4), 0])
        s1 = Label(text=self.summary_count, font_size=sp(11), color=C_TXT,
                   halign="left", size_hint=(0.4, 1))
        s2 = Label(text=self.summary_total, font_size=sp(12), bold=True,
                   color=C_ACCENT, halign="left", size_hint=(0.6, 1))
        self.bind(summary_count=s1.setter("text"))
        self.bind(summary_total=s2.setter("text"))
        srow.add_widget(s1)
        srow.add_widget(s2)
        c4.add_widget(srow)
        self.root_box.add_widget(c4)

        scroll.add_widget(self.root_box)
        self.refresh_spinner()
        self.refresh_table()
        self.refresh_records()
        return scroll

    # ================= 语音 =================
    def on_voice_switch(self, sw, active):
        self.voice_on = active
        self.core.voice_on = active

    def voice_broadcast(self, text):
        if not self.voice_on:
            return
        try:
            from kivy.core.audio import SoundLoader  # noqa
        except Exception:
            pass
        # 安卓用原生 TTS（jnius 调用 Android TextToSpeech）
        try:
            from kivy.utils import platform
            if platform == "android":
                from jnius import autoclass
                PythonActivity = autoclass("org.kivy.android.PythonActivity")
                TextToSpeech = autoclass("android.speech.tts.TextToSpeech")
                Locale = autoclass("java.util.Locale")
                if not hasattr(self, "_tts"):
                    self._tts = TextToSpeech(PythonActivity.mActivity, None)
                self._tts.setLanguage(Locale.CHINESE)
                self._tts.speak(text, 0, None)
        except Exception:
            pass  # 桌面/无TTS环境静默跳过

    # ================= 舱室列 =================
    def refresh_spinner(self):
        if self.tank_spinner:
            self.tank_spinner.values = list(self.core.columns)
            if self.core.select_col in self.core.columns:
                self.tank_spinner.text = self.core.select_col
                self.select_tip = self.core.select_col
            else:
                self.tank_spinner.text = "选择舱室"

    def on_spinner_select(self, spinner, text):
        if text in self.core.columns:
            self.core.select_column(text)
            self.select_tip = text
            self.voice_broadcast(text)

    def on_add_column(self, btn):
        content = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(8))
        ti = TextInput(text="舱容(立方米)", multiline=False, font_size=sp(14), size_hint=(1, None), height=dp(40))
        content.add_widget(ti)
        box = BoxLayout(size_hint=(1, None), height=dp(40), spacing=dp(6))
        pop = Popup(title="新增舱室", content=content, size_hint=(0.85, 0.4))
        def ok(b):
            if self.core.add_column(ti.text):
                self.refresh_spinner()
                self.refresh_table()
            pop.dismiss()
        def cancel(b):
            pop.dismiss()
        b1 = Button(text="确定"); b1.bind(on_release=ok)
        b2 = Button(text="取消"); b2.bind(on_release=cancel)
        box.add_widget(b1); box.add_widget(b2)
        content.add_widget(box)
        pop.open()

    def on_del_column(self, btn):
        if not self.core.select_col:
            toast("请先点选要删除的舱室")
            return
        name = self.core.select_col
        self.core.del_column(name)
        self.refresh_spinner()
        self.select_tip = "未选择舱室，请点选舱室"
        self.refresh_table()

    # ================= 行 =================
    def on_add_row(self, btn):
        self.core.add_row()
        self.refresh_table()

    def on_del_row(self, btn):
        # 删除最后一行（手机版简化；桌面版靠选中）
        if self.core.rows:
            self.core.del_row(len(self.core.rows) - 1)
            self.refresh_table()

    # ================= 表格渲染 =================
    def refresh_table(self):
        if not self.table_box:
            return
        self.table_box.clear_widgets()
        cols = ["测高(cm)"] + list(self.core.columns)
        self.table_box.cols = len(cols)
        cw = dp(76)
        # 表头
        for j, name in enumerate(cols):
            is_sel = (j > 0 and name == self.core.select_col)
            hb = ToggleButton(text=name, state="down" if is_sel else "normal",
                              size_hint=(None, None), width=cw, height=dp(34),
                              font_size=sp(11), color=(1, 1, 1, 1) if is_sel else C_TXT,
                              background_normal="",
                              background_color=C_SEL if is_sel else C_HEAD)
            if j > 0:
                hb.bind(on_release=lambda b, n=name: self.on_header_tap(n))
            self.table_box.add_widget(hb)
        # 数据行
        srows = self.core.sorted_rows()
        for i, row in enumerate(srows):
            bg = (1, 1, 1, 1) if i % 2 == 0 else (0.95, 0.97, 0.99, 1)  # 斑马纹
            for j, name in enumerate(cols):
                val = row.get(name, 0)
                txt = str(int(val)) if name == "测高(cm)" else f"{float(val):.2f}"
                ti = CellInput(text=txt, multiline=False, font_size=sp(11),
                               size_hint=(None, None), width=cw, height=dp(30),
                               halign="center", padding=[dp(4), dp(6)],
                               foreground_color=C_TXT, background_color=bg)
                ti.bind(focus=lambda inst, f, r=i, c=name: self.on_cell_done(inst, f, r, c))
                self.table_box.add_widget(ti)

    def on_header_tap(self, name):
        self.core.select_column(name)
        self.select_tip = name
        self.tank_spinner.text = name
        self.voice_broadcast(name)
        self.refresh_table()

    def on_cell_done(self, inst, focus, row_idx, col_name):
        if focus:  # 只在失去焦点时提交
            return
        try:
            self.core.set_cell(row_idx, col_name, inst.text.strip() or "0")
        except Exception:
            pass
        self.refresh_table()

    # ================= 计算 =================
    def on_calculate(self, btn):
        h = self.height_input.text.strip()
        if not h:
            self.result_text = "结果：请输入测高数值"
            return
        try:
            h_cm = int(h)
        except ValueError:
            self.result_text = "结果：测高需为整数cm"
            return
        if not self.core.select_col:
            self.result_text = "结果：请先选择舱室"
            return
        vol, tip = self.core.calculate(h_cm)
        if vol is None:
            self.result_text = f"结果：{tip}"
            return
        name = self.core.select_col
        self.result_text = f"{name}：{vol:.3f} m³ 【{tip}】"
        self.core.add_record(name, h_cm, vol, tip)
        self.refresh_records()
        self.voice_broadcast(f"{name}，{h_cm}厘米，{vol:.3f}立方米")

    # ================= 记录 =================
    def refresh_records(self):
        if not self.record_box:
            return
        self.record_box.clear_widgets()
        headers = ["#", "舱室", "测高", "容积m³", "状态"]
        for h in headers:
            self.record_box.add_widget(Label(text=h, font_size=sp(10), bold=True,
                                             size_hint=(None, 1), width=dp(58)))
        for i, r in enumerate(self.core.records, 1):
            self.record_box.add_widget(Label(text=str(i), font_size=sp(9), size_hint=(None, 1), width=dp(28)))
            self.record_box.add_widget(Label(text=str(r["tank_name"]), font_size=sp(9),
                                             size_hint=(None, 1), width=dp(90)))
            self.record_box.add_widget(Label(text=str(r["height_cm"]), font_size=sp(9),
                                             size_hint=(None, 1), width=dp(44)))
            self.record_box.add_widget(Label(text=f"{r['volume']:.3f}", font_size=sp(9),
                                             size_hint=(None, 1), width=dp(56)))
            self.record_box.add_widget(Label(text=str(r["status"]), font_size=sp(8),
                                             size_hint=(None, 1), width=dp(60)))
        self.summary_count = f"总记录数：{len(self.core.records)} 条"
        self.summary_total = f"总容积合计：{self.core.total_volume():.3f} m³"

    def on_del_record(self, btn):
        if self.core.records:
            self.core.del_record(len(self.core.records) - 1)
            self.refresh_records()
        else:
            toast("暂无记录")

    def on_clear_records(self, btn):
        self.core.clear_records()
        self.refresh_records()

    def on_export(self, btn):
        if not self.core.records:
            toast("暂无记录可导出")
            return
        out_dir = os.path.dirname(CONFIG_PATH)
        headers = ["序号", "舱室名称", "测高(cm)", "计算容积(m³)", "状态"]
        rows = [[i, r["tank_name"], r["height_cm"], r["volume"], r["status"]]
                for i, r in enumerate(self.core.records, 1)]
        # 合计行
        total_row = ["合计", "", "", self.core.total_volume(), f"共{len(rows)}条"]
        # ---- 优先导出真 Excel(.xlsx) ----
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            wb = Workbook()
            ws = wb.active
            ws.title = "计算记录"
            ws.append(headers)
            for r in rows:
                ws.append(r)
            ws.append(total_row)
            # 样式：表头
            head_fill = PatternFill("solid", fgColor="1673CC")
            head_font = Font(color="FFFFFF", bold=True)
            center = Alignment(horizontal="center", vertical="center")
            thin = Side(style="thin", color="BBBBBB")
            border = Border(left=thin, right=thin, top=thin, bottom=thin)
            for c in ws[1]:
                c.fill = head_fill
                c.font = head_font
                c.alignment = center
                c.border = border
            last = ws.max_row
            for row in ws.iter_rows(min_row=2, max_row=last, max_col=5):
                for c in row:
                    c.alignment = center
                    c.border = border
            # 合计行加粗
            for c in ws[last]:
                c.font = Font(bold=True, color="007F6B")
            # 列宽
            widths = [8, 18, 12, 14, 12]
            for i, w in enumerate(widths, 1):
                ws.column_dimensions[chr(64 + i)].width = w
            path = os.path.join(out_dir, "records_export.xlsx")
            wb.save(path)
            toast(f"已导出Excel：{path}")
            return
        except Exception:
            pass  # openpyxl 不可用则回退 CSV
        # ---- 回退 CSV（Excel 可直接打开）----
        try:
            import csv
            path = os.path.join(out_dir, "records_export.csv")
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(headers)
                for r in rows:
                    w.writerow(r)
                w.writerow(total_row)
            toast(f"已导出CSV：{path}")
        except Exception as e:
            toast(f"导出失败：{e}")

    # ================= 保存/载入舱容表 =================
    def on_save(self, btn):
        try:
            self.core.save_config(CONFIG_PATH)
            toast(f"已保存：{CONFIG_PATH}")
        except Exception as e:
            toast(f"保存失败：{e}")

    def on_load(self, btn):
        self.core.load_config(CONFIG_PATH)
        self.voice_on = self.core.voice_on
        self.refresh_spinner()
        self.refresh_table()
        self.refresh_records()
        toast("已载入")

    # ================= 生命周期 =================
    def on_stop(self):
        try:
            self.core.save_config(CONFIG_PATH)
        except Exception:
            pass


if __name__ == "__main__":
    TankApp().run()
