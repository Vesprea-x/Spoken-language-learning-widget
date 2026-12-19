# 每日口语

Android 和 iOS 原生桌面口语组件。界面采用米白底色、烟青色控件和白底简笔猫图标。

## 使用

- 左上角菜单切换语言和生活场景，右上角喇叭朗读当前句子。
- 组件和应用显示原文及中文翻译。选择「熟悉」后立即换句，熟悉记录保留在本机。
- 每天按本地日期选择句子，自动绕过已熟悉句子。菜单中可以重置记录。
- 朗读依赖设备的语音引擎和对应语言语音包。点击组件上的菜单或喇叭会打开应用。

## 句库

英语 3,408 条，日语、韩语、西班牙语各 3,376 条。场景包括起床穿衣、洗漱、饮食、工作学习、出行、聊天娱乐、家务、手工、购物健康、居家用品和睡觉。

句库由场景词汇、活动和句型组合生成，并包含独立编写的聊天句子。组合句存在重复句式，部分表达仍需要母语者审校。

编辑 `tools/vocabulary.txt`、`tools/activities.txt` 或 `tools/conversations.txt` 后运行

```sh
python tools/generate_phrases.py
python tools/sync_phrases.py
python tools/check_project.py
```

`phrases.json` 是生成后的主句库。也可以直接编辑它，再运行同步脚本。每条句子需保留唯一 ID、语言代码、类别、原文和中文翻译。重新生成会覆盖直接编辑的内容。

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

需要 iOS 17 或更新版本。添加系统中号组件，iOS 不支持精确指定 1×4 网格。系统决定组件刷新时间，可能有所延迟。

## 验证

`python tools/check_project.py` 检查句库副本和原生 XML。Android 可使用上述脚本编译。iOS 需要在 Mac 上编译和真机验证。
