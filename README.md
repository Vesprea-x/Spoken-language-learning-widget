# 每日口语

Android 和 iOS 原生桌面口语组件。应用界面采用米白底色、烟青色控件和白底简笔猫图标。桌面组件支持透明和纯色背景。

## 使用

- 桌面组件仅显示原文及中文翻译。解锁时点击组件打开应用，锁定时点击不会打开应用。
- 在应用内通过菜单切换语言和生活场景，设置桌面组件字体大小和颜色，锁定或解锁桌面组件。
- 字体颜色从深灰、黑、白、灰、蓝、绿、烟青、橙和紫色中选择。字号提供 12 至 28 的档位。翻译字号按比例缩放。
- 在「组件背景」选择透明、米白或其他纯色。原文和翻译均水平、垂直居中显示。
- 纯色背景使用圆角，可在「组件装饰」选择月亮、花朵、太阳、藤蔓或无装饰。透明背景始终隐藏装饰。
- 应用右上角喇叭朗读当前句子。选择「熟悉」后立即换句，熟悉记录保留在本机。
- 每天按本地日期选择句子，自动绕过已熟悉句子。菜单中可以重置记录。
- 朗读依赖设备的语音引擎和对应语言语音包。组件锁定不影响每日换句。字体设置仅影响桌面组件。

## 句库

英语、日语、韩语、西班牙语各 3,500 条。句子选自 Tatoeba 的社区贡献语料，优先选择对话表达，并过滤近似的替词句式。类别根据关键词自动标注。

语料来自 [Tatoeba](https://tatoeba.org)，采用 [CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/) 许可。每条记录包含原文和翻译的作者及句子编号。应用内的「语料来源」可查看当前句子的出处。部分中文翻译通过英文关联匹配，标记在 `translationViaEnglishId` 中。文本经过标点规范化，中文经过简繁转换。语料仍需人工审校，尤其是间接翻译。

主句库为 `phrases.json`。如需重新从公开语料筛选，先安装 `opencc-python-reimplemented`，再运行

```sh
python tools/download_tatoeba.py
python tools/select_tatoeba.py
python tools/sync_phrases.py
python tools/check_project.py
```

下载文件保存在忽略提交的 `.corpus-cache`。重新筛选会覆盖主句库，且结果可能随上游数据更新而变化。直接编辑主句库后，运行同步和检查脚本即可。

## Android

已生成 [调试 APK](android/artifacts/daily-speaking-debug.apk)。安装后长按桌面添加「每日口语」组件。组件以四列一行作为目标尺寸，实际大小由启动器决定。

用 Android Studio 打开 `android` 目录，或在当前 Windows 环境中重新打包

```sh
python tools/build_android.py
```

脚本默认使用本机 SDK 37.0、Build Tools 36.0.0 和 Android Studio 自带 JDK。可通过 `--sdk`、`--platform`、`--build-tools`、`--jdk` 调整。请保留 `android/.local-build/debug.keystore` 以便后续覆盖安装。

## iOS

在 Mac 上用 Xcode 打开 `ios/DailySpeaking.xcodeproj`。选择应用和组件目标的开发团队，配置唯一的 Bundle Identifier 和共享 App Group。

默认组名为 `group.com.dailyspeaking.shared`。如需更改，请同时修改 `ios/Shared/Shared.entitlements` 和 `ios/Shared/StudyStore.swift`，并为两个目标配置该组。

需要 iOS 17 或更新版本。添加系统中号组件，iOS 不支持精确指定 1×4 网格。系统决定组件刷新时间，可能有所延迟。锁定时组件使用本地空操作意图处理点击。系统的桌面外观设置可能改变组件背景和文字呈现。

## 验证

`python tools/check_project.py` 检查句库副本和原生 XML。Android 可使用上述脚本编译。iOS 需要在 Mac 上编译和真机验证。
