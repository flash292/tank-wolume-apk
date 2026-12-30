[app]
title = 舱容计算器
package.name = tankvolume
package.domain = org.tankvolume
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,csv

version = 1.0
requirements = python3,kivy

android.api = 34
android.minapi = 24
android.ndk = 25c
android.build_tools_version = 34.0.0

orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1
p4a.branch = 2024.05.20
