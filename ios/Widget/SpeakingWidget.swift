import SwiftUI
import WidgetKit
import AppIntents

struct SpeakingEntry: TimelineEntry {
    let date: Date
    let phrase: Phrase?
}

struct SpeakingProvider: TimelineProvider {
    func placeholder(in context: Context) -> SpeakingEntry {
        SpeakingEntry(date: Date(), phrase: Phrase(id: "sample", language: "en", category: "聊天娱乐", text: "How's it going?", translation: "最近怎么样？"))
    }
    func getSnapshot(in context: Context, completion: @escaping (SpeakingEntry) -> Void) {
        completion(SpeakingEntry(date: Date(), phrase: StudyStore.phrase(on: Date())))
    }
    func getTimeline(in context: Context, completion: @escaping (Timeline<SpeakingEntry>) -> Void) {
        let now = Date()
        let calendar = Calendar.current
        let midnight = calendar.startOfDay(for: now)
        var entries = [SpeakingEntry(date: now, phrase: StudyStore.phrase(on: now))]
        for day in 1...7 {
            if let date = calendar.date(byAdding: .day, value: day, to: midnight) {
                entries.append(SpeakingEntry(date: date, phrase: StudyStore.phrase(on: date)))
            }
        }
        completion(Timeline(entries: entries, policy: .atEnd))
    }
}

struct MarkKnownIntent: AppIntent {
    static var title: LocalizedStringResource = "标记熟悉"
    @Parameter(title: "句子编号") var phraseID: String
    init() {}
    init(phraseID: String) { self.phraseID = phraseID }
    func perform() async throws -> some IntentResult {
        StudyStore.mark(phraseID)
        WidgetCenter.shared.reloadAllTimelines()
        return .result()
    }
}

struct SpeakingWidgetView: View {
    let entry: SpeakingEntry
    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack {
                Link(destination: URL(string: "dailyspeaking://menu")!) {
                    Image(systemName: "line.3.horizontal")
                }
                Spacer()
                Link(destination: URL(string: "dailyspeaking://speak")!) {
                    Image(systemName: "speaker.wave.2")
                }
            }
            .foregroundStyle(Color(red: 0.40, green: 0.54, blue: 0.52))
            HStack(spacing: 8) {
              VStack(alignment: .leading, spacing: 3) {
                Text(entry.phrase?.text ?? "All caught up!")
                    .font(.system(size: 17, weight: .semibold))
                    .foregroundStyle(Color(red: 0.19, green: 0.22, blue: 0.21))
                Text(entry.phrase?.translation ?? "已全部熟悉，请打开应用重置")
                    .font(.system(size: 13))
                    .foregroundStyle(Color(red: 0.40, green: 0.54, blue: 0.52))
              }
              .frame(maxWidth: .infinity, alignment: .leading)
              if let phrase = entry.phrase {
                Button(intent: MarkKnownIntent(phraseID: phrase.id)) {
                    Text("熟悉").font(.caption).foregroundStyle(.white)
                }
                .buttonStyle(.bordered)
                .tint(Color(red: 0.40, green: 0.54, blue: 0.52))
              }
            }
        }
        .containerBackground(for: .widget) {
            Color(red: 0.97, green: 0.96, blue: 0.91)
        }
    }
}

@main
struct SpeakingWidget: Widget {
    let kind = "DailySpeaking"
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: kind, provider: SpeakingProvider()) { entry in
            SpeakingWidgetView(entry: entry)
        }
        .configurationDisplayName("每日口语")
        .description("每天一句英语，点击熟悉后换一句。")
        .supportedFamilies([.systemMedium])
    }
}
