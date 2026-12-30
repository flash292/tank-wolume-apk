[app]
# 应用标识与版本
title = 舱容计算器
package.name = tankvolume
package.domain = com.yuanbao.tankvolume
version = 1.0
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
source.exclude_exts = spec
source.include_patterns = assets/*,images/*

# 入口：main.py 里不是 `from kivy.app import App` 的直接类，用 module:function
# Buildozer 默认找 main.py 的 `TankApp` —— 这里显式指定
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 34
android.minapi = 24
android.ndk = 25c
android.build_tools_version = 34.0.0
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True
android.skip_update = False
android.gradle_properties = -Xmx2048m -XX:MaxMetaspaceSize=1024m

# 依赖：Kivy + Numpy（插值用）+ openpyxl（真Excel导出，纯Python轮子）。不要 pandas（太大且安卓编译麻烦）
requirements = python3,kivy,numpy==1.26.4,openpyxl

# 图标/启动图（可选，留默认）
# icon.filename = %(source.dir)s/icon.png
# presplash.filename = %(source.dir)s/presplash.png

# 让 Python 依赖纯轮子，避免编译 C 扩展失败
p4a.local_recipes =
p4a.hook =
android.add_src =
android.gradle_dependencies =

[buildozer]
log_level = 2
warn_on_root = 1
