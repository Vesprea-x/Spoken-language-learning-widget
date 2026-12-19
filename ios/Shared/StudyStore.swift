import Foundation
import SwiftUI

struct Phrase: Codable, Identifiable {
    let id: String
    let language: String
    let category: String
    let text: String
    let translation: String
    var sourceId: Int? = nil
    var author: String? = nil
    var translationId: Int? = nil
    var translationAuthor: String? = nil
    var translationViaEnglishId: Int? = nil
}

enum StudyStore {
    static let group = "group.com.dailyspeaking.shared"
    static let defaults = UserDefaults(suiteName: group)!
    static let phrases: [Phrase] = {
        guard let url = Bundle.main.url(forResource: "phrases", withExtension: "json"),
              let data = try? Data(contentsOf: url),
              let phrases = try? JSONDecoder().decode([Phrase].self, from: data) else { return [] }
        return phrases
    }()
    static var known: Set<String> {
        Set(defaults.stringArray(forKey: "known") ?? [])
    }
    static var languages: [String] { Array(Set(phrases.map(\.language))).sorted() }
    static var language: String {
        get { defaults.string(forKey: "language") ?? "en" }
        set { defaults.set(newValue, forKey: "language") }
    }
    static var categories: [String] { Array(Set(phrases.map(\.category))).sorted() }
    static var category: String {
        get { defaults.string(forKey: "category") ?? "全部" }
        set { defaults.set(newValue, forKey: "category") }
    }
    static var widgetLocked: Bool {
        get { defaults.bool(forKey: "widgetLocked") }
        set { defaults.set(newValue, forKey: "widgetLocked"); defaults.removeObject(forKey: "locked") }
    }
    static var widgetSize: Double {
        get { defaults.object(forKey: "widgetSize") as? Double ?? 18 }
        set { defaults.set(newValue, forKey: "widgetSize") }
    }
    static let palette = [
        (name: "深灰", hex: "303735"), (name: "黑色", hex: "000000"),
        (name: "白色", hex: "FFFFFF"), (name: "灰色", hex: "808080"),
        (name: "蓝色", hex: "3976C2"), (name: "绿色", hex: "408060"),
        (name: "烟青色", hex: "668985"), (name: "橙色", hex: "D1873A"),
        (name: "紫色", hex: "8856A6")
    ]
    static var colorHex: String {
        get { defaults.string(forKey: "fontColor") ?? "303735" }
        set { defaults.set(newValue, forKey: "fontColor") }
    }
    static var fontColor: Color {
        color(colorHex)
    }
    static func color(_ hex: String) -> Color {
        let value = UInt32(hex, radix: 16) ?? 0x303735
        return Color(red: Double((value >> 16) & 255) / 255,
                     green: Double((value >> 8) & 255) / 255,
                     blue: Double(value & 255) / 255)
    }
    static let backgrounds = [
        (name: "透明", hex: ""), (name: "米白", hex: "F8F4E9")
    ] + palette
    static var backgroundHex: String {
        get { defaults.string(forKey: "widgetBackground") ?? "" }
        set { defaults.set(newValue, forKey: "widgetBackground") }
    }
    static var widgetBackground: Color {
        backgroundHex.isEmpty ? .clear : color(backgroundHex)
    }
    static let decorations = [
        (name: "无装饰", value: "none"), (name: "月亮", value: "moon"),
        (name: "花朵", value: "flower"), (name: "太阳", value: "sun"), (name: "藤蔓", value: "vine")
    ]
    static var widgetDecoration: String {
        get { defaults.string(forKey: "widgetDecoration") ?? "flower" }
        set { defaults.set(newValue, forKey: "widgetDecoration") }
    }
    static var showsDecoration: Bool { !backgroundHex.isEmpty && widgetDecoration != "none" }
    static func mark(_ id: String) {
        var ids = known
        ids.insert(id)
        defaults.set(Array(ids), forKey: "known")
    }
    static func reset() { defaults.removeObject(forKey: "known") }
    static func phrase(on date: Date) -> Phrase? {
        let available = phrases.filter { $0.language == language && (category == "全部" || $0.category == category) }
        guard !available.isEmpty else { return nil }
        let calendar = Calendar(identifier: .gregorian)
        let epoch = calendar.date(from: DateComponents(year: 1970, month: 1, day: 1))!
        let day = calendar.dateComponents([.day], from: epoch, to: calendar.startOfDay(for: date)).day ?? 0
        let start = ((day % available.count) + available.count) % available.count
        let ids = known
        for offset in 0..<available.count {
            let phrase = available[(start + offset) % available.count]
            if !ids.contains(phrase.id) { return phrase }
        }
        return nil
    }
}
