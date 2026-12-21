# 舱容计算器 · 安卓版（Kivy）

把你原来的 **tkinter 桌面版「舱容计算器2.6版.py」** 改造成了 **安卓可运行的 Kivy 版**，
计算逻辑（线性插值、刻度内外处理）与原程序**完全一致**，界面针对**手机竖屏 + 触摸**重新设计。

## 为什么不用 tkinter 直接打包
安卓上的 Python（python-for-android / Buildozer）**不支持 tkinter**，直接打包几乎必然失败或运行黑屏。
所以正道是：把界面换成安卓原生友好的 **Kivy**，逻辑复用。本包就是这么做的。

## 目录结构
```
tank_android/
├── app/
│   ├── core.py        # 计算核心（无GUI，算法=原版）
│   └── main.py        # Kivy 手机界面
├── buildozer.spec     # 安卓打包配置
├── .github/workflows/build-apk.yml   # 云端一键打包(GitHub Actions)
├── main.py            # 兼容入口（指向 app/main.py）
└── README.md
```

## 功能对照（原版 → 安卓版）
| 原 tkinter 版 | 安卓 Kivy 版 |
|---|---|
| 新增/删除舱列 | 新增舱室 / 删除选中舱室 |
| 点表头选舱 | 下拉选舱 + 点表头选舱 |
| 测高输入+计算 | 大按钮数字输入 + 计算容积 |
| 语音播报(PowerShell) | 安卓原生 TTS 中文播报 |
| 舱容表编辑 | 表格点格子改值 / 增行删行 |
| 记录+汇总+导出Excel | 记录+汇总+导出CSV |
| 保存/打开 xlsx、json配置 | 保存/载入 json 配置 |

> 注：安卓端 Excel 读写依赖较重，改用 **CSV 导出**（Excel 可直接打开），更稳。

## 三种把它变成手机 APP 的方式

### 方式 A：云端一键打包（最省事，推荐）
1. 在 GitHub 新建一个仓库，把本 `tank_android` 目录里**所有文件**上传上去（保持目录结构）。
2. 进入仓库 → **Actions** → 左侧选 **Build Android APK** → 点 **Run workflow**。
3. 等约 20–60 分钟（首次会更久），跑完在该次运行页面底部 **Artifacts** 下载 `tankvolume-apk.zip`，
   解压得到 `*.apk`，传到安卓手机安装即可。
> 也可 `git tag v1.0 && git push --tags` 自动触发。

### 方式 B：自己电脑本地打包（需 Linux / WSL / Mac）
```bash
# 建议 Ubuntu/WSL
sudo apt-get update
sudo apt-get install -y python3-pip build-essential git unzip openjdk-17-jdk \
  autoconf automake libtool pkg-config zlib1g-dev libncurses5-dev cmake libffi-dev libssl-dev
pip install --upgrade buildozer cython==0.29.36
cd tank_android
buildozer android debug        # 产出 bin/*.apk
```
> Windows 原生不支持 Buildozer，请用 **WSL(Ubuntu)** 或方式 A 云端。

### 方式 C：先电脑跑起来看效果
```bash
pip install kivy numpy
cd tank_android
python main.py
```

## 安装到手机
- APK 传到安卓手机 → 允许“安装未知来源应用” → 点击安装。
- 首次打开会在应用目录生成 `tank_setting.json`（保存舱容表与记录）。

## 常见问题
- **编译失败多为网络/依赖下载**：GitHub Actions 云端网络更稳，优先用方式 A。
- **语音不响**：确认手机 TTS 已安装中文语音数据（系统设置→语音）。
- **numpy 编译慢/失败**：buildozer.spec 已按纯轮子思路配置，一般可直接过；若失败可在 Actions 重试一次。
