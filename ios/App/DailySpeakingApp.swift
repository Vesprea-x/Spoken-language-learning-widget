import SwiftUI
import AVFoundation
import WidgetKit

@main
struct DailySpeakingApp: App {
    var body: some Scene {
        WindowGroup { StudyView() }
    }
}

struct StudyView: View {
    private let paper = Color(red: 0.97, green: 0.96, blue: 0.91)
    private let teal = Color(red: 0.40, green: 0.54, blue: 0.52)
    private let ink = Color(red: 0.19, green: 0.22, blue: 0.21)
    @State private var speech = AVSpeechSynthesizer()
    @State private var revision = 0
    @State private var confirmReset = false
    @State private var showColor = false
    @State private var colorInput = ""
    @State private var invalidColor = false
    @State private var showSource = false

    private func speak(_ phrase: Phrase) {
        speech.stopSpeaking(at: .immediate)
        let utterance = AVSpeechUtterance(string: phrase.text)
        utterance.voice = AVSpeechSynthesisVoice(language: phrase.language)
        speech.speak(utterance)
    }

    private func changed() {
        revision += 1
        WidgetCenter.shared.reloadAllTimelines()
    }
    private func languageName(_ code: String) -> String {
        switch code {
        case "en": return "英语"
        case "ja": return "日语"
        case "ko": return "韩语"
        case "es": return "西班牙语"
        default: return Locale.current.localizedString(forLanguageCode: code) ?? code
        }
    }
    var body: some View {
        let _ = revision
        let phrase = StudyStore.phrase(on: Date())
        ZStack {
            paper.ignoresSafeArea()
            VStack(spacing: 20) {
                HStack {
                    Menu {
                        Menu("切换语言") {
                            ForEach(StudyStore.languages, id: \.self) { code in
                                Button {
                                    StudyStore.language = code
                                    changed()
                                } label: {
                                    if code == StudyStore.language { Label(languageName(code), systemImage: "checkmark") }
                                    else { Text(languageName(code)) }
                                }
                            }
                        }
                        Menu("语言类别") {
                            ForEach(["全部"] + StudyStore.categories, id: \.self) { category in
                                Button {
                                    StudyStore.category = category
                                    changed()
                                } label: {
                                    if category == StudyStore.category { Label(category, systemImage: "checkmark") }
                                    else { Text(category) }
                                }
                            }
                        }
                        Button("字体颜色") {
                            colorInput = StudyStore.colorHex
                            showColor = true
                        }
                        Button(phrase?.id != nil && phrase?.id == StudyStore.locked ? "解除句子锁定" : "锁定当前句子") {
                            if phrase?.id != nil && phrase?.id == StudyStore.locked { StudyStore.unlock() }
                            else if let phrase { StudyStore.lock(phrase.id) }
                            changed()
                        }
                        Button("重置熟悉记录") { confirmReset = true }
                        Button("语料来源") { showSource = true }
                    } label: {
                        Image(systemName: "line.3.horizontal").font(.title2)
                            .frame(width: 48, height: 48)
                    }
                    .accessibilityLabel("语言和类别")
                    Spacer()
                    Button {
                        guard let phrase else { return }
                        speak(phrase)
                    } label: {
                        Image(systemName: "speaker.wave.2").font(.title2)
                            .frame(width: 48, height: 48)
                    }
                    .accessibilityLabel("朗读")
                    .disabled(phrase == nil)
                }
                .foregroundStyle(teal)
                Spacer()
                Text(phrase?.text ?? "✓")
                    .font(.system(size: 28, weight: .medium))
                    .foregroundStyle(ink)
                    .multilineTextAlignment(.center)
                Text(phrase?.translation ?? "当前分类已全部熟悉")
                    .font(.system(size: 19))
                    .foregroundStyle(teal)
                    .multilineTextAlignment(.center)
                Spacer()
                if let phrase {
                    HStack(spacing: 4) {
                        Text("不熟悉")
                            .frame(maxWidth: .infinity, minHeight: 48)
                            .foregroundStyle(.white)
                            .background(teal, in: RoundedRectangle(cornerRadius: 14))
                        Button {
                            StudyStore.mark(phrase.id)
                            changed()
                        } label: {
                            Text("熟悉").frame(maxWidth: .infinity, minHeight: 48)
                                .foregroundStyle(ink)
                        }
                    }
                    .padding(4)
                    .background(teal.opacity(0.22), in: RoundedRectangle(cornerRadius: 18))
                } else {
                    Button("重置熟悉记录") { confirmReset = true }.tint(teal)
                }
            }
            .padding(20)
        }
        .alert("字体颜色", isPresented: $showColor) {
            TextField("六位颜色代码", text: $colorInput)
            Button("保存") {
                let hex = colorInput.trimmingCharacters(in: .whitespacesAndNewlines)
                    .replacingOccurrences(of: "#", with: "")
                if hex.count == 6 && UInt32(hex, radix: 16) != nil {
                    StudyStore.colorHex = hex
                    changed()
                } else { invalidColor = true }
            }
            Button("默认") { StudyStore.colorHex = "303735"; changed() }
            Button("取消", role: .cancel) {}
        } message: {
            Text("输入六位十六进制颜色，例如 FFFFFF")
        }
        .alert("颜色格式无效", isPresented: $invalidColor) {
            Button("确定", role: .cancel) {}
        }
        .sheet(isPresented: $showSource) {
            NavigationStack {
                List {
                    Section("语料许可") {
                        Link("Tatoeba", destination: URL(string: "https://tatoeba.org")!)
                        Link("CC BY 2.0 FR", destination: URL(string: "https://creativecommons.org/licenses/by/2.0/fr/")!)
                    }
                    if let phrase, let id = phrase.sourceId {
                        Section("当前原文") {
                            Text(phrase.author ?? "")
                            Link("查看原文", destination: URL(string: "https://tatoeba.org/en/sentences/show/\(id)")!)
                        }
                        if let translationId = phrase.translationId {
                            Section("中文翻译") {
                                Text(phrase.translationAuthor ?? "")
                                Link("查看翻译", destination: URL(string: "https://tatoeba.org/en/sentences/show/\(translationId)")!)
                                if phrase.translationViaEnglishId != nil { Text("通过英文关联匹配") }
                            }
                        }
                    }
                }
                .navigationTitle("语料来源")
                .toolbar { Button("关闭") { showSource = false } }
            }
        }
        .confirmationDialog("恢复所有已标记熟悉的句子？", isPresented: $confirmReset) {
            Button("重置", role: .destructive) {
                StudyStore.reset()
                changed()
            }
        }
    }
}
