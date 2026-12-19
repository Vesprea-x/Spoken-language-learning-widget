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

struct OrnamentShape: Shape {
    let kind: String
    func path(in rect: CGRect) -> Path {
        func point(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: x, y: y) }
        var p = Path()
        switch kind {
        case "moon":
            p.move(to: point(17, 3))
            p.addCurve(to: point(12, 20), control1: point(7, 5), control2: point(5, 15))
            p.addCurve(to: point(25, 15), control1: point(17, 24), control2: point(23, 20))
            p.addCurve(to: point(17, 3), control1: point(17, 19), control2: point(11, 10))
            p.closeSubpath()
            p.move(to: point(22, 3))
            for v in [(23.0, 6.0), (26, 7), (23, 8), (22, 11), (21, 8), (18, 7), (21, 6)] {
                p.addLine(to: point(v.0, v.1))
            }
            p.closeSubpath()
        case "sun":
            p.addEllipse(in: CGRect(x: 8, y: 8, width: 12, height: 12))
            for (a, b) in [(point(14, 2), point(14, 5)), (point(14, 23), point(14, 26)),
                           (point(2, 14), point(5, 14)), (point(23, 14), point(26, 14)),
                           (point(5, 5), point(8, 8)), (point(20, 20), point(23, 23)),
                           (point(5, 23), point(8, 20)), (point(20, 8), point(23, 5))] {
                p.move(to: a); p.addLine(to: b)
            }
        case "vine":
            p.move(to: point(3, 25))
            p.addCurve(to: point(24, 3), control1: point(8, 19), control2: point(11, 11))
            p.move(to: point(8, 19))
            p.addCurve(to: point(3, 12), control1: point(2, 18), control2: point(3, 12))
            p.addCurve(to: point(8, 19), control1: point(9, 12), control2: point(11, 16))
            p.move(to: point(17, 9))
            p.addCurve(to: point(26, 5), control1: point(19, 4), control2: point(24, 6))
            p.addCurve(to: point(17, 9), control1: point(25, 11), control2: point(21, 13))
            p.move(to: point(10, 16))
            p.addCurve(to: point(22, 18), control1: point(16, 13), control2: point(21, 17))
            p.addCurve(to: point(10, 16), control1: point(17, 22), control2: point(12, 20))
        default:
            p.move(to: point(14, 10))
            p.addCurve(to: point(10, 13), control1: point(8, 1), control2: point(4, 9))
            p.addCurve(to: point(12, 18), control1: point(0, 12), control2: point(3, 22))
            p.addCurve(to: point(17, 18), control1: point(10, 28), control2: point(20, 26))
            p.addCurve(to: point(19, 13), control1: point(26, 23), control2: point(29, 13))
            p.addCurve(to: point(14, 10), control1: point(26, 6), control2: point(17, 2))
            p.closeSubpath()
            p.addEllipse(in: CGRect(x: 11, y: 13, width: 6, height: 5))
        }
        return p.applying(CGAffineTransform(scaleX: rect.width / 28, y: rect.height / 28))
            .applying(CGAffineTransform(translationX: rect.minX, y: rect.minY))
    }
}

struct WidgetBackdrop: View {
    private let gold = Color(red: 0.70, green: 0.54, blue: 0.33)
    private var ornament: some View {
        OrnamentShape(kind: StudyStore.widgetDecoration)
            .stroke(gold, style: StrokeStyle(lineWidth: 1.5, lineCap: .round, lineJoin: .round))
            .frame(width: 28, height: 28)
            .padding(8)
    }
    var body: some View {
        ZStack {
            RoundedRectangle(cornerRadius: 24).fill(StudyStore.widgetBackground)
            if StudyStore.showsDecoration {
                VStack {
                    HStack { ornament; Spacer() }
                    Spacer(minLength: 0)
                    HStack { Spacer(); ornament.rotationEffect(.degrees(180)) }
                }
            }
        }
        .clipShape(RoundedRectangle(cornerRadius: 24))
        .accessibilityHidden(true)
    }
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
        .padding(.horizontal, StudyStore.showsDecoration ? 36 : 16)
        .padding(.vertical, 12)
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
        .containerBackground(for: .widget) { WidgetBackdrop() }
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
