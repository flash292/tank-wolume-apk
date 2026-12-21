# -*- coding: utf-8 -*-
"""兼容入口：Buildozer 默认从 main.py 启动。
把 app/ 加入路径并运行 app/main.py 里的 TankApp。
注意：本文件命名为 run_app 逻辑，避免与 app/main.py 同名自引用。
"""
import os
import sys
import importlib.util

APP_MAIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app", "main.py")
sys.path.insert(0, os.path.dirname(APP_MAIN))

spec = importlib.util.spec_from_file_location("app_main", APP_MAIN)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
TankApp = mod.TankApp

if __name__ == "__main__":
    TankApp().run()
