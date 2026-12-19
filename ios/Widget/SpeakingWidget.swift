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

// WidgetKit normally opens the app on a tap. A local intent handles the tap in place.
struct StayOnWidgetIntent: AppIntent {
    static var title: LocalizedStringResource = "保持小组件"
    static var openAppWhenRun: Bool = false
    func perform() async throws -> some IntentResult { .result() }
}

struct SpeakingWidgetView: View {
    let entry: SpeakingEntry
    private var content: some View {
        VStack(alignment: .center, spacing: 6) {
            Text(entry.phrase?.text ?? "")
                .font(.system(size: StudyStore.widgetSize, weight: .semibold))
            Text(entry.phrase?.translation ?? "")
                .font(.system(size: StudyStore.widgetSize * 0.78))
        }
        .foregroundStyle(StudyStore.fontColor)
        .multilineTextAlignment(.center)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .center)
        .padding(16)
        .contentShape(Rectangle())
    }
    var body: some View {
        Group {
            if StudyStore.widgetLocked {
                Button(intent: StayOnWidgetIntent()) { content }.buttonStyle(.plain)
            } else {
                content
            }
        }
        .containerBackground(for: .widget) { StudyStore.widgetBackground }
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
        .description("支持透明或纯色背景的居中口语组件")
        .supportedFamilies([.systemMedium])
        .contentMarginsDisabled()
    }
}
