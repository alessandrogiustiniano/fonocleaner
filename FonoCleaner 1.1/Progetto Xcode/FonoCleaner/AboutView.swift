import SwiftUI
import AppKit

/// (1.1) Contatti e indirizzi dell'app.
enum AppInfo {
    static let autore = "Alessandro Giustiniano"
    static let mail = "alessandrogiustiniano@proton.me"
    static let github = "https://github.com/alessandrogiustiniano/fonocleaner"
    static let kofi = "https://ko-fi.com/alessandrogiustiniano"
    static var versione: String {
        Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? ""
    }
    static func apri(_ indirizzo: String) {
        if let u = URL(string: indirizzo) { NSWorkspace.shared.open(u) }
    }
}

/// (1.1) La finestra "Informazioni su FonoCleaner", con lo stesso aspetto di quella di Teca.
/// È un pannello: i tasti dell'app non la riguardano (vedi installaTastiera).
@MainActor
enum FinestraInformazioni {
    private static var pannello: NSPanel?

    static func mostra() {
        let L: (String) -> String = AppModel.attivo.map { m in { m.L($0) } } ?? { Uscita.testo($0) }
        // rifatta ogni volta: segue la lingua e il tema del momento
        let gia = pannello?.isVisible == true ? pannello?.frame.origin : nil
        pannello?.close()
        let vista = NSHostingView(rootView: AboutView(L: L, chiudi: { pannello?.close() })
            .preferredColorScheme(Tema.chiaro ? .light : .dark))
        let p = NSPanel(contentRect: NSRect(origin: .zero, size: vista.fittingSize),
                        styleMask: [.titled, .closable], backing: .buffered, defer: false)
        p.title = L("about.menu")
        p.appearance = NSAppearance(named: Tema.chiaro ? .aqua : .darkAqua)
        p.isReleasedWhenClosed = false
        p.hidesOnDeactivate = false
        p.contentView = vista
        if let o = gia { p.setFrameOrigin(o) } else { p.center() }
        pannello = p
        p.makeKeyAndOrderFront(nil)
    }
}

@MainActor
struct AboutView: View {
    let L: (String) -> String
    let chiudi: () -> Void

    var body: some View {
        VStack(spacing: 0) {
            Image(nsImage: NSApplication.shared.applicationIconImage)
                .resizable().interpolation(.high)
                .frame(width: 92, height: 92)
            Text("FonoCleaner")
                .font(Tema.serif(30, relativeTo: .largeTitle)).foregroundColor(Tema.ink(1))
                .padding(.top, 12)
            Text(String(format: L("about.versione"), AppInfo.versione))
                .font(Tema.serif(15)).italic().foregroundColor(Tema.sub)
                .padding(.top, 3)
            Text(L("about.desc"))
                .font(.system(size: 13)).foregroundColor(Tema.ink(1))
                .multilineTextAlignment(.center)
                .fixedSize(horizontal: false, vertical: true)
                .padding(.top, 16)
            Text(AppInfo.autore)
                .font(Tema.serif(16)).foregroundColor(Tema.ink(1))
                .padding(.top, 18)
            Button { AppInfo.apri("mailto:" + AppInfo.mail) } label: {
                Text(AppInfo.mail).font(.system(size: 13)).foregroundColor(Tema.ink(1))
            }
            .buttonStyle(.plain)
            .padding(.top, 4)
            HStack(spacing: 10) {
                pulsante(L("about.guida")) {
                    if let p = ScriptRunner.bundledResource("README", ext: "html") {
                        NSWorkspace.shared.open(URL(fileURLWithPath: p))
                    }
                }
                pulsante("GitHub") { AppInfo.apri(AppInfo.github) }
                pulsante("Ko-fi") { AppInfo.apri(AppInfo.kofi) }
            }
            .padding(.top, 16)
            Rectangle().fill(Tema.linea).frame(height: 1).padding(.top, 18)
            VStack(alignment: .leading, spacing: 14) {
                sezione(L("about.privacy.t"), L("about.privacy"))
                sezione(L("about.terzi.t"), L("about.terzi"))
                sezione(L("about.licenza.t"), L("about.licenza"))
                sezione(L("about.kofi.t"), L("about.kofi"))
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.top, 18)
        }
        .padding(.horizontal, 28).padding(.top, 34).padding(.bottom, 34)
        .frame(width: 490)
        .background(Tema.bg)
        .background(Button("") { chiudi() }.keyboardShortcut(.cancelAction).opacity(0))      // Esc chiude
    }

    private func pulsante(_ testo: String, _ azione: @escaping () -> Void) -> some View {
        Button(action: azione) {
            Text(testo).font(.system(size: 13)).foregroundColor(Tema.accent)
                .padding(.horizontal, 12).padding(.vertical, 5)
                .background(RoundedRectangle(cornerRadius: 6).fill(Tema.card))
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }

    private func sezione(_ titolo: String, _ testo: String) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(titolo).font(Tema.serif(15)).foregroundColor(Tema.ink(1))
            Text(testo).font(.system(size: 12)).foregroundColor(Tema.sub)
                .fixedSize(horizontal: false, vertical: true)
        }
    }
}
