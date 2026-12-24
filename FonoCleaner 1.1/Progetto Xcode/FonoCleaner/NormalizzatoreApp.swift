import SwiftUI
import AppKit

@main
struct NormalizzatoreApp: App {
    @NSApplicationDelegateAdaptor(Uscita.self) private var uscita

    var body: some Scene {
        WindowGroup {
            ContentView()
                .frame(minWidth: 820, minHeight: 640)
        }
        .windowStyle(.hiddenTitleBar)
        .windowResizability(.contentSize)
        .commands {
            // (1.1) la finestra Informazioni dell'app, nella sua lingua e con i suoi colori
            CommandGroup(replacing: .appInfo) {
                Button(Uscita.testo("about.menu")) { FinestraInformazioni.mostra() }
            }
            // una finestra sola: due lavorerebbero sugli stessi file senza saperlo
            CommandGroup(replacing: .newItem) { }
        }
    }
}

/// (1.1) Se si esce mentre l'app lavora, prima chiede conferma e ferma tutto.
@MainActor
final class Uscita: NSObject, NSApplicationDelegate {
    /// I menu si costruiscono prima della finestra: leggo la lingua per conto mio.
    static func testo(_ k: String) -> String {
        if let m = AppModel.attivo { return m.L(k) }
        let t = Strings.table[k]
        return AppModel.linguaIniziale() == .it ? (t?.it ?? k) : (t?.en ?? k)
    }

    func applicationShouldTerminate(_ sender: NSApplication) -> NSApplication.TerminateReply {
        guard let m = AppModel.attivo, m.occupato else { return .terminateNow }
        let a = NSAlert()
        a.messageText = m.L("esci.titolo")
        a.informativeText = m.L("esci.testo")
        a.addButton(withTitle: m.L("esci.no"))
        a.addButton(withTitle: m.L("esci.si"))
        guard a.runModal() == .alertSecondButtonReturn else { return .terminateCancel }
        m.fermaTutto()
        return .terminateNow
    }
}
