import Foundation

struct Phrase: Codable, Identifiable {
    let id: String
    let language: String
    let category: String
    let text: String
    let translation: String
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
