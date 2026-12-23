import SwiftUI
import UniformTypeIdentifiers

struct ContentView: View {
    @StateObject private var model = AppModel()
    @State private var showDeleteConfirm = false
    @State private var deleteTypedText = ""
    @State private var dropTargeted = false
    @State private var showInplaceConfirm = false
    @State private var binDaEliminare: ControlloDati.Bin? = nil
    @State private var mostraMono = false
    @State private var mostraLunghi = false
    @State private var sezioniAperte: Set<String> = []     // Salute › Resoconto
    @State private var showResampleInplaceConfirm = false
    @State private var showFlowHelp = false
    @State private var confermaTag = false   // conferma prima di togliere i tag
    @State private var keyMonitor: Any? = nil   // lettore tasti della finestra
    @State private var foglio: Foglio? = nil     // (1.2) pannello Opzioni aperto
    @State private var altezzaFoglio: CGFloat = 300   // (1.2) altezza del contenuto delle Opzioni

    // identificatore della scheda attiva (per animare il cambio)
    var tabID: Int {
        switch model.tab {
        case .normalizza: return 0; case .ricampiona: return 1
        case .rinomina: return 2; case .pulizia: return 3
        }
    }

    // palette
    // fondo: blu tenue molto scuro (dark mode), poco saturo, con una punta di ciano
    var bg: Color { Tema.bg }
    var bg2: Color { Tema.bg2 }
    var card: Color { Tema.card }
    var cardTop: Color { Tema.cardTop }
    var accent: Color { Tema.accent }       // salvia (primario)
    var accent2: Color { Tema.accent2 }     // albicocca (attenzione)
    var blu: Color { Tema.blu }             // pervinca (navigazione/info)
    var bluSoft: Color { Tema.bluSoft }
    var rosso: Color { Tema.rosso }         // rosa antico: stop / interrompi

    var body: some View {
        ZStack {
            LinearGradient(colors: [bg, bg2], startPoint: .top, endPoint: .bottom)
                .ignoresSafeArea()
            VStack(spacing: 0) {
                header
                // (1.2) filo sottile come in Teca
                Rectangle().fill(Tema.linea).frame(height: 0.5)
                ScrollViewReader { pagina in
                ScrollView(.vertical, showsIndicators: true) {
                    VStack(spacing: 18) {
                        if model.schermata == .home {
                            homeView
                        } else {
                            // (1.2) pannello di dettaglio: il titolo e il pulsante Home stanno in alto,
                            // sulla riga del logo; qui solo la cartella e gli strumenti
                            if !envReadyForTab || model.bootstrapRunning { envCard }
                            folderCard
                            VStack(spacing: 18) {
                                switch model.schermata {
                                case .suono:
                                    strumento(model.L("rs.label"), model.L("rs.sotto"), guida: "ricampiona", foglio: .ricampiona) {
                                        resampleActionCard
                                    }
                                    progressoSe(.ricampiona)      // log sotto Ricampiona
                                    strumento(model.L("norm.params"), model.L("norm.sotto"), guida: "normalizza", foglio: .normalizza) {
                                        actionCard
                                    }
                                    progressoSe(.normalizza)      // log sotto Normalizza
                                case .ordine:
                                    strumento(model.L("str.pulizia"), model.L("cl.sotto"), guida: "pulizia", foglio: .pulizia) {
                                        cleanupActionCard
                                    }
                                    progressoSe(.pulizia)         // log sotto Pulizia
                                    strumento(model.L("str.rinomina"), model.L("ren.sotto"), guida: "rinomina", foglio: .rinomina) {
                                        renameActionCard
                                    }
                                    progressoSe(.rinomina)        // log sotto Rinomina
                                    strumento(model.L("str.tag"), model.L("tag.sotto"), guida: "tag", foglio: .tag) {
                                        tagActionCard
                                    }
                                    progressoSe(.tag)             // log sotto Tag
                                case .salute:
                                    // Salute: i controlli come rettangoli da spuntare, poi il resoconto
                                    controlloCard
                                    controlloRisultati
                                    // (1.2) avanzamento sotto il blocco da cui parte, come nelle altre schede
                                    if !model.saluteDaRiparazioni { progressoSe(.salute) }
                                    riparazioniCard
                                    if model.saluteDaRiparazioni { progressoSe(.salute) }
                                case .avvioVeloce:
                                    avvioVeloceCard
                                    // l'avvio veloce passa per varie fasi: mostro il log
                                    // qualunque sia l'operazione in corso
                                    if model.running || model.finished { progressCard }
                                case .home: EmptyView()
                                }
                            }
                            .transition(.opacity)
                        }
                    }
                    // (1.2) colonna centrata e non più larga di così, come in Teca
                    .padding(.horizontal, 28).padding(.vertical, 20)
                    .frame(maxWidth: 860, alignment: .leading)
                    .frame(maxWidth: .infinity)
                    .coordinateSpace(name: "tasti")
                }
                .modifier(ScrollFluido())
                .onPreferenceChange(TastiChiave.self) { v in aggiornaTasti(v) }
                .onChange(of: model.fuoco) { f in       // l'elemento scelto resta sempre in vista
                    guard let f = f else { return }
                    withAnimation(.easeInOut(duration: 0.15)) { pagina.scrollTo("tasto." + f) }
                }
                .animation(.easeInOut(duration: 0.28), value: model.schermata)
                // (1.2) le opzioni di ogni strumento, in un pannello a parte
                .sheet(item: $foglio) { f in foglioOpzioni(f) }
                // (1.2) in Salute, appena parte un'operazione porto in vista il suo avanzamento
                .onChange(of: model.running) { inCorso in
                    guard inCorso, model.schermata == .salute, model.opAttiva == .salute else { return }
                    DispatchQueue.main.asyncAfter(deadline: .now() + 0.35) {
                        withAnimation(.easeInOut(duration: 0.3)) { pagina.scrollTo("avanzamento", anchor: .center) }
                    }
                }
                }
                if envReadyForTab && !model.bootstrapRunning {
                    statusBar
                }
            }
            .id(model.temaChiaro)      // cambiando tema ridisegno tutto con i nuovi colori
        }
        .preferredColorScheme(model.temaChiaro ? .light : .dark)
        // (1.2) caratteri in proporzione alla finestra, come in Teca (entro un minimo e un massimo)
        .background(GeometryReader { g in
            Color.clear
                .onAppear { aggiornaScala(g.size) }
                .onChange(of: g.size) { s in aggiornaScala(s) }
        })
        .onAppear {
            model.caricaPresets()
            model.checkEnvironment()
            installaTastiera()
        }
        .onDisappear {
            if let m = keyMonitor { NSEvent.removeMonitor(m); keyMonitor = nil }
        }
        .sheet(isPresented: $model.avvioAnteprima) { avvioConfermaSheet }
    }

    // MARK: - HOME (righe verticali)
    // destinazione di ciascuna riga home, in ordine (per le frecce tastiera)
    var homeDestinazioni: [AppModel.Schermata] { [.salute, .ordine, .suono, .avvioVeloce] }

    var homeView: some View {
        // (1.2) riquadri come nella Panoramica di Teca, due per riga; sotto, come si usa l'app
        let kh = Tema.kHome
        return VStack(alignment: .leading, spacing: 16 * kh) {
            LazyVGrid(columns: Array(repeating: GridItem(.flexible(), spacing: 14 * kh), count: 2),
                      spacing: 14 * kh) {
                // (1.2) nell'ordine consigliato, quello dell'Avvio veloce
                homeRow(model.L("sez.salute"), model.L("sez.salute.sub"), "cross.case.fill", Tema.sSalute, 0) { go(.salute) }
                homeRow(model.L("sez.ordine"), model.L("sez.ordine.sub"), "textformat", Tema.sOrdine, 1) { go(.ordine) }
                homeRow(model.L("sez.suono"), model.L("sez.suono.sub"), "speaker.wave.2.fill", Tema.sSuono, 2) { go(.suono) }
                homeRow(model.L("sez.avvio"), model.L("sez.avvio.sub"), "bolt.fill", Tema.sAvvio, 3) { go(.avvioVeloce) }
            }
            ComeFunziona("home", colore: accent, en: inglese, apertoDiBase: true)
                .padding(.horizontal, 4)
        }
        .frame(maxWidth: 640 * kh)
        .frame(maxWidth: .infinity)
        .padding(.top, 8)
        // la tastiera è gestita da installaTastiera(): niente focus qui,
        // così non compare l'anello grigio di macOS.
    }

    /// Legge i tasti direttamente dalla finestra (funziona da macOS 13, senza
    /// bisogno che un elemento abbia il focus).
    /// Home: le frecce si muovono tra i riquadri come sono disposti, Invio entra.
    /// Sezioni: le quattro frecce passano da un pulsante all'altro, Invio lo attiva, Esc torna alla home.
    /// Opzioni: vedi tastoOpzioni.
    /// Se si sta scrivendo in un campo di testo, i tasti non vengono intercettati.
    func installaTastiera() {
        guard keyMonitor == nil else { return }
        keyMonitor = NSEvent.addLocalMonitorForEvents(matching: [.keyDown, .leftMouseDown]) { ev in
            // col mouse il contorno della tastiera non serve più
            if ev.type == .leftMouseDown {
                if model.fuoco != nil { model.fuoco = nil }
                if model.fuocoOpz != nil { model.fuocoOpz = nil }
                return ev
            }
            // non rubo i tasti mentre l'utente scrive (nome preset, estensioni…)
            if let w = NSApp.keyWindow, w.firstResponder is NSText {
                // nelle Opzioni ↑ e ↓ escono dal campo: in una riga sola non servirebbero
                guard inOpzioni(w), ev.keyCode == 125 || ev.keyCode == 126 else { return ev }
                w.makeFirstResponder(nil)
            }
            // con la finestra di conferma aperta i tasti sono suoi (Invio = Vai, Esc = Annulla)
            if model.avvioAnteprima { return ev }
            // ignoro combinazioni con ⌘/⌃/⌥
            if !ev.modifierFlags.intersection([.command, .control, .option]).isEmpty { return ev }

            // (1.2) una finestra sopra: le Opzioni hanno le loro frecce, le conferme usano i loro tasti
            if let w = NSApp.keyWindow, w.sheetParent != nil {
                return inOpzioni(w) ? tastoOpzioni(ev, w) : ev
            }

            // la finestra per scegliere la cartella e le Informazioni usano i loro tasti
            if NSApp.keyWindow is NSPanel { return ev }

            let n = homeDestinazioni.count
            let c = max(1, model.homeCols)
            let i = model.homeSel
            switch (model.schermata, ev.keyCode) {
            case (.home, 123):                       // ←
                if i % c > 0 { model.homeSel = i - 1 }; return nil
            case (.home, 124):                       // →
                if i % c < c - 1 && i + 1 < n { model.homeSel = i + 1 }; return nil
            case (.home, 126):                       // ↑
                if i - c >= 0 { model.homeSel = i - c }; return nil
            case (.home, 125):                       // ↓
                if i + c < n { model.homeSel = i + c }; return nil
            case (.home, 36), (.home, 76):           // Invio, Invio del tastierino
                if ev.isARepeat { return nil }
                go(homeDestinazioni[i])
                model.fuoco = "cartella"             // si parte dalla cartella: Invio la sceglie
                return nil
            case (_, 36), (_, 76):                   // Invio nelle sezioni: attiva l'elemento scelto
                guard let v = model.vociTasti.first(where: { $0.id == model.fuoco }) else { return ev }
                if v.attivo && !ev.isARepeat {
                    if v.id.hasPrefix("opzioni.") { model.fuocoOpz = "primo" }
                    v.azione()
                }
                return nil
            case (let s, 53) where s != .home:       // Esc: torna alla home
                go(.home); return nil
            case (let s, 123) where s != .home:      // ← →: elemento accanto, nella stessa riga
                _ = spostaFuoco(dx: -1, dy: 0); return nil
            case (let s, 124) where s != .home:
                _ = spostaFuoco(dx: 1, dy: 0); return nil
            case (let s, 125) where s != .home:      // ↓ ↑: riga sotto / sopra; in fondo scorrono
                if spostaFuoco(dx: 0, dy: 1) { return nil }
                if let w = NSApp.keyWindow { return scorri(w, giu: true) ? nil : ev }
                return ev
            case (let s, 126) where s != .home:
                if spostaFuoco(dx: 0, dy: -1) { return nil }
                if let w = NSApp.keyWindow { return scorri(w, giu: false) ? nil : ev }
                return ev
            default:
                return ev
            }
        }
    }

    /// (1.2) Vero se la finestra è quella delle Opzioni (e non una conferma aperta sopra).
    func inOpzioni(_ w: NSWindow) -> Bool {
        guard let sotto = w.sheetParent, sotto.sheetParent == nil, w.attachedSheet == nil else { return false }
        return !model.vociOpz.isEmpty && !w.className.contains("Alert")
    }

    /// (1.2) Modificatore per gli elementi raggiungibili da tastiera
    func tasto(_ id: String, raggio: CGFloat = 22, _ azione: @escaping () -> Void) -> Tasto {
        Tasto(id: id, scelto: model.fuoco == id, raggio: raggio, azione: azione)
    }

    /// (1.2) Se l'elemento scelto sparisce (voce ignorata, operazione finita) resto lì vicino.
    func aggiornaTasti(_ nuove: [VoceTasto]) {
        let prima = model.vociTasti.first { $0.id == model.fuoco }
        model.vociTasti = nuove
        guard let p = prima, !nuove.isEmpty, !nuove.contains(where: { $0.id == p.id }) else { return }
        func distanza(_ v: VoceTasto) -> CGFloat {
            abs(v.riquadro.midY - p.riquadro.midY) * 4 + abs(v.riquadro.midX - p.riquadro.midX)
        }
        model.fuoco = nuove.min { distanza($0) < distanza($1) }?.id
    }

    /// (1.2) Gli elementi riga per riga, dall'alto in basso e da sinistra a destra.
    func righeTasti(_ voci: [VoceTasto]) -> [[VoceTasto]] {
        var righe: [[VoceTasto]] = []
        for v in voci.sorted(by: { $0.riquadro.midY < $1.riquadro.midY }) {
            if let u = righe.last?.last, abs(u.riquadro.midY - v.riquadro.midY) <= 12 {
                righe[righe.count - 1].append(v)
            } else {
                righe.append([v])
            }
        }
        return righe.map { r in r.sorted { $0.riquadro.minX < $1.riquadro.minX } }
    }

    /// (1.2) Elemento raggiunto con una freccia (dx, dy = -1, 0, 1), saltando quelli spenti.
    /// ← → restano nella riga; ↑ ↓ vanno alla riga accanto, sull'elemento più vicino in orizzontale.
    func vicino(_ voci: [VoceTasto], da id: String?, dx: Int, dy: Int) -> String? {
        let righe = righeTasti(voci)
        guard let r = righe.firstIndex(where: { riga in riga.contains { $0.id == id } }),
              let k = righe[r].firstIndex(where: { $0.id == id }) else {
            return righe.joined().first { $0.attivo }?.id       // niente di scelto: il primo
        }
        if dx != 0 {
            var i = k + dx
            while righe[r].indices.contains(i) {
                if righe[r][i].attivo { return righe[r][i].id }
                i += dx
            }
            return nil
        }
        let x = righe[r][k].riquadro.midX
        var i = r + dy
        while righe.indices.contains(i) {
            let accese = righe[i].filter { $0.attivo }
            if let v = accese.min(by: { abs($0.riquadro.midX - x) < abs($1.riquadro.midX - x) }) { return v.id }
            i += dy
        }
        return nil
    }

    /// Falso se in quella direzione non c'è altro (su e giù: allora la pagina scorre).
    func spostaFuoco(dx: Int, dy: Int) -> Bool {
        guard let n = vicino(model.vociTasti, da: model.fuoco, dx: dx, dy: dy) else { return false }
        model.fuoco = n
        return true
    }

    /// (1.2) Tasti nella finestra delle Opzioni: ↑ ↓ cambiano riga, ← → cambiano la scelta,
    /// Invio attiva; senza niente di scelto Invio è "Fatto". Esc chiude (lo gestisce la finestra).
    func tastoOpzioni(_ ev: NSEvent, _ w: NSWindow) -> NSEvent? {
        let v = model.vociOpz.first { $0.id == model.fuocoOpz }
        switch ev.keyCode {
        case 125, 126:
            if let n = vicino(model.vociOpz, da: model.fuocoOpz, dx: 0, dy: ev.keyCode == 125 ? 1 : -1) {
                model.fuocoOpz = n
            } else {
                _ = scorri(w, giu: ev.keyCode == 125)
            }
            return nil
        case 123, 124:
            guard let v = v else { return ev }
            if v.attivo { v.cambia?(ev.keyCode == 124 ? 1 : -1) }
            return nil
        case 36, 76:
            if ev.isARepeat { return nil }
            guard let v = v else { return ev }
            if v.attivo { v.azione() }
            return nil
        default:
            return ev
        }
    }

    /// (1.2) Scorre di un passo la vista scorrevole più grande della finestra.
    func scorri(_ w: NSWindow, giu: Bool) -> Bool {
        func tutte(_ v: NSView) -> [NSScrollView] {
            var r: [NSScrollView] = []
            if let s = v as? NSScrollView { r.append(s) }
            for x in v.subviews { r += tutte(x) }
            return r
        }
        guard let radice = w.contentView,
              let sv = tutte(radice).filter({ !$0.isHidden && $0.documentView != nil })
                .max(by: { $0.frame.width * $0.frame.height < $1.frame.width * $1.frame.height }),
              let doc = sv.documentView else { return false }
        let clip = sv.contentView
        let maxY = max(0, doc.frame.height - clip.bounds.height)
        guard maxY > 0 else { return true }
        let passo: CGFloat = 70
        var p = clip.bounds.origin
        let avanti = doc.isFlipped ? giu : !giu
        p.y = avanti ? min(maxY, p.y + passo) : max(0, p.y - passo)
        clip.scroll(to: p)
        sv.reflectScrolledClipView(clip)
        return true
    }

    func go(_ s: AppModel.Schermata) {
        // mantengo model.tab coerente: envCard/envReadyForTab lo usano per sapere
        // se la schermata ha bisogno di ffmpeg (suono/salute) o sox (ricampiona).
        switch s {
        case .suono, .avvioVeloce: model.tab = .normalizza
        case .ordine:              model.tab = .pulizia
        case .salute:              model.tab = .ricampiona   // controllo: python + mutagen + ffmpeg
        case .home:                break
        }
        model.fuoco = nil
        withAnimation(.easeInOut(duration: 0.22)) { model.schermata = s }
    }

    func homeRow(_ titolo: String, _ sub: String, _ icon: String,
                 _ colore: Color, _ idx: Int, _ action: @escaping () -> Void) -> some View {
        // (1.2) come i riquadri della Panoramica di Teca: icona 34, titolo 15,5, descrizione 12,5
        let kh = Tema.kHome
        let sel = model.homeSel == idx
        return Button(action: { model.homeSel = idx; action() }) {
            VStack(alignment: .leading, spacing: 8 * kh) {
                IconTile(icona: icon, colore: colore, lato: 34 * kh)
                VStack(alignment: .leading, spacing: 3 * kh) {
                    Text(titolo).font(Tema.serif(15.5 * kh, relativeTo: .headline)).foregroundColor(Tema.ink(1))
                        .lineLimit(1)
                    Text(sub).font(.system(size: 12.5 * kh)).foregroundColor(Tema.sub)
                        .lineLimit(2, reservesSpace: true)
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.vertical, 4 * kh)
            .padding(16)
            .background(
                RoundedRectangle(cornerRadius: 14, style: .continuous).fill(Tema.card)
                    .shadow(color: Color.black.opacity(0.10), radius: 6, y: 2)
            )
            .overlay(
                RoundedRectangle(cornerRadius: 14, style: .continuous)
                    .strokeBorder(sel ? colore.opacity(0.9) : Tema.linea, lineWidth: sel ? 1.5 : 0.5)
            )
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .onHover { if $0 { model.homeSel = idx } }
    }

    /// (1.2) pulsante Home, nell'intestazione accanto al preset
    var backRow: some View {
        Button { go(.home) } label: {
            HStack(spacing: 6) {
                Image(systemName: "house.fill").font(.system(size: 12))
                Text(model.L("home.back"))
            }
            .font(.system(size: 14, weight: .medium))
            .foregroundColor(Tema.ink(0.85))
            // area cliccabile ampia: tutto il riquadro, non solo il testo
            .padding(.horizontal, 12).padding(.vertical, 8)
            .background(RoundedRectangle(cornerRadius: 10).fill(Tema.ink(0.045)))
            .overlay(RoundedRectangle(cornerRadius: 10).stroke(Tema.ink(0.08), lineWidth: 1))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }

    /// (1.2) titolo della sezione, sulla stessa riga del logo
    func sezioneTitolo(_ t: String, _ icon: String, _ colore: Color) -> some View {
        HStack(spacing: 11) {
            // come in Teca: icona bianca in un quadratino del colore della sezione
            IconTile(icona: icon, colore: colore, lato: 30)
            Text(t).font(Tema.serif(24, relativeTo: .title2)).foregroundColor(Tema.ink(1))
        }
    }

    var sezioneCorrente: (titolo: String, icona: String, colore: Color)? {
        switch model.schermata {
        case .suono:       return (model.L("sez.suono"), "speaker.wave.2.fill", Tema.sSuono)
        case .ordine:      return (model.L("sez.ordine"), "textformat", Tema.sOrdine)
        case .salute:      return (model.L("sez.salute"), "cross.case.fill", Tema.sSalute)
        case .avvioVeloce: return (model.L("sez.avvio"), "bolt.fill", Tema.sAvvio)
        case .home:        return nil
        }
    }

    /// (1.2) Il colore della sezione aperta: pulsanti, numeri, scelte e spunte lo riprendono
    var colSez: Color { sezioneCorrente?.colore ?? accent }
    /// (1.2) Lo stesso colore per testi e contorni (sul tema scuro è più chiaro, per leggerlo)
    var colTesto: Color {
        switch model.schermata {
        case .suono:       return Tema.tSuono
        case .ordine:      return Tema.tOrdine
        case .salute:      return Tema.tSalute
        case .avvioVeloce: return Tema.tAvvio
        case .home:        return accent
        }
    }
    var inglese: Bool { model.lang == .en }

    /// (1.2) caratteri in proporzione alla finestra, come in Teca
    func aggiornaScala(_ s: CGSize) {
        let k = Double(min(max(min(s.width / 1150, s.height / 760), 0.85), 1.1))
        let r = (k * 50).rounded() / 50
        if abs(r - model.scala) > 0.001 { model.scala = r }
    }

    // MARK: Strumenti (1.2): nome, cosa fa, "Come funziona", Opzioni e pulsanti

    enum Foglio: String, Identifiable {
        case ricampiona, normalizza, pulizia, rinomina, tag, controllo
        var id: String { rawValue }
    }

    func strumento<A: View>(_ titolo: String, _ sotto: String, guida: String, foglio f: Foglio?,
                            @ViewBuilder azioni: () -> A) -> some View {
        cardView {
            VStack(alignment: .leading, spacing: 12) {
                HStack(alignment: .top, spacing: 14) {
                    VStack(alignment: .leading, spacing: 4) {
                        Text(titolo).font(Tema.serif(17, relativeTo: .headline)).foregroundColor(Tema.ink(1))
                        Text(sotto).font(.system(size: 13)).foregroundColor(Tema.sub)
                            .fixedSize(horizontal: false, vertical: true)
                    }
                    Spacer(minLength: 10)
                    if let f = f { bottoneOpzioni(f) }
                }
                ComeFunziona(guida, colore: colSez, en: inglese)
                azioni()
            }
        }
    }

    func bottoneOpzioni(_ f: Foglio) -> some View {
        Button { foglio = f } label: {
            HStack(spacing: 6) {
                Image(systemName: "slider.horizontal.3").font(.system(size: 12))
                Text(model.L("ui.opzioni")).font(.system(size: 13, weight: .medium))
            }
            .foregroundColor(colTesto)
            .padding(.horizontal, 12).padding(.vertical, 6)
            .background(Capsule().fill(colSez.opacity(0.10)))
            .overlay(Capsule().stroke(colTesto.opacity(0.45), lineWidth: 1))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .modifier(tasto("opzioni.\(f.rawValue)") { foglio = f })
        .disabled(model.running || model.ctrlInCorso)
    }

    func comeFunziona(_ file: String, _ ancora: String, _ testo: String? = nil) -> some View {
        Button { apriGuida(file, ancora) } label: {
            HStack(spacing: 5) {
                Image(systemName: "info.circle")
                Text(testo ?? model.L("ui.comefunziona"))
            }
            .font(.system(size: 12))
            .foregroundColor(Tema.ink(0.45))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }

    /// Apre la guida al paragrafo giusto, nella lingua dell'app. I browser perdono
    /// il "#paragrafo" quando si apre un file, quindi passo da una pagina ponte.
    func apriGuida(_ file: String, _ ancora: String) {
        guard let p = ScriptRunner.bundledResource(file, ext: "html") else { return }
        let dest = URL(fileURLWithPath: p).absoluteString + "#" + (model.lang == .en ? "en-" : "it-") + ancora
        let ponte = FileManager.default.temporaryDirectory.appendingPathComponent("fonocleaner-guida.html")
        let html = "<!doctype html><meta charset=\"utf-8\"><meta http-equiv=\"refresh\" content=\"0; url=\(dest)\"><a href=\"\(dest)\">FonoCleaner</a>"
        if (try? html.write(to: ponte, atomically: true, encoding: .utf8)) != nil {
            NSWorkspace.shared.open(ponte)
        } else {
            NSWorkspace.shared.open(URL(fileURLWithPath: p))
        }
    }

    func titoloFoglio(_ f: Foglio) -> String {
        switch f {
        case .ricampiona: return model.L("rs.label")
        case .normalizza: return model.L("norm.params")
        case .pulizia:    return model.L("str.pulizia")
        case .rinomina:   return model.L("str.rinomina")
        case .tag:        return model.L("str.tag")
        case .controllo:  return model.L("ctl.label")
        }
    }

    /// Il secondo "Come funziona": dentro le Opzioni spiega i valori (guida all'audio)
    func guidaValori(_ f: Foglio) -> (String, String)? {
        switch f {
        case .ricampiona: return ("GUIDA_AUDIO", "s3")
        case .normalizza: return ("GUIDA_AUDIO", "s1")
        default:          return nil
        }
    }

    @ViewBuilder
    func contenutoFoglio(_ f: Foglio) -> some View {
        switch f {
        case .ricampiona: resampleParamsCard
        case .normalizza: paramsCard
        case .pulizia:    cleanupParamsCard
        case .rinomina:   renameParamsCard
        case .tag:        tagParamsCard
        case .controllo:  controlloOpzioni
        }
    }

    func foglioOpzioni(_ f: Foglio) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            // titolo: icona della sezione e nome dello strumento, come le intestazioni di Teca
            HStack(spacing: 12) {
                IconTile(icona: sezioneCorrente?.icona ?? "slider.horizontal.3", colore: colSez, lato: 30)
                VStack(alignment: .leading, spacing: 0) {
                    Text(titoloFoglio(f)).font(Tema.serif(21, relativeTo: .title2)).foregroundColor(Tema.ink(1))
                    Text(model.L("ui.opzioni")).font(.system(size: 12)).foregroundColor(Tema.sub)
                }
            }
            .padding(.horizontal, 24).padding(.top, 20).padding(.bottom, 12)
            // (1.2) la finestra è alta quanto serve: si allunga quando apri "Come funziona"
            ScrollViewReader { elenco in
            ScrollView(.vertical, showsIndicators: true) {
                VStack(alignment: .leading, spacing: 12) {
                    ComeFunziona("opz.\(f.rawValue)", colore: colSez, en: inglese)
                        .padding(.horizontal, 6)
                    contenutoFoglio(f)
                }
                .padding(.horizontal, 18).padding(.bottom, 16)
                .background(GeometryReader { g in
                    Color.clear.preference(key: AltezzaChiave.self, value: g.size.height)
                })
            }
            .frame(height: min(max(altezzaFoglio, 80), 620))
            .onPreferenceChange(AltezzaChiave.self) { h in
                withAnimation(.easeInOut(duration: 0.18)) { altezzaFoglio = h }
            }
            .onChange(of: model.fuocoOpz) { f in
                if let f = f { elenco.scrollTo("tasto." + f) }
            }
            }
            Rectangle().fill(Tema.linea).frame(height: 0.5)
            HStack(spacing: 12) {
                if let g = guidaValori(f) {
                    comeFunziona(g.0, g.1, model.L("ui.valori"))
                }
                Spacer()
                Button { foglio = nil } label: {
                    BottoneGrande(testo: model.L("ui.fatto"), icona: "", colore: colSez, compatto: true)
                }
                .buttonStyle(.plain)
                .keyboardShortcut(.defaultAction)
                .modifier(Tasto(id: "fatto", scelto: model.fuocoOpz == "fatto") { foglio = nil })
                .background(Button("") { foglio = nil }.keyboardShortcut(.cancelAction).opacity(0))
            }
            .padding(.horizontal, 24).padding(.vertical, 12)
        }
        .frame(width: 620)
        .background(Tema.bg)
        .coordinateSpace(name: "tasti")
        .environmentObject(model)
        .onPreferenceChange(TastiChiave.self) { v in
            model.vociOpz = v
            // aperta con Invio: si parte dalla prima riga
            if model.fuocoOpz == "primo", let p = righeTasti(v).first?.first { model.fuocoOpz = p.id }
        }
        .onDisappear { model.vociOpz = []; model.fuocoOpz = nil }
        .preferredColorScheme(model.temaChiaro ? .light : .dark)
    }

    /// (1.2) Riga delle Opzioni: nome a sinistra (colonna fissa), scelta a destra
    func rigaOpz<C: View>(_ titolo: String, @ViewBuilder _ contenuto: () -> C) -> some View {
        RigaOpz(titolo: titolo, colore: colTesto, contenuto: contenuto())
    }

    /// (1.2) Titoletto di un gruppo di voci nelle Opzioni
    func gruppoOpz(_ t: String) -> some View {
        Text(t).font(Tema.serif(16, relativeTo: .headline)).foregroundColor(Tema.ink(1))
    }

    /// Mostra il progresso/log SOLO quando l'operazione attiva è una di quelle
    /// elencate: così il log appare subito sotto il blocco appena usato.
    @ViewBuilder
    func progressoSe(_ ops: AppModel.OpAttiva...) -> some View {
        if (model.running || model.finished) && ops.contains(model.opAttiva) {
            progressCard
        }
    }

    /// Interrompe l'operazione in corso scegliendo il metodo giusto:
    /// normalizza/ricampiona hanno stop "morbido" (finiscono il file in corso),
    /// rinomina/pulizia e le scansioni Salute si fermano subito.
    func interrompiOperazioneCorrente() {
        // durante l'Avvio veloce fermo tutta la sequenza, non solo la fase in corso
        if model.avvioInCorso { model.avvioAnnullato = true }
        switch model.opAttiva {
        case .normalizza, .ricampiona: model.cancel()
        case .rinomina, .pulizia, .tag: model.stopNow()
        case .doppioni, .rotti:        model.stopHealth()
        case .avvio:                   model.cancel()
        case .controllo:               model.stopControllo()
        case .salute:                  model.stopSalute()
        case .nessuna:                 break
        }
    }

    // MARK: Barra di stato (in basso, piccola)
    var statusBar: some View {
        HStack(spacing: 7) {
            // guide (HTML dentro l'app, bilingui): si aprono nel browser
            guidaBottone("questionmark.circle", "README", model.L("guida.leggimi"))
            guidaBottone("book", "GUIDA_AUDIO", model.L("guida.audio"))
                .padding(.trailing, 6)
            Circle().fill(accent).frame(width: 7, height: 7)
            Text(model.lang == .it ? "Pronto" : "Ready")
                .font(.system(size: 12, weight: .medium)).foregroundColor(Tema.ink(0.4))
            if model.running {
                Text(model.lang == .it ? "· in elaborazione…" : "· processing…").font(.system(size: 12)).foregroundColor(accent2)
            }
            Spacer()
            Text(model.tab == .normalizza || model.tab == .ricampiona
                 ? "ffmpeg · sox · mutagen" : "")
                .font(.system(size: 11)).foregroundColor(Tema.ink(0.25))
            // tema: Dark · Light (quello attivo è evidenziato)
            HStack(spacing: 2) {
                temaBottone("Dark", "moon.fill", chiaro: false)
                temaBottone("Light", "sun.max.fill", chiaro: true)
            }
            .padding(2)
            .background(Capsule().fill(Tema.ink(0.05)))
            .padding(.leading, 10)
        }
        .padding(.horizontal, 22).padding(.vertical, 7)
        .background(Tema.barra)
        .overlay(Divider().overlay(Tema.ink(0.05)), alignment: .top)
    }

    func guidaBottone(_ icona: String, _ file: String, _ aiuto: String) -> some View {
        Button {
            if let p = ScriptRunner.bundledResource(file, ext: "html") {
                NSWorkspace.shared.open(URL(fileURLWithPath: p))
            }
        } label: {
            Image(systemName: icona).font(.system(size: 12)).foregroundColor(Tema.ink(0.4))
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .help(aiuto)
    }

    func temaBottone(_ nome: String, _ icona: String, chiaro: Bool) -> some View {
        let attivo = model.temaChiaro == chiaro
        return Button { if !attivo { model.temaChiaro = chiaro } } label: {
            HStack(spacing: 4) {
                Image(systemName: icona).font(.system(size: 11))
                Text(nome).font(.system(size: 12, weight: attivo ? .semibold : .regular))
            }
            .foregroundColor(attivo ? Tema.ink(0.85) : Tema.ink(0.35))
            .padding(.horizontal, 8).padding(.vertical, 3)
            .background(Capsule().fill(attivo ? Tema.ink(0.10) : Color.clear))
            .contentShape(Capsule())
        }
        .buttonStyle(.plain)
    }

    // MARK: Barra schede
    // ordine logico del flusso: 1 Pulizia → 2 Ricampiona → 3 Normalizza → 4 Rinomina
    var tabBar: some View {
        VStack(spacing: 8) {
            HStack(spacing: 8) {
                tabButton(model.L("tab.pulizia"), "trash", .pulizia)
                tabButton(model.L("tab.ricampiona"), "arrow.down.right.and.arrow.up.left", .ricampiona)
                tabButton(model.L("tab.normalizza"), "waveform", .normalizza)
                tabButton(model.L("tab.rinomina"), "textformat", .rinomina)
                Spacer()
                Button { withAnimation { showFlowHelp.toggle() } } label: {
                    Image(systemName: "questionmark.circle")
                        .foregroundColor(Tema.ink(1).opacity(showFlowHelp ? 0.8 : 0.35))
                        .font(.system(size: 15 * Tema.k))
                }.buttonStyle(.plain)
                // selettore lingua IT/EN (menu a tendina), tutto a destra
                Menu {
                    Button("Italiano") { model.lang = .it }
                    Button("English") { model.lang = .en }
                } label: {
                    HStack(spacing: 4) {
                        Image(systemName: "globe").font(.system(size: 12))
                        Text(model.lang == .it ? "IT" : "EN").font(.system(size: 12, weight: .semibold))
                    }
                    .foregroundColor(Tema.ink(0.7))
                    .padding(.horizontal, 9).padding(.vertical, 6)
                    .background(RoundedRectangle(cornerRadius: 8).fill(Tema.ink(0.05)))
                    .overlay(RoundedRectangle(cornerRadius: 8).stroke(Tema.ink(0.08), lineWidth: 1))
                }
                .menuStyle(.borderlessButton)
                .fixedSize()
            }
            if showFlowHelp {
                HStack(spacing: 7) {
                    Image(systemName: "lightbulb").foregroundColor(blu).font(.system(size: 12))
                    Text(.init(model.L("flow.help")))
                        .font(.system(size: 12)).foregroundColor(Tema.ink(0.6))
                    Spacer()
                }
                .padding(10)
                .background(RoundedRectangle(cornerRadius: 9).fill(blu.opacity(0.08)))
                .overlay(RoundedRectangle(cornerRadius: 9).stroke(blu.opacity(0.2), lineWidth: 1))
                .transition(.opacity)
            }
        }
        .padding(.horizontal, 22).padding(.vertical, 10)
    }

    func tabButton(_ title: String, _ icon: String, _ which: AppModel.Tab) -> some View {
        let active = model.tab == which
        return Button {
            if !model.running {
                withAnimation(.easeInOut(duration: 0.22)) { model.tab = which }
                model.finished = false
            }
        } label: {
            HStack(spacing: 7) {
                Image(systemName: icon).font(.system(size: 13, weight: .semibold))
                Text(title).font(.system(size: 14, weight: .semibold))
            }
            .foregroundColor(active ? Tema.ink(1) : Tema.ink(0.55))
            .padding(.horizontal, 15).padding(.vertical, 9)
            .background(
                RoundedRectangle(cornerRadius: 10)
                    .fill(active
                          ? AnyShapeStyle(LinearGradient(colors: [blu, bluSoft],
                                                         startPoint: .top, endPoint: .bottom))
                          : AnyShapeStyle(Tema.ink(0.04)))
            )
            .overlay(
                RoundedRectangle(cornerRadius: 10)
                    .stroke(active ? Tema.ink(0.18) : Tema.ink(0.06), lineWidth: 1)
            )
            .shadow(color: active ? blu.opacity(0.35) : .clear, radius: 7, x: 0, y: 3)
        }
        .buttonStyle(.plain)
        .disabled(model.running)
    }

    // sottotitolo che segue la scheda attiva
    var headerSub: String {
        switch model.tab {
        case .normalizza: return model.L("sub.normalizza")
        case .ricampiona: return model.L("sub.ricampiona")
        case .rinomina:   return model.L("sub.rinomina")
        case .pulizia:    return model.L("sub.pulizia")
        }
    }

    // MARK: Header (rifinito: logo, titolo serif, chip preset + lingua a destra)
    var header: some View {
        HStack(spacing: 15) {
            // logo: è l'icona dell'app stessa, così coincidono sempre
            Image(nsImage: NSApplication.shared.applicationIconImage)
                .resizable()
                .interpolation(.high)
                .frame(width: 56, height: 56)
            VStack(alignment: .leading, spacing: 2) {
                HStack(alignment: .firstTextBaseline, spacing: 9) {
                    Text("FonoCleaner")
                        .font(Tema.serif(30, relativeTo: .largeTitle))
                        .foregroundColor(Tema.ink(1))
                    // versione letta dall'app stessa: non va più cambiata a mano
                    Text(Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "")
                        .font(Tema.serif(16, relativeTo: .title3)).italic()
                        .foregroundColor(Tema.ink(0.45))
                }
            }
            // (1.2) la sezione aperta sta sulla riga del logo
            if let s = sezioneCorrente {
                Rectangle().fill(Tema.ink(0.12)).frame(width: 1, height: 32).padding(.horizontal, 8)
                sezioneTitolo(s.titolo, s.icona, s.colore)
            }
            Spacer()
            if model.schermata != .home { backRow }

            // chip PRESET
            Menu {
                ForEach(model.presets) { p in
                    Button {
                        model.applica(p)
                    } label: {
                        HStack {
                            Text(p.nome)
                            if p.id == model.presetAttivoID { Image(systemName: "checkmark") }
                        }
                    }
                }
                Divider()
                Button(model.L("preset.nuovo")) { nomeNuovoPreset = ""; showNuovoPreset = true }
                if model.presetModificato, let p = model.presetAttivo, !p.builtin {
                    Button(model.L("preset.salva")) { model.salvaPresetAttivo() }
                }
                if model.presetModificato {
                    Button(model.L("preset.salvaNuovo")) { nomeNuovoPreset = ""; showNuovoPreset = true }
                }
                if let p = model.presetAttivo, !p.builtin {
                    Button(role: .destructive) { model.eliminaPreset(p) } label: {
                        Text(model.L("preset.elimina") + " “\(p.nome)”")
                    }
                }
            } label: {
                HStack(spacing: 8) {
                    VStack(alignment: .leading, spacing: 0) {
                        Text(model.L("preset.label"))
                            .font(.system(size: 11, weight: .semibold))
                            .foregroundColor(Tema.ink(0.4))
                            .tracking(0.8)
                        HStack(spacing: 4) {
                            Text(model.presetAttivo?.nome ?? "Standard")
                                .font(.system(size: 14, weight: .semibold))
                                .foregroundColor(Tema.ink(1))
                            if model.presetModificato {
                                Circle().fill(accent2).frame(width: 5, height: 5)
                            }
                        }
                    }
                    Image(systemName: "chevron.down").font(.system(size: 11)).foregroundColor(Tema.ink(0.4))
                }
                .padding(.horizontal, 13).padding(.vertical, 7)
                .background(RoundedRectangle(cornerRadius: 10).fill(Tema.ink(0.045)))
                .overlay(RoundedRectangle(cornerRadius: 10).stroke(Tema.ink(0.08), lineWidth: 1))
            }
            .menuStyle(.borderlessButton)
            .fixedSize()
            .help(model.L("preset.aiuto"))

            // chip LINGUA
            Menu {
                Button("Italiano") { model.lang = .it }
                Button("English") { model.lang = .en }
            } label: {
                HStack(spacing: 5) {
                    Image(systemName: "globe").font(.system(size: 12))
                    Text(model.lang == .it ? "IT" : "EN").font(.system(size: 13, weight: .semibold))
                    Image(systemName: "chevron.down").font(.system(size: 11)).foregroundColor(Tema.ink(0.4))
                }
                .foregroundColor(Tema.ink(0.75))
                .padding(.horizontal, 11).padding(.vertical, 9)
                .background(RoundedRectangle(cornerRadius: 10).fill(Tema.ink(0.045)))
                .overlay(RoundedRectangle(cornerRadius: 10).stroke(Tema.ink(0.08), lineWidth: 1))
            }
            .menuStyle(.borderlessButton)
            .fixedSize()
        }
        .padding(.horizontal, 22).padding(.top, 12).padding(.bottom, 10)
        .alert(model.L("preset.nuovo"), isPresented: $showNuovoPreset) {
            TextField(model.L("preset.nome"), text: $nomeNuovoPreset)
            Button(model.L("preset.crea")) { model.creaPreset(nome: nomeNuovoPreset) }
            Button(model.L("annulla"), role: .cancel) { }
        }
    }

    // MARK: Ambiente
    // rinomina e pulizia non usano strumenti esterni: sempre "pronto"
    var envReadyForTab: Bool {
        switch model.tab {
        case .normalizza: return model.envReady
        case .ricampiona: return model.resampleReady && model.envReady
        case .rinomina, .pulizia: return true
        }
    }

    @ViewBuilder
    var envCard: some View {
        let ready = envReadyForTab
        let needTxt = model.tab == .normalizza ? "ffmpeg" : "ffmpeg + sox + mutagen"
        if ready && !model.bootstrapRunning {
            // STATO PRONTO: riga sottile e discreta
            HStack(spacing: 9) {
                ZStack {
                    Circle().fill(accent.opacity(0.18)).frame(width: 18, height: 18)
                    Image(systemName: "checkmark").font(.system(size: 11, weight: .bold)).foregroundColor(accent)
                }
                Text(model.L("env.ready")).font(.system(size: 12, weight: .medium)).foregroundColor(Tema.ink(0.55))
                Spacer()
            }
            .padding(.horizontal, 6)
            .transition(.opacity)
        } else {
            // IN PREPARAZIONE o PROBLEMA: card piena
            cardView {
                HStack(spacing: 13) {
                    if model.bootstrapRunning {
                        ProgressView().scaleEffect(0.7).frame(width: 20)
                    } else {
                        Circle().fill(accent2).frame(width: 10, height: 10).frame(width: 20)
                    }
                    VStack(alignment: .leading, spacing: 3) {
                        Text(model.bootstrapRunning ? model.L("env.preparing") : "\(model.L("env.notready")) (\(needTxt))")
                            .font(.system(size: 14 * Tema.k, weight: .semibold))
                            .foregroundColor(Tema.ink(1))
                        Text(model.bootstrapStatus.isEmpty ? model.T("Non ancora verificato.", "Not checked yet.") : model.bootstrapStatus)
                            .font(.system(size: 12))
                            .foregroundColor(Tema.ink(0.55))
                            .lineLimit(2)
                    }
                    Spacer()
                    if !model.bootstrapRunning {
                        Button(model.T("Riprova", "Retry")) { model.checkEnvironment() }
                            .buttonStyle(SoftButton(color: accent2))
                            .modifier(tasto("riprova", raggio: 12) { model.checkEnvironment() })
                    }
                }
            }
        }
    }

    // MARK: Cartella
    var folderCard: some View {
        cardView {
            VStack(alignment: .leading, spacing: 10) {
                // (1.2) scelta la cartella, il riquadro è una riga sola: il titolo non serve più
                if model.folder == nil { label(model.L("folder.label")) }
                HStack(spacing: 12) {
                    ZStack {
                        RoundedRectangle(cornerRadius: 8).fill(colSez.opacity(0.15)).frame(width: 30, height: 30)
                        Image(systemName: "folder.fill").foregroundColor(colTesto).font(.system(size: 13))
                    }
                    Text(model.folder?.path ?? model.L("folder.empty"))
                        .font(.system(size: 14))
                        .foregroundColor(model.folder == nil ? Tema.sub : Tema.ink(1))
                        .lineLimit(1).truncationMode(.middle)
                        .help(model.folder?.path ?? model.L("folder.label"))
                    Spacer()
                    if dropTargeted {
                        Text(model.L("folder.drop")).font(.system(size: 12, weight: .semibold)).foregroundColor(colTesto)
                    }
                    // pieno finché manca la cartella; poi solo contorno, così risalta "Avvia"
                    Button { pickFolder() } label: {
                        BottoneGrande(testo: model.L(model.folder == nil ? "folder.choose" : "folder.cambia"),
                                      icona: "folder", colore: model.folder == nil ? colSez : colTesto,
                                      compatto: true, pieno: model.folder == nil)
                    }
                    .buttonStyle(.plain)
                    .modifier(tasto("cartella") { pickFolder() })
                }
                if model.folder == nil {
                    ComeFunziona("cartella", colore: colSez, en: inglese, apertoDiBase: true)
                }
                // a lavoro finito: apre i brani nuovi se sono in una cartella a parte (solo Suono),
                // altrimenti la cartella scelta
                if model.finished && !model.isDryRun {
                    Button {
                        model.openOutputInFinder()
                    } label: {
                        HStack(spacing: 7) {
                            Image(systemName: "folder")
                            Text(model.L(model.esitoQui?.testo ?? "folder.open"))
                                .font(.system(size: 13, weight: .semibold))
                        }.foregroundColor(colTesto)
                    }.buttonStyle(.plain)
                    .modifier(tasto("apri", raggio: 8) { model.openOutputInFinder() })
                }
            }
        }
        .overlay(
            RoundedRectangle(cornerRadius: 14)
                .stroke(colSez, lineWidth: dropTargeted ? 2 : 0)
        )
        .onDrop(of: ["public.file-url"], isTargeted: $dropTargeted) { providers in
            handleDrop(providers)
        }
    }

    // MARK: Parametri
    var paramsCard: some View {
        cardView {
            VStack(alignment: .leading, spacing: 16) {
                sliderRow(model.L("norm.target"), value: $model.targetLUFS, range: -24...(-9), step: 0.5,
                          fmt: "%.1f", hint: model.L("norm.target.h"))
                sliderRow(model.L("norm.ceiling"), value: $model.ceiling, range: -3...0, step: 0.1,
                          fmt: "%.1f", hint: model.L("norm.ceiling.h"))

                Divider().overlay(Tema.ink(0.06))

                // (1.2) ogni scelta è una riga: nome a sinistra, voci a destra (niente spunte e
                // interruttori sparsi, tutto con lo stesso carattere)
                VStack(alignment: .leading, spacing: 16) {
                    rigaOpz(model.L("opz.lr")) {
                        Segmenti(voci: [(false, model.L("opz.lr.no")), (true, model.L("opz.lr.si"))],
                                 scelta: $model.lrEnabled, colore: colSez) { model.segnaModificato() }
                    }
                    .help(model.lrEnabled ? model.L("norm.lr.on") : model.L("norm.lr.off"))
                    if model.lrEnabled {
                        sliderRow(model.L("norm.lrthr"), value: $model.lrThreshold, range: 0...3, step: 0.1,
                                  fmt: "%.1f", hint: model.L("norm.lrthr.hint"))
                    }
                }

                sliderRow(model.L("norm.jobs"), value: $model.jobs, range: 1...Double(max(4, model.coreCount)), step: 1,
                          fmt: "%.0f", hint: String(format: model.L("ui.processi.h"), model.jobsConsigliati))

                Divider().overlay(Tema.linea)

                // salta i brani già normalizzati (marcatore FONOCLEANER_NORM)
                rigaOpz(model.L("opz.gia")) {
                    Segmenti(voci: [(true, model.L("opz.salta")), (false, model.L("opz.rifai"))],
                             scelta: $model.normSaltaGia, colore: colSez) { model.segnaModificato() }
                }
                .help(model.L("norm.gia.h"))

                flacScelta

                Divider().overlay(Tema.linea)

                // originali: copia in -NORM (di base) o sovrascrivi (chiede conferma)
                VStack(alignment: .leading, spacing: 4) {
                    rigaOpz(model.L("opz.orig")) {
                        Segmenti(voci: [(false, model.L("opz.norm.copia")), (true, model.L("opz.sovrascrivi"))],
                                 scelta: Binding(get: { model.inplace },
                                                 set: { v in if v { showInplaceConfirm = true } else { model.inplace = false; model.segnaModificato() } }),
                                 colore: model.inplace ? Tema.rosso : colSez)
                    }
                    .help(model.L("norm.inplace.off"))
                    if model.inplace {
                        Text(model.L("rs.inplace.on"))
                            .font(.system(size: 12)).foregroundColor(Tema.rossoTenue)
                            .padding(.leading, 174)
                    }
                    // (1.2) spazio per la copia -NORM: solo se la copia si crea davvero
                    if !model.inplace, let w = model.spaceWarning {
                        warnRow(w)
                    }
                }
            }
        }
        .alert(model.L("confirm.overwrite.title"), isPresented: $showInplaceConfirm) {
            Button(model.L("confirm.no"), role: .cancel) { model.inplace = false }
            Button(model.L("confirm.yes"), role: .destructive) { model.inplace = true; model.segnaModificato() }
        } message: {
            Text(model.L("confirm.norm.body"))
        }
    }

    // MARK: Azioni
    // (1.2) stessa partenza col mouse e con Invio. Verifica lo spazio prima di partire:
    // in una cartella a parte serve spazio, sovrascrivendo no
    func avviaNormalizza() {
        if model.inplace { model.start(dryRun: false) }
        else { model.checkSpace { model.start(dryRun: false) } }
    }
    func avviaRicampiona() {
        if model.resampleInplace { model.startResample(dryRun: false) }
        else { model.checkSpace { model.startResample(dryRun: false) } }
    }
    func applicaTag() {
        // togliere i tag non si può annullare: chiedo conferma
        if model.tagPulisci { confermaTag = true } else { model.startTags(dryRun: false) }
    }

    var actionCard: some View {
        Group {
            HStack(spacing: 12) {
                Button {
                    model.start(dryRun: true)            // l'anteprima non scrive niente
                } label: {
                    BottoneGrande(testo: model.L("act.preview"), icona: "eye", colore: colTesto,
                                  spento: (model.folder == nil || !model.envReady), pieno: false)
                }
                .buttonStyle(.plain)
                .modifier(tasto("norm.anteprima") { model.start(dryRun: true) })
                .disabled(model.folder == nil || model.running || !model.envReady)

                Button {
                    avviaNormalizza()
                } label: {
                    actionLabel(model.L("act.avvia"), "play.fill", colSez)
                }
                .buttonStyle(.plain)
                .modifier(tasto("norm.avvia") { avviaNormalizza() })
                .disabled(model.folder == nil || model.running || !model.envReady)

                if model.running {
                    if !model.isDryRun {
                        Button {
                            model.togglePause()
                        } label: {
                            actionLabel(model.paused ? model.L("act.resume") : model.L("act.pause"),
                                        model.paused ? "play.fill" : "pause.fill", accent2)
                        }
                        .buttonStyle(.plain)
                    }
                    Button {
                        model.cancel()
                    } label: {
                        actionLabel(model.L("act.stop"), "stop.fill", Tema.rosso)
                    }
                    .buttonStyle(.plain)
                }
            }
        }
    }

    // MARK: Ricampiona e converti — parametri
    var resampleParamsCard: some View {
        cardView {
            VStack(alignment: .leading, spacing: 16) {

                // frequenza (lo scopo principale: 192/96 → 48 o 44.1)
                rigaOpz(model.L("rs.freq")) {
                    Segmenti(voci: [(48000, "48 kHz"), (44100, "44.1 kHz"), (0, model.L("cv.uguale"))],
                             scelta: $model.resampleTarget, colore: colSez) { model.segnaModificato() }
                }
                .help(model.resampleTarget == 0 ? model.L("cv.freq.0")
                      : model.resampleTarget == 48000 ? model.L("rs.freq.48") : model.L("rs.freq.441"))

                // formato
                rigaOpz(model.L("cv.formato")) {
                    Segmenti(voci: [("same", model.L("cv.uguale")), ("flac", "FLAC"), ("aiff", "AIFF"), ("wav", "WAV")],
                             scelta: $model.convFormato, colore: colSez) { model.segnaModificato() }
                }
                .help(model.L("cv.formato.h"))

                // compressione FLAC (solo se si converte in FLAC)
                if model.convFormato == "flac" {
                    sliderRow(model.L("cv.flac"), value: Binding(
                        get: { Double(model.convFlacLivello) },
                        set: { model.convFlacLivello = Int($0); model.segnaModificato() }),
                              range: 0...8, step: 1, fmt: "%.0f", hint: model.L("cv.flac.h"))
                }

                // profondità in bit
                rigaOpz(model.L("cv.bit")) {
                    Segmenti(voci: [(0, model.L("cv.uguale")), (24, "24 bit"), (16, "16 bit")],
                             scelta: $model.convBits, colore: colSez) { model.segnaModificato() }
                }
                .help(model.convBits == 16 ? model.L("cv.bit.16") : model.L("cv.bit.h"))

                if !model.convHaQualcosa {
                    warnRow(model.L("cv.niente"))
                }

                sliderRow(model.L("norm.jobs"), value: $model.resampleJobs, range: 1...8, step: 1,
                          fmt: "%.0f", hint: String(format: model.L("ui.processi.h"), model.jobsConsigliati))

                Divider().overlay(Tema.ink(0.06))

                // (1.2) originali: cartella a parte (di base) o sovrascrivi (chiede conferma)
                VStack(alignment: .leading, spacing: 4) {
                    rigaOpz(model.L("opz.orig")) {
                        Segmenti(voci: [(false, model.L("opz.rs.copia")), (true, model.L("opz.sovrascrivi"))],
                                 scelta: Binding(get: { model.resampleInplace },
                                                 set: { v in
                                                     if v { showResampleInplaceConfirm = true }
                                                     else { model.resampleInplace = false; model.segnaModificato() } }),
                                 colore: model.resampleInplace ? Tema.rosso : colSez)
                    }
                    .help(model.L("rs.inplace.off"))
                    if model.resampleInplace {
                        Text(model.L("rs.inplace.on"))
                            .font(.system(size: 12)).foregroundColor(Tema.rossoTenue)
                            .padding(.leading, 174)
                    }
                    if !model.resampleInplace, let w = model.spaceWarning {
                        warnRow(w)
                    }
                }
            }
        }
        .alert(model.L("confirm.overwrite.title"), isPresented: $showResampleInplaceConfirm) {
            Button(model.L("confirm.no"), role: .cancel) { model.resampleInplace = false }
            Button(model.L("confirm.yes"), role: .destructive) { model.resampleInplace = true; model.segnaModificato() }
        } message: {
            Text(model.L("confirm.rs.body"))
        }
    }

    // MARK: Ricampiona — azioni
    var resampleActionCard: some View {
        Group {
            HStack(spacing: 12) {
                Button {
                    model.startResample(dryRun: true)
                } label: {
                    BottoneGrande(testo: model.L("act.preview"), icona: "eye", colore: colTesto,
                                  spento: (model.folder == nil || !model.resampleReady), pieno: false)
                }
                .buttonStyle(.plain)
                .modifier(tasto("rs.anteprima") { model.startResample(dryRun: true) })
                .disabled(model.folder == nil || model.running || !model.resampleReady || !model.convHaQualcosa)

                Button {
                    avviaRicampiona()
                } label: {
                    actionLabelRS(model.L("act.avvia"), "play.fill", colSez)
                }
                .buttonStyle(.plain)
                .modifier(tasto("rs.avvia") { avviaRicampiona() })
                .disabled(model.folder == nil || model.running || !model.resampleReady)

                if model.running {
                    if !model.isDryRun {
                        Button { model.togglePause() } label: {
                            actionLabelRS(model.paused ? model.L("act.resume") : model.L("act.pause"),
                                          model.paused ? "play.fill" : "pause.fill", accent2)
                        }.buttonStyle(.plain)
                    }
                    Button { model.cancel() } label: {
                        actionLabelRS(model.L("act.stop"), "stop.fill", Tema.rosso)
                    }.buttonStyle(.plain)
                }
            }
        }
    }

    // etichetta azione per il ricampiona (abilitazione legata a resampleReady)
    func actionLabelRS(_ t: String, _ icon: String, _ c: Color) -> some View {
        BottoneGrande(testo: t, icona: icon, colore: c, spento: (model.folder == nil || !model.resampleReady))
    }

    // MARK: Rinomina — parametri
    var renameParamsCard: some View {
        VStack(spacing: 18) {
            cardView {
                VStack(alignment: .leading, spacing: 14) {
                    Group {
                    gruppoOpz(model.L("ren.gruppo.car"))
                    checkRow(model.L("ren.special"), $model.renSpeciali,
                             model.L("ren.special.h"))
                    checkRow(model.L("ren.backslash"), $model.renBackslash,
                             model.L("ren.backslash.h"))
                    checkRow(model.L("ren.underscore"), $model.renUnderscore,
                             model.L("ren.underscore.h"))
                    checkRow(model.L("ren.markers"), $model.renMarcatori,
                             model.L("ren.markers.h"))
                    checkRow(model.L("ren.comma"), $model.renVirgola,
                             model.L("ren.comma.h"))
                    checkRow(model.L("ren.spaces"), $model.renSpazi,
                             model.L("ren.spaces.h"))
                    }
                    Divider().overlay(Tema.linea)
                    gruppoOpz(model.L("ren.gruppo.maiusc"))
                    checkRow(model.L("ren.capfold"), $model.renCapCartelle,
                             model.L("ren.capfold.h"))
                    checkRow(model.L("ren.capfile"), $model.renCapFile,
                             model.L("ren.capfile.h"))
                }
            }

        }
    }

    // MARK: Rinomina — azioni
    var renameActionCard: some View {
        Group {
            HStack(spacing: 12) {
                Button { model.startRename(dryRun: false) } label: {
                    actionLabelRen(model.L("act.apply"), "checkmark", colSez)
                }
                .buttonStyle(.plain)
                .modifier(tasto("rinomina") { model.startRename(dryRun: false) })
                .disabled(model.folder == nil || model.running || model.renameOps().isEmpty)

                if model.running {
                    Button { model.stopNow() } label: {
                        actionLabelRen(model.L("act.stop"), "stop.fill", danger)
                    }.buttonStyle(.plain)
                }
            }
        }
    }

    // MARK: Tag — parametri
    var tagParamsCard: some View {
        cardView {
            VStack(alignment: .leading, spacing: 14) {

                // (1.2) a righe come Normalizza: nome a sinistra, voci a destra
                rigaOpz(model.L("opz.meta")) {
                    Segmenti(voci: [(false, model.L("opz.meta.tutti")), (true, model.L("opz.meta.std"))],
                             scelta: $model.tagPulisci, colore: colSez) { model.segnaModificato() }
                }
                .help(model.L("tag.pulisci.h"))
                if model.tagPulisci {
                    rigaOpz(model.L("opz.meta.bpm")) {
                        Segmenti(voci: [(false, model.L("opz.togli")), (true, model.L("opz.tieni"))],
                                 scelta: $model.tagExtra, colore: colSez) { model.segnaModificato() }
                    }
                    .help(model.L("tag.extra"))
                    rigaOpz(model.L("opz.meta.dj")) {
                        Segmenti(voci: [(false, model.L("opz.togli")), (true, model.L("opz.tieni"))],
                                 scelta: $model.tagDJ, colore: colSez) { model.segnaModificato() }
                    }
                    .help(model.L("tag.dj.h"))
                }
                rigaOpz(model.L("ren.gruppo.maiusc")) {
                    Segmenti(voci: [(false, model.L("opz.lr.no")), (true, model.L("opz.lr.si"))],
                             scelta: $model.tagMaiuscole, colore: colSez) { model.segnaModificato() }
                }
                .help(model.L("tag.maiuscole.h"))
                if model.pyPath.isEmpty {
                    Text(model.L("tag.nomotore"))
                        .font(.system(size: 12)).foregroundColor(accent2)
                }
            }
        }
    }

    // MARK: Tag — azioni
    var tagActionCard: some View {
        Group {
            HStack(spacing: 12) {
                Button {
                    applicaTag()
                } label: {
                    actionLabelRen(model.L("act.apply"), "checkmark", colSez)
                }
                .buttonStyle(.plain)
                .modifier(tasto("tag") { applicaTag() })
                .disabled(model.folder == nil || model.running || model.tagOps().isEmpty || model.tagsEngine() == nil)

                if model.running {
                    Button { model.stopNow() } label: {
                        actionLabelRen(model.L("act.stop"), "stop.fill", danger)
                    }.buttonStyle(.plain)
                }
            }
        }
        .alert(model.L("tag.conferma.titolo"), isPresented: $confermaTag) {
            Button(model.L("annulla"), role: .cancel) { }
            Button(model.L("tag.conferma.vai"), role: .destructive) { model.startTags(dryRun: false) }
        } message: {
            Text(model.L("tag.conferma.testo"))
        }
    }

    /// Riga "tag" nel riepilogo dell'Avvio veloce.
    var avvioTagTesto: String {
        var v: [String] = []
        if model.tagPulisci { v.append(model.L("avv.tag.pulisci")) }
        if model.tagMaiuscole { v.append(model.L("avv.tag.maiuscole")) }
        return v.joined(separator: " + ")
    }

    func actionLabelRen(_ t: String, _ icon: String, _ c: Color) -> some View {
        BottoneGrande(testo: t, icona: icon, colore: c, spento: model.folder == nil)
    }

    // MARK: Pulizia — parametri
    var danger: Color { Tema.rosso }
    var cleanupParamsCard: some View {
        cardView {
            VStack(alignment: .leading, spacing: 14) {
                gruppoOpz(model.L("cl.what"))

                checkRow(model.L("cl.dotunder"), $model.pulDotUnderscore,
                         model.L("cl.dotunder.h"))
                checkRow(model.L("cl.dsstore"), $model.pulDsStore,
                         model.L("cl.dsstore.h"))
                checkRow(model.L("cl.nonaudio"), $model.pulNonAudio,
                         (model.lang == .it ? "Tutto ciò che non è wav, flac, aif, aiff, m4a (immagini, pdf, testi…). Con Quarantena li puoi ancora controllare dopo." : "Anything that isn't wav, flac, aif, aiff, m4a (images, pdf, text…). With Quarantine you can still check them afterwards."))

                // estensioni personalizzate
                checkRow(model.L("cl.custom"), $model.pulCustom,
                         model.L("cl.custom.h"))
                if model.pulCustom {
                    TextField(model.T("es. mp3 txt jpg", "e.g. mp3 txt jpg"), text: $model.pulExt)
                        .textFieldStyle(.roundedBorder)
                        .font(.system(size: 13, design: .monospaced))
                        .padding(.leading, 25)
                        .help(model.L("cl.custom.note"))
                }

                Divider().overlay(Tema.ink(0.06))

                // modalità globale
                VStack(alignment: .leading, spacing: 6) {
                    rigaOpz(model.L("cl.mode")) {
                        Segmenti(voci: [(false, model.L("cl.mode.quar")), (true, model.L("cl.mode.del"))],
                                 scelta: $model.pulCancella, colore: model.pulCancella ? Tema.rosso : colSez) { model.segnaModificato() }
                    }
                    .help(model.L("cl.mode.quar.h"))
                    if model.pulCancella {
                        Text(model.L("cl.mode.del.h"))
                            .font(.system(size: 12)).foregroundColor(Tema.rossoTenue)
                    }
                }
            }
        }
    }

    // MARK: Pulizia — azioni
    var cleanupActionCard: some View {
        Group {
            HStack(spacing: 12) {
                Button { model.startCleanup(dryRun: false) } label: {
                    actionLabelRen(model.pulCancella ? model.L("cl.delete") : model.L("cl.quar"),
                                   model.pulCancella ? "trash.fill" : "tray.and.arrow.down",
                                   model.pulCancella ? danger : colSez)
                }
                .buttonStyle(.plain)
                .modifier(tasto("pulizia") { model.startCleanup(dryRun: false) })
                .disabled(model.folder == nil || model.running
                           || !(model.pulDotUnderscore || model.pulDsStore || model.pulNonAudio || model.pulCustom))

                if model.running {
                    Button { model.stopNow() } label: {
                        actionLabelRen(model.L("act.stop"), "stop.fill", danger)
                    }.buttonStyle(.plain)
                }
            }
        }
    }

    // riga con checkbox per la catena
    func checkRow(_ title: String, _ isOn: Binding<Bool>, _ hint: String) -> some View {
        let scelta = model.fuocoOpz == "spunta." + title
        return Button { isOn.wrappedValue.toggle(); model.segnaModificato() } label: {
            HStack(alignment: .center, spacing: 10) {
                Image(systemName: isOn.wrappedValue ? "checkmark.square.fill" : "square")
                    .foregroundColor(isOn.wrappedValue ? colSez : Tema.ink(0.35))
                    .font(.system(size: 15))
                Text(title).font(.system(size: 14)).foregroundColor(Tema.ink(scelta ? 1 : 0.55))
                Spacer()
            }
            .contentShape(Rectangle())
        }.buttonStyle(.plain)
        .modifier(Barretta(accesa: scelta, colore: colTesto))
        .modifier(Tasto(id: "spunta." + title, scelto: scelta, contorno: false) {
            isOn.wrappedValue.toggle(); model.segnaModificato()
        })
        .help(hint)
    }

    // MARK: Progresso
    var progressCard: some View {
        progressCardCorpo.id("avanzamento")
    }

    var progressCardCorpo: some View {
        cardView {
            VStack(alignment: .leading, spacing: 12) {
                HStack {
                    label(model.isDryRun ? model.L("prog.preview") : model.L("prog.progress"))
                    Spacer()
                    // controlli di interruzione, visibili mentre l'operazione gira
                    if model.running {
                        // Pausa/Riprendi solo per le operazioni che la supportano
                        // (normalizza, ricampiona: usano la cartella di controllo)
                        if model.opAttiva == .normalizza || model.opAttiva == .ricampiona {
                            Button { model.togglePause() } label: {
                                HStack(spacing: 4) {
                                    Image(systemName: model.paused ? "play.fill" : "pause.fill").font(.system(size: 12))
                                    Text(model.paused ? model.L("ctrl.riprendi") : model.L("ctrl.pausa")).font(.system(size: 12, weight: .semibold))
                                }
                                .foregroundColor(accent2)
                                .padding(.horizontal, 10).padding(.vertical, 5)
                                .background(RoundedRectangle(cornerRadius: 7).fill(accent2.opacity(0.12)))
                            }.buttonStyle(.plain)
                            .modifier(tasto("pausa", raggio: 10) { model.togglePause() })
                        }
                        Button { interrompiOperazioneCorrente() } label: {
                            HStack(spacing: 4) {
                                Image(systemName: "stop.fill").font(.system(size: 12))
                                Text(model.L("ctrl.interrompi")).font(.system(size: 12, weight: .semibold))
                            }
                            .foregroundColor(rosso)
                            .padding(.horizontal, 10).padding(.vertical, 5)
                            .background(RoundedRectangle(cornerRadius: 7).fill(rosso.opacity(0.12)))
                        }.buttonStyle(.plain)
                        .modifier(tasto("interrompi", raggio: 10) { interrompiOperazioneCorrente() })
                    }
                    if model.running {
                        // (1.1) riletto ogni secondo: il tempo scende anche durante un file lungo
                        TimelineView(.periodic(from: .now, by: 1)) { _ in
                            Text(model.etaOra())
                                .font(.system(size: 12, weight: .medium))
                                .foregroundColor(accent2)
                        }
                    }
                    // Pulizia e Rinomina avanzano per cartelle: mostro la percentuale
                    if model.opAttiva == .salute && model.totalCount == 0 {
                        EmptyView()               // operazioni istantanee (Togli, Elimina…)
                    } else if model.opAttiva == .rinomina || model.opAttiva == .pulizia {
                        Text("\(Int((model.progress * 100).rounded()))%")
                            .font(.system(size: 13, weight: .medium, design: .monospaced))
                            .foregroundColor(Tema.ink(0.7))
                    } else {
                        Text("\(model.doneCount) / \(model.totalCount)")
                            .font(.system(size: 13, weight: .medium, design: .monospaced))
                            .foregroundColor(Tema.ink(0.7))
                    }
                }
                GeometryReader { geo in
                    ZStack(alignment: .leading) {
                        Capsule().fill(Tema.ink(0.08))
                        Capsule().fill(accent)
                            .frame(width: geo.size.width * CGFloat(model.progress))
                            .animation(.easeOut(duration: 0.25), value: model.progress)
                    }
                }.frame(height: 8)

                // contatori live per categoria (solo nel run reale)
                if !model.isDryRun && (model.doneCount > 0 || model.finished) {
                    HStack(spacing: 14) {
                        switch model.opAttiva {
                        case .normalizza:
                            countChip(model.L("cnt.raised"), model.cAlzati, accent)
                            countChip(model.L("cnt.lowered"), model.cAbbassati, accent)
                            countChip(model.L("cnt.unchanged"), model.cCopiati, Tema.ink(0.5))
                            if model.cLr > 0 { countChip(model.L("cnt.lronly"), model.cLr, accent2) }
                        case .ricampiona:
                            countChip(model.L("cnt.resampled"), model.cAlzati, accent)
                            if model.cCopiati > 0 { countChip(model.L("cnt.unchanged"), model.cCopiati, Tema.ink(0.5)) }
                        case .rinomina:
                            countChip(model.L("cnt.renamed"), model.cAlzati, accent)
                        case .tag:
                            countChip(model.L("cnt.tagged"), model.cAlzati, accent)
                        case .pulizia:
                            countChip(model.pulCancella ? model.L("cnt.deleted") : model.L("cnt.quarantined"), model.doneOK, accent)
                        case .doppioni:
                            countChip(model.L("cnt.pairs"), model.coppieDoppioni.count, accent)
                        case .rotti, .salute:
                            if model.cRiparati > 0 { countChip(model.L("cnt.repaired"), model.cRiparati, accent) }
                            if model.cQuar > 0 { countChip(model.L("cnt.quarantined"), model.cQuar, accent2) }
                        case .avvio, .nessuna, .controllo:
                            EmptyView()
                        }
                        if model.cGia > 0 { countChip(model.L("cnt.gia"), model.cGia, accent) }
                        if model.cSaltati > 0 { countChip(model.L("cnt.skipped"), model.cSaltati, Tema.ink(0.5)) }
                    }
                }

                // barra sopra il log: etichetta e numero di errori
                HStack(spacing: 8) {
                    Text("LOG").font(.system(size: 12, weight: .bold)).tracking(1.0).foregroundColor(Tema.ink(0.35))
                    if !model.fails.isEmpty {
                        Text("\(model.fails.count) \(model.L("log.errors"))").font(.system(size: 12, weight: .semibold)).foregroundColor(accent2)
                    }
                    Spacer()
                }

                ScrollViewReader { sp in
                    ScrollView {
                        VStack(alignment: .leading, spacing: 2) {
                            ForEach(Array(model.log.enumerated()), id: \.offset) { i, line in
                                Text(line)
                                    .font(.system(size: 12, design: .monospaced))
                                    .foregroundColor(line.hasPrefix("FAIL") || line.hasPrefix(String(format: model.L("log.error"), "")) ? accent2 : Tema.ink(0.6))
                                    .id(i)
                            }
                        }.frame(maxWidth: .infinity, alignment: .leading)
                    }
                    .frame(height: 150)
                    .onChange(of: model.log.count) { _ in
                        if let last = model.log.indices.last { withAnimation { sp.scrollTo(last, anchor: .bottom) } }
                    }
                }
                .padding(10)
                .background(RoundedRectangle(cornerRadius: 8).fill(Tema.incavo(0.3)))

                if !model.fails.isEmpty {
                    warnRow(model.T("\(model.fails.count) file non elaborati. Gli originali sono intatti.", "\(model.fails.count) files not processed. The originals are untouched."))
                }
            }
        }
    }

    // MARK: Strumenti
    // Passo finale della normalizzazione: verifica che la -NORM sia completa,
    // e (solo quando sei sicuro) cancella gli originali per liberare spazio.
    // Compare solo a lavoro finito e solo se NON si è sovrascritto in-place.
    var toolsCard: some View {
        Group {
            if model.finished && !model.isDryRun && !model.inplace {
                cardView {
                    VStack(alignment: .leading, spacing: 14) {
                        label(model.L("fin.label"))
                        Text(model.L("fin.desc"))
                            .font(.system(size: 12)).foregroundColor(Tema.ink(0.5))

                        toolRow(model.L("fin.verify"), model.L("fin.verify.sub"),
                                "checkmark.seal") { model.runVerify() }
                        if let v = model.verifyResult {
                            Text(v).font(.system(size: 13)).foregroundColor(v.hasPrefix("✓") ? accent : accent2)
                        }
                        Divider().overlay(Tema.ink(0.06))
                        Button {
                            deleteTypedText = ""
                            showDeleteConfirm = true
                        } label: {
                            HStack {
                                Image(systemName: "trash.fill").foregroundColor(danger)
                                VStack(alignment: .leading, spacing: 2) {
                                    Text(model.L("fin.delete")).font(.system(size:13,weight:.semibold)).foregroundColor(Tema.ink(1))
                                    Text(model.L("fin.delete.sub"))
                                        .font(.system(size:10)).foregroundColor(Tema.ink(0.45))
                                }
                                Spacer()
                            }
                        }.buttonStyle(.plain)
                        .modifier(tasto("cancella", raggio: 10) {
                            deleteTypedText = ""
                            showDeleteConfirm = true
                        })
                        .disabled(model.folder == nil)
                    }
                }
            }
        }
        .sheet(isPresented: $showDeleteConfirm) { deleteSheet }
    }

    // MARK: Sheet cancellazione
    var deleteSheet: some View {
        VStack(spacing: 18) {
            Image(systemName: "exclamationmark.triangle.fill")
                .font(.system(size: 40 * Tema.k)).foregroundColor(accent2)
            Text(model.L("del.title"))
                .font(Tema.serif(21, relativeTo: .title2)).foregroundColor(Tema.ink(1))
            Text(model.L("del.body"))
                .font(.system(size: 13)).foregroundColor(Tema.ink(0.6))
                .multilineTextAlignment(.center)
            Text(model.L("del.type"))
                .font(.system(size: 13)).foregroundColor(Tema.ink(0.7))
            TextField("", text: $deleteTypedText)
                .textFieldStyle(.roundedBorder).frame(width: 200)
            HStack(spacing: 12) {
                Button(model.L("del.cancel")) { showDeleteConfirm = false }
                    .buttonStyle(SoftButton(color: Tema.ink(0.2)))
                Button(model.L("del.confirm")) {
                    model.deleteSource(confirmed: deleteTypedText == model.L("del.word"))
                    showDeleteConfirm = false
                }
                .buttonStyle(SoftButton(color: Tema.rosso))
                .disabled(deleteTypedText != model.L("del.word"))
            }
        }
        .padding(30).frame(width: 420)
        .background(card)
    }

    // MARK: componenti
    func cardView<C: View>(@ViewBuilder _ content: () -> C) -> some View {
        // (1.2) come il Card di Teca: fondo pieno, filo sottile, ombra leggera
        content()
            .padding(16)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(
                RoundedRectangle(cornerRadius: 14, style: .continuous)
                    .fill(Tema.card)
                    .shadow(color: Color.black.opacity(0.10), radius: 6, y: 2)
            )
            .overlay(RoundedRectangle(cornerRadius: 14, style: .continuous).strokeBorder(Tema.linea, lineWidth: 0.5))
    }

    func label(_ t: String) -> some View {
        Text(t).font(Tema.serif(17, relativeTo: .headline))
            .foregroundColor(Tema.ink(0.95))
    }

    func sliderRow(_ name: String, value: Binding<Double>, range: ClosedRange<Double>,
                   step: Double, fmt: String, hint: String) -> some View {
        VStack(alignment: .leading, spacing: 3) {
            rigaOpz(name) {
                Slider(value: value, in: range, step: step).tint(colSez)
                    .onChange(of: value.wrappedValue) { _ in model.segnaModificato() }
                    .modifier(Tasto(id: "cursore." + name, scelto: model.fuocoOpz == "cursore." + name, contorno: false,
                                    cambia: { di in
                                        let v = value.wrappedValue + Double(di) * step
                                        value.wrappedValue = min(max((v / step).rounded() * step, range.lowerBound), range.upperBound)
                                    }, azione: { }))
                Text(String(format: fmt, value.wrappedValue))
                    .font(.system(size: 13, weight: .semibold, design: .monospaced))
                    .foregroundColor(colTesto)
                    .frame(width: 56, alignment: .trailing)
            }
            Text(hint).font(.system(size: 12)).foregroundColor(Tema.sub)
                .padding(.leading, 174)
        }
    }

    /// (1.2) come le altre spunte delle Opzioni (la spiegazione passandoci sopra)
    func toggleRow(_ name: String, isOn: Binding<Bool>, hint: String) -> some View {
        checkRow(name, isOn, hint)
    }

    // sfondo curato per i pulsanti grandi: gradiente verticale + ombra colorata
    func bigButtonBG(_ c: Color) -> some View {
        RoundedRectangle(cornerRadius: 11)
            .fill(LinearGradient(colors: [c, c.opacity(0.82)], startPoint: .top, endPoint: .bottom))
            .shadow(color: c.opacity(0.35), radius: 7, x: 0, y: 3)
    }

    func actionLabel(_ t: String, _ icon: String, _ c: Color) -> some View {
        BottoneGrande(testo: t, icona: icon, colore: c, spento: (model.folder == nil || !model.envReady))
    }

    func toolRow(_ title: String, _ sub: String, _ icon: String, _ action: @escaping () -> Void) -> some View {
        Button(action: action) {
            HStack {
                Image(systemName: icon).foregroundColor(accent).frame(width: 22)
                VStack(alignment: .leading, spacing: 2) {
                    Text(title).font(.system(size: 14, weight: .semibold)).foregroundColor(Tema.ink(1))
                    Text(sub).font(.system(size: 12)).foregroundColor(Tema.ink(0.45))
                }
                Spacer()
                Image(systemName: "play.circle").foregroundColor(Tema.ink(0.3))
            }
        }.buttonStyle(.plain)
        .modifier(tasto("verifica", raggio: 10, action))
        .disabled(model.folder == nil)
    }

    func countChip(_ name: String, _ n: Int, _ c: Color) -> some View {
        VStack(spacing: 1) {
            Text("\(n)").font(.system(size: 15 * Tema.k, weight: .bold, design: .monospaced)).foregroundColor(c)
            Text(name).font(.system(size: 11)).foregroundColor(Tema.ink(0.4))
        }
    }

    func warnRow(_ t: String) -> some View {
        HStack(spacing: 8) {
            Image(systemName: "exclamationmark.triangle.fill").foregroundColor(accent2).font(.system(size:11))
            Text(t).font(.system(size: 12)).foregroundColor(accent2)
        }
    }

    // MARK: - Barra preset (sempre visibile sotto l'header)
    @State private var showNuovoPreset = false
    @State private var nomeNuovoPreset = ""

    // risultati doppioni: coppie con scelta
    var doppioniResultCard: some View {
        Group {
            if !model.coppieDoppioni.isEmpty {
                cardView {
                    VStack(alignment: .leading, spacing: 10) {
                        Text(model.L("sal.coppie") + " (\(model.coppieDoppioni.count))")
                            .font(Tema.serif(17, relativeTo: .headline)).foregroundColor(Tema.ink(1))
                        ForEach(Array(model.coppieDoppioni.enumerated()), id: \.offset) { _, c in
                            VStack(alignment: .leading, spacing: 3) {
                                Text("\(c.sim)% — \(c.a)").font(.system(size: 13)).foregroundColor(Tema.ink(0.9))
                                Text("⇆ \(c.b)").font(.system(size: 13)).foregroundColor(Tema.ink(0.6))
                            }
                            .padding(.vertical, 4)
                            Divider().overlay(Tema.ink(0.05))
                        }
                        Text(model.L("sal.coppie.nota")).font(.system(size: 12)).foregroundColor(Tema.ink(0.45))
                    }
                }
            }
        }
    }

    // MARK: - AVVIO VELOCE card
    var avvioVeloceCard: some View {
        cardView {
            VStack(alignment: .leading, spacing: 14) {
                // la cartella si sceglie nella scheda in alto, comune a tutti i pannelli
                // riepilogo essenziale col preset attivo
                VStack(alignment: .leading, spacing: 8) {
                    Text(model.L("avvio.usa") + " “\(model.presetAttivo?.nome ?? "Standard")”")
                        .font(.system(size: 14, weight: .semibold)).foregroundColor(colTesto)
                    // (1.2) le fasi vere, nell'ordine in cui girano; quelle spente non compaiono
                    if model.salRotti || model.salDoppioni {
                        riepilogoRiga("cross.case.fill", model.L("sez.salute"), Tema.tSalute)
                    }
                    riepilogoRiga("textformat", model.L("str.pulizia"), Tema.tOrdine)
                    if model.convHaQualcosa {
                        riepilogoRiga("speaker.wave.2.fill", model.L("rs.label"), Tema.tSuono)
                    }
                    riepilogoRiga("speaker.wave.2.fill", model.L("norm.params"), Tema.tSuono)
                    if !model.renameOps().isEmpty {
                        riepilogoRiga("textformat", model.L("str.rinomina"), Tema.tOrdine)
                    }
                    if !model.tagOps().isEmpty {
                        riepilogoRiga("textformat", model.L("str.tag"), Tema.tOrdine)
                    }
                }
                ComeFunziona("avvio", colore: colSez, en: inglese)
                if model.avvioCalcolo {
                    HStack(spacing: 8) {
                        ProgressView().controlSize(.small)
                        Text(model.L("avv.preparo")).font(.system(size: 14)).foregroundColor(Tema.ink(0.7))
                    }
                    .padding(.vertical, 6)
                } else {
                    Button {
                        model.preparaAvvioVeloce()
                    } label: {
                        actionLabel(model.L("avvio.vai"), "bolt.fill", colSez)
                    }
                    .buttonStyle(.plain)
                    .modifier(tasto("avvio") { model.preparaAvvioVeloce() })
                    .disabled(model.folder == nil || model.running || !model.envReady)
                }
            }
        }
    }

    // MARK: - Finestra di conferma dell'Avvio veloce
    var avvioConfermaSheet: some View {
        let gb: (Int64) -> String = { ByteCountFormatter.string(fromByteCount: $0, countStyle: .file) }
        let kHz = model.convHaQualcosa ? model.convSuffisso.replacingOccurrences(of: "-", with: " · ")
                                       : model.L("cv.nessuna")
        let lufs = String(format: "%.0f", model.targetLUFS)
        var salute: [String] = []
        if model.salRotti { salute.append(model.L("avv.salute.rot")) }
        if model.salDoppioni { salute.append(model.L("avv.salute.dop")) }
        let nomeCopia = model.folder.map { model.nomeCopia(per: $0).lastPathComponent } ?? ""

        return VStack(alignment: .leading, spacing: 16) {
            // titolo
            HStack(spacing: 10) {
                Image(systemName: "bolt.fill").foregroundColor(accent).font(.system(size: 18 * Tema.k))
                Text(model.L("avv.titolo")).font(Tema.serif(22, relativeTo: .title2)).foregroundColor(Tema.ink(1))
            }
            VStack(alignment: .leading, spacing: 3) {
                Text(model.folder?.lastPathComponent ?? "").font(.system(size: 14, weight: .medium)).foregroundColor(Tema.ink(1))
                Text(model.L("avvio.usa") + " “\(model.presetAttivo?.nome ?? "Standard")”")
                    .font(.system(size: 13)).foregroundColor(Tema.ink(0.5))
            }

            // cosa succederà, fase per fase
            VStack(alignment: .leading, spacing: 10) {
                confermaRiga("cross.case.fill", Tema.sSalute, model.L("sez.salute"),
                             salute.isEmpty ? model.L("avv.salute.off")
                                            : String(format: model.L("avv.salute"), model.avvioFileAudio, salute.joined(separator: " + ")))
                confermaRiga("textformat", Tema.sOrdine, model.L("sez.ordine"),
                             String(format: model.L("avv.ordine"), model.avvioFileServizio, model.avvioRinomine)
                             + (model.tagOps().isEmpty ? "" : " · " + avvioTagTesto))
                confermaRiga("speaker.wave.2.fill", Tema.sSuono, model.L("sez.suono"),
                             String(format: model.L("avv.suono"), model.avvioFileAudio, kHz, lufs))
            }
            .padding(14)
            .background(RoundedRectangle(cornerRadius: 12).fill(Tema.ink(0.04)))

            // dove lavorare
            VStack(alignment: .leading, spacing: 8) {
                Text(model.L("avv.dove")).font(.system(size: 13, weight: .semibold)).foregroundColor(Tema.ink(0.6))
                Picker("", selection: $model.avvioSuCopia) {
                    Text(model.L("avv.copia")).tag(true)
                    Text(model.L("avv.originali")).tag(false)
                }
                .pickerStyle(.radioGroup)
                .labelsHidden()
                if model.avvioSuCopia {
                    Text(String(format: model.L("avv.copia.desc"), nomeCopia))
                        .font(.system(size: 12)).foregroundColor(Tema.ink(0.55))
                    if model.avvioLiberi > 0 {
                        Text(String(format: model.L("avv.spazio"), gb(model.avvioByte), gb(model.avvioLiberi)))
                            .font(.system(size: 12))
                            .foregroundColor(model.avvioSpazioOK ? Tema.ink(0.45) : rosso)
                    }
                    if !model.avvioSpazioOK {
                        Text(model.L("avv.spazio.no")).font(.system(size: 12, weight: .semibold)).foregroundColor(rosso)
                    }
                } else {
                    Text(model.L("avv.originali.desc"))
                        .font(.system(size: 12)).foregroundColor(accent2)
                }
            }

            // pulsanti
            HStack {
                Spacer()
                Button(model.L("annulla")) { model.avvioAnteprima = false }
                    .keyboardShortcut(.cancelAction)
                Button(model.L("avvio.vai")) { model.avvioVeloceEsegui() }
                    .keyboardShortcut(.defaultAction)
                    .disabled(model.avvioSuCopia && !model.avvioSpazioOK)
            }
        }
        .padding(24)
        .frame(width: 460)
        .background(bg)
        .preferredColorScheme(Tema.chiaro ? .light : .dark)
    }

    func confermaRiga(_ icon: String, _ c: Color, _ titolo: String, _ testo: String) -> some View {
        HStack(alignment: .top, spacing: 10) {
            Image(systemName: icon).foregroundColor(c).font(.system(size: 14)).frame(width: 18)
            VStack(alignment: .leading, spacing: 2) {
                Text(titolo).font(.system(size: 14, weight: .semibold)).foregroundColor(Tema.ink(1))
                Text(testo).font(.system(size: 13)).foregroundColor(Tema.ink(0.65))
                    .fixedSize(horizontal: false, vertical: true)
            }
            Spacer(minLength: 0)
        }
    }

    func riepilogoRiga(_ icon: String, _ t: String, _ c: Color) -> some View {
        HStack(spacing: 9) {
            Image(systemName: icon).foregroundColor(c).font(.system(size: 14)).frame(width: 18)
            Text(t).font(.system(size: 14)).foregroundColor(Tema.ink(0.85))
            Spacer()
        }
    }

    // MARK: - CONTROLLO LIBRERIA (stile CleanMyMac)
    // (1.2) Controllo: rettangoli da spuntare (la spiegazione è nella ⓘ), Opzioni a parte
    var controlloCard: some View {
        strumento(model.L("ctl.label"), model.L("ctl.sotto"), guida: "controllo", foglio: .controllo) {
            VStack(alignment: .leading, spacing: 12) {
                Grid(horizontalSpacing: 8, verticalSpacing: 8) {
                    GridRow {
                        ctlTessera(model.L("ctl.vuote"), model.L("ctl.vuote.d"), "folder", $model.ctlVuote, lento: false)
                        ctlTessera(model.L("ctl.lunghi"), model.L("ctl.lunghi.d"), "ruler", $model.ctlLunghi, lento: false)
                        ctlTessera(model.L("ctl.lossy"), model.L("ctl.lossy.d"), "music.note", $model.ctlLossy, lento: false)
                        ctlTessera(model.L("ctl.tagmanc"), model.L("ctl.tagmanc.d"), "tag.slash", $model.ctlTagManc, lento: false)
                    }
                    GridRow {
                        ctlTessera(model.L("ctl.chk.rotti"), model.L("ctl.chk.rotti.h"), "exclamationmark.triangle", $model.ctrlRotti)
                        ctlTessera(model.L("ctl.chk.dop"), model.L("ctl.chk.dop.h"), "square.on.square", $model.ctrlDoppioni)
                        ctlTessera(model.L("ctl.chk.mono"), model.L("ctl.chk.mono.h"), "speaker.wave.2", $model.ctrlMono)
                        ctlTessera(model.L("ctl.chk.f24"), model.L("ctl.chk.f24.h"), "waveform", $model.ctrlF24)
                    }
                }
                Button { model.avviaControllo() } label: {
                    actionLabel(model.L("act.avvia"), "play.fill", colSez)
                }
                .buttonStyle(.plain)
                .modifier(tasto("controllo") { model.avviaControllo() })
                .disabled(model.folder == nil || model.running || model.ctrlInCorso || !model.resampleReady)
            }
        }
    }

    /// (1.2) Un controllo: icona e nome, "lento" se ascolta ogni file. Clic = acceso/spento:
    /// acceso ha l'icona piena e il bordo colorato. La spiegazione compare passandoci sopra.
    func ctlTessera(_ titolo: String, _ desc: String, _ icona: String, _ isOn: Binding<Bool>,
                    lento: Bool = true) -> some View {
        let on = isOn.wrappedValue
        return Button { isOn.wrappedValue.toggle(); model.segnaModificato() } label: {
            HStack(spacing: 9) {
                ZStack {
                    RoundedRectangle(cornerRadius: 6).fill(on ? colSez : Tema.ink(0.07))
                        .frame(width: 26, height: 26)
                    Image(systemName: icona).font(.system(size: 12, weight: .semibold))
                        .foregroundColor(on ? .white : Tema.sub)
                }
                VStack(alignment: .leading, spacing: 2) {
                    Text(titolo).font(Tema.serif(14.5, relativeTo: .headline))
                        .foregroundColor(on ? Tema.ink(1) : Tema.sub)
                        .lineLimit(2).fixedSize(horizontal: false, vertical: true)
                    if lento {
                        Text(model.L("ctl.tag.lento"))
                            .font(.system(size: 11))
                            .foregroundColor(Tema.sub)
                    }
                }
                Spacer(minLength: 0)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(.horizontal, 10).padding(.vertical, 8)
            .background(RoundedRectangle(cornerRadius: 10).fill(Tema.ink(on ? 0.06 : 0.02)))
            .overlay(RoundedRectangle(cornerRadius: 10).stroke(on ? colSez.opacity(0.5) : Tema.ink(0.07), lineWidth: 1))
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .modifier(tasto("ctl." + icona, raggio: 13) { isOn.wrappedValue.toggle(); model.segnaModificato() })
        .help(desc)
        .disabled(model.ctrlInCorso)
    }

    /// (1.2) Compressione FLAC di Normalizza, Riporta a 16 bit e Correggi: 8 o 5
    var flacScelta: some View {
        VStack(alignment: .leading, spacing: 3) {
            rigaOpz(model.L("flac.liv")) {
                Segmenti(voci: [(8, model.L("flac.8")), (5, model.L("flac.5"))],
                         scelta: $model.flacLivello, colore: colSez) { model.segnaModificato() }
            }
            Text(model.L("flac.liv.h")).font(.system(size: 12)).foregroundColor(Tema.sub)
                .padding(.leading, 174)
        }
    }

    /// Opzioni del controllo: processi paralleli e memoria dei file già controllati
    var controlloOpzioni: some View {
        cardView {
            VStack(alignment: .leading, spacing: 16) {
                sliderRow(model.L("norm.jobs"), value: $model.ctlJobs, range: 1...Double(max(4, model.coreCount)),
                          step: 1, fmt: "%.0f",
                          hint: String(format: model.L("ui.processi.h"), model.jobsConsigliati))
                    .disabled(model.ctrlInCorso)
                // (1.1) memoria: i file già controllati e non cambiati non si ri-analizzano
                rigaOpz(model.L("opz.memoria")) {
                    Segmenti(voci: [(true, model.L("opz.salta")), (false, model.L("opz.ricontrolla"))],
                             scelta: $model.ctlMemoria, colore: colSez) { model.segnaModificato() }
                }
                .help(model.L("ctl.memoria.h"))
                .disabled(model.ctrlInCorso)
                flacScelta.disabled(model.ctrlInCorso)
            }
        }
    }

    // ── 3. Riparazioni: interventi sui file (separati dai controlli, che non toccano niente)
    @State private var confermaTraktor = false
    var riparazioniCard: some View {
        let n = model.traktorTrovati
        return cardView {
            VStack(alignment: .leading, spacing: 12) {
                label(model.L("rip.label"))
                Text(model.L("rip.desc"))
                    .font(.system(size: 13)).foregroundColor(Tema.sub)
                    .fixedSize(horizontal: false, vertical: true)
                ComeFunziona("riparazioni", colore: colSez, en: inglese)
                if let n = n {
                    Text(n == 0 ? model.L("rip.traktor.nessuno") : String(format: model.L("rip.traktor.trovati"), n))
                        .font(.system(size: 13, weight: .semibold)).foregroundColor(n == 0 ? colTesto : accent2)
                }
                Button {
                    if (n ?? 0) > 0 { confermaTraktor = true } else { model.cercaTraktor() }
                } label: {
                    BottoneGrande(testo: (n ?? 0) > 0 ? model.L("ctl.correggi") : model.L("rip.cerca"),
                                  icona: (n ?? 0) > 0 ? "wrench.and.screwdriver.fill" : "magnifyingglass",
                                  colore: colSez)
                }.buttonStyle(.plain)
                // (1.2) spento solo il pulsante: "Come funziona" si apre anche senza cartella
                .modifier(tasto("traktor") {
                    if (model.traktorTrovati ?? 0) > 0 { confermaTraktor = true } else { model.cercaTraktor() }
                })
                .disabled(model.folder == nil || model.running || model.ctrlInCorso)
            }
        }
        .alert(model.L("rip.conferma.titolo"), isPresented: $confermaTraktor) {
            Button(model.L("confirm.no"), role: .cancel) { }
            Button(model.L("ctl.correggi"), role: .destructive) { model.correggiTraktor() }
        } message: {
            Text(String(format: model.L("rip.conferma.testo"), model.traktorTrovati ?? 0))
        }
    }

    func ripVoce(_ titolo: String, _ desc: String, esito: String?, coloreEsito: Color) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(titolo).font(.system(size: 14, weight: .medium)).foregroundColor(Tema.ink(1))
                .help(desc)        // (1.2) la spiegazione al passaggio; il dettaglio è nella guida
            if let e = esito {
                Text(e).font(.system(size: 12, weight: .semibold)).foregroundColor(coloreEsito).padding(.top, 4)
                    .fixedSize(horizontal: false, vertical: true)
            }
        }
    }

    /// Voce del controllo: con `isOn` è un controllo lento da spuntare,
    /// senza è uno di quelli che si fanno sempre.
    func ctlVoce(_ titolo: String, _ desc: String, _ isOn: Binding<Bool>? = nil, lento: Bool = true,
                 traktor: Bool = false) -> some View {
        // etichetta: "lento" per i controlli che ascoltano ogni file, "a scelta" per Traktor,
        // nessuna per le voci veloci (accese di base)
        let tag: String? = lento ? "ctl.tag.lento" : (traktor ? "ctl.tag.scelta" : nil)
        let tc: Color = lento ? accent2 : blu
        return Button { isOn?.wrappedValue.toggle(); model.segnaModificato() } label: {
            HStack(alignment: .top, spacing: 10) {
                if let b = isOn {
                    Image(systemName: b.wrappedValue ? "checkmark.square.fill" : "square")
                        .foregroundColor(b.wrappedValue ? accent : Tema.ink(0.3))
                        .font(.system(size: 15 * Tema.k))
                } else {
                    Image(systemName: "checkmark").foregroundColor(accent.opacity(0.6))
                        .font(.system(size: 13, weight: .semibold)).frame(width: 15)
                }
                VStack(alignment: .leading, spacing: 1) {
                    HStack(spacing: 6) {
                        Text(titolo).font(.system(size: 14, weight: .medium)).foregroundColor(Tema.ink(1))
                        if let tg = tag {
                            Text(model.L(tg))
                                .font(.system(size: 11, weight: .bold))
                                .foregroundColor(tc)
                                .padding(.horizontal, 5).padding(.vertical, 1)
                                .background(RoundedRectangle(cornerRadius: 4).fill(tc.opacity(0.12)))
                        }
                    }
                    Text(desc).font(.system(size: 12)).foregroundColor(Tema.ink(0.4))
                        .fixedSize(horizontal: false, vertical: true)
                }
                Spacer()
            }
        }
        .buttonStyle(.plain)
        .disabled(model.ctrlInCorso)      // le voci "sempre" non fanno niente al clic
    }

    func ctlCheck(_ t: String, _ isOn: Binding<Bool>) -> some View {
        Button { isOn.wrappedValue.toggle() } label: {
            HStack(spacing: 10) {
                Image(systemName: isOn.wrappedValue ? "checkmark.square.fill" : "square")
                    .foregroundColor(isOn.wrappedValue ? accent : Tema.ink(0.3))
                    .font(.system(size: 15 * Tema.k))
                Text(t).font(.system(size: 14)).foregroundColor(Tema.ink(1))
                Spacer()
            }
        }
        .buttonStyle(.plain)
        .disabled(model.ctrlInCorso)
    }

    /// Una sola scheda, come in Ordine e Suono: avanzamento in alto (con la fase
    /// e il conteggio dei file), poi il risultato del controllo.
    @ViewBuilder
    var controlloRisultati: some View {
        if model.ctrlInCorso || model.ctrl != nil {
            cardView {
                VStack(alignment: .leading, spacing: 12) {
                    // (1.2) la barra serve solo mentre il controllo gira: a controllo finito
                    // restano i risultati (niente barra al 100% che ripete "finito")
                    if model.ctrlInCorso {
                    HStack {
                        label(model.L("prog.progress"))
                        Spacer()
                        Text("\(Int((model.ctrlProgress * 100).rounded()))%")
                            .font(.system(size: 13, weight: .medium, design: .monospaced))
                            .foregroundColor(Tema.ink(0.7))
                        if model.ctrlInCorso {
                            Button { model.stopControllo() } label: {
                                HStack(spacing: 4) {
                                    Image(systemName: "stop.fill").font(.system(size: 12))
                                    Text(model.L("ctrl.interrompi")).font(.system(size: 12, weight: .semibold))
                                }
                                .foregroundColor(rosso)
                                .padding(.horizontal, 10).padding(.vertical, 5)
                                .background(RoundedRectangle(cornerRadius: 7).fill(rosso.opacity(0.12)))
                            }.buttonStyle(.plain)
                            .modifier(tasto("interrompi.controllo", raggio: 10) { model.stopControllo() })
                        }
                    }
                    GeometryReader { geo in
                        ZStack(alignment: .leading) {
                            Capsule().fill(Tema.ink(0.08))
                            Capsule().fill(accent)
                                .frame(width: geo.size.width * CGFloat(model.ctrlProgress))
                                .animation(.easeOut(duration: 0.25), value: model.ctrlProgress)
                        }
                    }.frame(height: 8)
                    }
                    if model.ctrlInCorso {
                        // a che punto è: una riga che cambia a ogni fase
                        TimelineView(.periodic(from: .now, by: 1)) { _ in
                            HStack(spacing: 10) {
                                Text(model.ctrlFase)
                                    .font(.system(size: 12, design: .monospaced))
                                    .foregroundColor(Tema.ink(0.7))
                                Spacer(minLength: 0)
                                // (1.2) tempo rimanente della fase in corso
                                Text(model.ctrlEta())
                                    .font(.system(size: 12, weight: .medium))
                                    .foregroundColor(accent2)
                            }
                        }
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(12)
                            .background(RoundedRectangle(cornerRadius: 10).fill(Tema.incavo(0.25)))
                    } else if let d = model.ctrl {
                        controlloEsito(d)
                    }
                }
                // (1.2) il riepilogo esce e rientra con una dissolvenza breve
                .animation(.easeInOut(duration: 0.3), value: model.running)
            }
        }
    }

    @ViewBuilder
    func controlloEsito(_ d: ControlloDati) -> some View {
        let ign = model.ctrlIgnorati
        let n = d.daSistemare(ign)
        // una voce dei risultati è in lavorazione (Riporta a 16 bit, Correggi, Elimina…)
        let sistemando = model.running && model.opAttiva == .salute && !model.saluteDaRiparazioni
        let tl = String(format: "%.1f", model.targetLUFS)
                VStack(alignment: .leading, spacing: 10) {
                    // (1.2) mentre si sistema una voce il riepilogo sparisce: l'avanzamento
                    // è subito sotto e "N voci da guardare" sarebbe solo una ripetizione
                    if !sistemando {
                    HStack(spacing: 12) {
                        Image(systemName: n == 0 ? "checkmark.seal.fill" : "exclamationmark.circle.fill")
                            .foregroundColor(n == 0 ? accent : accent2)
                            .font(.system(size: 24 * Tema.k))
                        VStack(alignment: .leading, spacing: 2) {
                            Text(n == 0 ? model.L("ctl.ok") : String(format: model.L("ctl.dasistemare"), n))
                                .font(Tema.serif(18, relativeTo: .title3)).foregroundColor(Tema.ink(1))
                            Text(String(format: model.L("ctl.riassunto"), d.audioN, AppModel.peso(d.audioByte)))
                                .font(.system(size: 12)).foregroundColor(Tema.ink(0.55))
                        }
                        Spacer()
                    }
                    .transition(.opacity.combined(with: .move(edge: .top)))
                    }
                    if d.vuote > 0 && !ign.contains("vuote") {
                        ctlRiga("folder", accent2, model.L("ctl.vuote"), "\(d.vuote)",
                                model.L("ctl.elimina"), id: "vuote") { model.eliminaCartelleVuote() }
                    }
                    if d.lunghiN > 0 && !ign.contains("lunghi") {
                        ctlRiga("ruler", accent2, model.L("ctl.lunghi"), "\(d.lunghiN)", nil, id: "lunghi") { }
                    }
                    if d.tagMancCart > 0 && !ign.contains("tagmanc") {
                        ctlRiga("tag", accent2, model.L("ctl.tagmanc"),
                                String(format: model.L("ctl.tagmanc.val"), d.tagMancCart, d.tagMancN), nil, id: "tagmanc") { }
                    }
                    if let x = d.rotti, x > 0, !ign.contains("rotti") {
                        ctlRiga("bandage", rosso, model.L("ctl.rotti"), "\(x)",
                                model.L("ctl.correggi"), id: "rotti") { model.riparaRotti() }
                    }
                    if let x = d.doppioni, x > 0, !ign.contains("doppioni") {
                        ctlRiga("doc.on.doc", accent2, model.L("ctl.doppioni"), "\(x)", nil, id: "doppioni") { }
                    }
                    if let m = d.mono, !m.isEmpty, !ign.contains("mono") {
                        ctlRiga("circle.lefthalf.filled", Tema.ink(0.5), model.L("ctl.mono"), "\(m.count)", nil, id: "mono") { }
                    }
                    if let x = d.f24, !x.isEmpty, !ign.contains("f24") {
                        ctlRiga("waveform", accent2, model.L("ctl.f24"), "\(x.count)",
                                model.L("ctl.a16"), id: "f24", desc: model.L("ctl.f24.d")) { model.riportaA16() }
                    }
                    if d.lossyN > 0 && !ign.contains("lossy") {
                        ctlRiga("waveform.path.ecg", Tema.ink(0.5), model.L("ctl.lossy"),
                                "\(d.lossyN) · \(AppModel.peso(d.lossyByte))", nil, id: "lossy") { }
                    }
                    // (1.2) tolta la riga "Non controllati: …": le spunte sopra lo dicono già
                    if d.memo > 0 && !sistemando {
                        Text(String(format: model.L("ctl.memo"), d.memo))
                            .font(.system(size: 12)).foregroundColor(Tema.ink(0.4))
                            .fixedSize(horizontal: false, vertical: true)
                    }
                    if !ign.isEmpty {
                        HStack(spacing: 6) {
                            Image(systemName: "eye.slash").font(.system(size: 12))
                            Text(String(format: model.L("ctl.ignorate"), ign.count)).font(.system(size: 12))
                            Button(model.L("ctl.mostra")) { model.ctrlIgnorati = [] }
                                .buttonStyle(.plain).font(.system(size: 12, weight: .semibold)).foregroundColor(blu)
                                .modifier(tasto("mostra", raggio: 8) { model.ctrlIgnorati = [] })
                        }
                        .foregroundColor(Tema.ink(0.45))
                    }
                }
        if n > 0 { resocontoContenuto(d, ign) }
    }

    /// Resoconto testuale (come il registro delle altre schede): i file di ogni voce,
    /// in sezioni che si aprono e si chiudono.
    func resocontoContenuto(_ d: ControlloDati, _ ign: Set<String>) -> some View {
        let tl = String(format: "%.1f", model.targetLUFS)
        let tutte: [SezioneResoconto] = [
            .init(id: "vuote", titolo: model.L("ctl.vuote"), n: d.vuote, righe: d.elenchi["vuote"] ?? []),
            .init(id: "lunghi", titolo: model.L("ctl.lunghi"), n: d.lunghiN, righe: d.lunghi),
            .init(id: "tagmanc", titolo: model.L("ctl.tagmanc"), n: d.tagMancCart,
                  righe: d.tagCart.map { c -> String in
                      let campi = c.campi.map { model.L("ctl.campo." + $0) }.joined(separator: ", ")
                      return c.path + "  ·  " + String(format: model.L("ctl.tagmanc.riga"), c.n, campi)
                  }),
            .init(id: "rotti", titolo: model.L("ctl.rotti"), n: d.rotti ?? 0, righe: d.elenchi["rotti"] ?? []),
            .init(id: "doppioni", titolo: model.L("ctl.doppioni"), n: d.doppioni ?? 0, righe: d.elenchi["doppioni"] ?? []),
            .init(id: "mono", titolo: model.L("ctl.mono"), n: d.mono?.count ?? 0, righe: d.mono ?? []),
            .init(id: "f24", titolo: model.L("ctl.f24"), n: d.f24?.count ?? 0, righe: d.f24 ?? []),
            .init(id: "lossy", titolo: model.L("ctl.lossy"), n: d.lossyN, righe: d.elenchi["lossy"] ?? []),
        ]
        let sezioni = tutte.filter { $0.n > 0 && !ign.contains($0.id) }
        return VStack(alignment: .leading, spacing: 10) {
                HStack {
                    label(model.L("ctl.resoconto"))
                    Spacer()
                    // (1.2) con una sezione aperta (anche di migliaia di righe) si richiude tutto da qui
                    if !sezioniAperte.isEmpty {
                        Button { sezioniAperte.removeAll() } label: {
                            HStack(spacing: 4) {
                                Image(systemName: "chevron.up").font(.system(size: 11, weight: .bold))
                                Text(model.L("ctl.riduci")).font(.system(size: 12, weight: .semibold))
                            }
                            .foregroundColor(blu)
                        }
                        .buttonStyle(.plain)
                    }
                }
                ScrollView {
                    // intestazioni fisse: scorrendo una lista lunga il titolo della
                    // sezione resta in alto e si può richiudere in qualsiasi momento
                    LazyVStack(alignment: .leading, spacing: 1, pinnedViews: [.sectionHeaders]) {
                        ForEach(sezioni) { s in
                            let aperta = sezioniAperte.contains(s.id)
                            Section {
                            if aperta {
                                // una riga per file, caricate man mano (anche migliaia)
                                ForEach(Array(s.righe.enumerated()), id: \.offset) { _, r in
                                    Text(r).font(.system(size: 12, design: .monospaced))
                                        .foregroundColor(Tema.ink(0.6)).lineLimit(1).truncationMode(.middle)
                                        .textSelection(.enabled)
                                        .padding(.leading, 16)
                                }
                                if s.n > s.righe.count {
                                    Text(String(format: model.L("ctl.altri"), s.n - s.righe.count))
                                        .font(.system(size: 12, design: .monospaced)).foregroundColor(Tema.ink(0.4))
                                        .padding(.leading, 16)
                                }
                                Color.clear.frame(height: 4)
                            }
                            } header: {
                            Button {
                                if aperta { sezioniAperte.remove(s.id) } else { sezioniAperte.insert(s.id) }
                            } label: {
                                HStack(spacing: 6) {
                                    Image(systemName: aperta ? "chevron.down" : "chevron.right")
                                        .font(.system(size: 11, weight: .bold)).frame(width: 10)
                                    Text("\(s.titolo)  (\(s.n))").font(.system(size: 13, weight: .semibold, design: .monospaced))
                                    Spacer()
                                    if aperta {
                                        Text(model.L("ctl.riduci")).font(.system(size: 12)).foregroundColor(Tema.ink(0.45))
                                    }
                                }
                                .foregroundColor(Tema.ink(0.85))
                                .padding(.vertical, 3)
                                .contentShape(Rectangle())
                                .background(ZStack { Tema.card; Tema.incavo(0.25) })
                            }
                            .buttonStyle(.plain)
                            }
                        }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(12)
                }
                .frame(maxHeight: 340)
                .background(RoundedRectangle(cornerRadius: 10).fill(Tema.incavo(0.25)))
            }
    }

    /// Intestazione di una scheda che si apre e si chiude.
    func apribile(_ titolo: String, _ aperto: Binding<Bool>) -> some View {
        Button { aperto.wrappedValue.toggle() } label: {
            HStack {
                label(titolo)
                Spacer()
                Image(systemName: aperto.wrappedValue ? "chevron.up" : "chevron.down")
                    .font(.system(size: 12, weight: .semibold)).foregroundColor(Tema.ink(0.45))
            }
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }

    func binBottone(_ t: String, _ c: Color, _ action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Text(t).font(.system(size: 12, weight: .semibold)).foregroundColor(c)
                .padding(.horizontal, 9).padding(.vertical, 5)
                .background(RoundedRectangle(cornerRadius: 7).fill(c.opacity(0.12)))
                .fixedSize()
        }
        .buttonStyle(.plain)
        .disabled(model.running || model.ctrlInCorso)
    }

    /// Titoletto di un gruppo di voci in Salute.
    func ctlGruppo(_ t: String) -> some View {
        Text(t).font(Tema.serif(15, relativeTo: .headline))
            .foregroundColor(Tema.ink(0.75)).padding(.top, 6)
    }

    /// Elenco a scomparsa sotto una voce (falso stereo, percorsi lunghi).
    func ctlElenco(_ righe: [String], nota: String?) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            ForEach(righe, id: \.self) { f in
                Text(f).font(.system(size: 12)).foregroundColor(Tema.ink(0.6)).lineLimit(1)
                    .truncationMode(.middle).textSelection(.enabled)
            }
            if let n = nota {
                Text(n).font(.system(size: 12)).foregroundColor(Tema.ink(0.4)).padding(.top, 4)
            }
        }
        .padding(.leading, 42)
    }

    func ctlRiga(_ icon: String, _ c: Color, _ titolo: String, _ valore: String,
                 _ azione: String?, id: String? = nil, desc: String? = nil,
                 azione2: String? = nil, action2: (() -> Void)? = nil,
                 _ action: @escaping () -> Void) -> some View {
        HStack(spacing: 12) {
            ZStack {
                RoundedRectangle(cornerRadius: 8).fill(c.opacity(0.15)).frame(width: 30, height: 30)
                Image(systemName: icon).foregroundColor(c).font(.system(size: 14))
            }
            VStack(alignment: .leading, spacing: 1) {
                Text(titolo).font(.system(size: 14, weight: .medium)).foregroundColor(Tema.ink(1))
                if let d = desc {
                    Text(d).font(.system(size: 12)).foregroundColor(Tema.ink(0.45))
                        .fixedSize(horizontal: false, vertical: true)
                }
            }
            Spacer()
            Text(valore).font(.system(size: 13, weight: .semibold, design: .monospaced))
                .foregroundColor(Tema.ink(0.75))
            // stessi pulsanti del resto dell'app, nella misura compatta
            if let a2 = azione2, let f2 = action2 {
                Button(action: f2) {
                    BottoneGrande(testo: a2, icona: "", colore: colSez, compatto: true).fixedSize()
                }
                .buttonStyle(.plain)
                .modifier(tasto("esito2." + (id ?? titolo), f2))
                .disabled(model.running)
            }
            if let a = azione {
                Button(action: action) {
                    BottoneGrande(testo: a, icona: "", colore: colSez, compatto: true).fixedSize()
                }
                .buttonStyle(.plain)
                .modifier(tasto("esito." + (id ?? titolo), action))
                .disabled(model.running)
            }
            if let id = id {
                // ignora questa voce (si ripristina da "Mostra di nuovo")
                Button { model.ctrlIgnorati.insert(id) } label: {
                    Image(systemName: "eye.slash").font(.system(size: 12)).foregroundColor(Tema.ink(0.35))
                }
                .buttonStyle(.plain)
                .modifier(tasto("ignora." + id, raggio: 8) { model.ctrlIgnorati.insert(id) })
                .help(model.L("ctl.ignora"))
            }
        }
    }

    // MARK: picker cartella
    func pickFolder() {
        let panel = NSOpenPanel()
        panel.canChooseDirectories = true
        panel.canChooseFiles = true          // i brani non restano grigi: se ne scegli uno uso la sua cartella
        panel.allowsMultipleSelection = false
        panel.prompt = model.L("folder.choose").replacingOccurrences(of: "…", with: "")
        panel.message = model.L("folder.pick")
        if panel.runModal() == .OK, let url = panel.url {
            setFolder(url)
        }
    }

    /// Cartella di lavoro. Se arriva un file (scelto o trascinato) uso la sua cartella.
    func setFolder(_ url0: URL) {
        var isDir: ObjCBool = false
        var url = url0
        if FileManager.default.fileExists(atPath: url0.path, isDirectory: &isDir), !isDir.boolValue {
            url = url0.deletingLastPathComponent()
            model.addLog(model.L("folder.fromfile"))
        }
        model.folder = url
        model.spaceWarning = nil
        // (1.2) in Suono l'avviso di spazio compare subito sotto l'opzione della copia
        if model.schermata == .suono && !model.running { model.checkSpace { } }
        model.verifyResult = nil
        model.nonAudio.removeAll()
        model.finished = false
    }

    // MARK: drag & drop di una cartella
    func handleDrop(_ providers: [NSItemProvider]) -> Bool {
        guard !model.running, let provider = providers.first else { return false }
        provider.loadItem(forTypeIdentifier: "public.file-url", options: nil) { item, _ in
            var url: URL? = nil
            if let data = item as? Data {
                url = URL(dataRepresentation: data, relativeTo: nil)
            } else if let u = item as? URL {
                url = u
            }
            guard let u = url else { return }
            // cartella, oppure un brano (uso la sua cartella)
            DispatchQueue.main.async { setFolder(u) }
        }
        return true
    }
}

// bottone morbido riutilizzabile
/// Piccola forma d'onda (il "segnale" del vecchio logo) disegnata a mano,
/// più caratteristica di un'icona di sistema.
struct WaveMark: Shape {
    func path(in r: CGRect) -> Path {
        var p = Path()
        let w = r.width, h = r.height
        let pts: [(CGFloat, CGFloat)] = [
            (0.00, 0.50), (0.14, 0.50), (0.26, 0.14),
            (0.42, 0.90), (0.58, 0.28), (0.72, 0.64),
            (0.86, 0.50), (1.00, 0.50)
        ]
        for (i, pt) in pts.enumerated() {
            let cp = CGPoint(x: r.minX + pt.0 * w, y: r.minY + pt.1 * h)
            if i == 0 { p.move(to: cp) } else { p.addLine(to: cp) }
        }
        return p
    }
}

/// Rende lo scroll più morbido dove il sistema lo supporta (macOS 14+),
/// senza rompere la compatibilità con macOS 13.
struct ScrollFluido: ViewModifier {
    func body(content: Content) -> some View {
        if #available(macOS 14.0, *) {
            content.scrollBounceBehavior(.basedOnSize)
        } else {
            content
        }
    }
}

struct SoftButton: ButtonStyle {
    var color: Color
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.system(size: 13, weight: .semibold))
            .foregroundColor(Color.white)
            .padding(.horizontal, 14).padding(.vertical, 7)
            .background(RoundedRectangle(cornerRadius: 8).fill(color.opacity(configuration.isPressed ? 0.6 : 0.85)))
    }
}

/// Una sezione del resoconto di Salute (voce, quanti file, quali).
struct SezioneResoconto: Identifiable {
    let id: String
    let titolo: String
    let n: Int
    let righe: [String]
}

/// Pulsante grande. Quando è spento (niente cartella, niente da fare, operazione
/// in corso) diventa grigio con testo chiaro: si legge sempre, anche sul fondo scuro.
struct BottoneGrande: View {
    @Environment(\.isEnabled) private var attivo
    let testo: String
    let icona: String
    let colore: Color
    var spento: Bool = false
    /// pulsante della stessa famiglia ma della misura del testo (righe del riepilogo)
    var compatto: Bool = false
    /// (1.2) false = pulsante secondario (Anteprima): solo bordo e testo nel colore
    var pieno: Bool = true

    var body: some View {
        // (1.2) come il pulsante grande di Teca: serif 16, pieno del colore della sezione
        let on = attivo && !spento
        HStack(spacing: 8) {
            if !icona.isEmpty { Image(systemName: icona).font(.system(size: compatto ? 12 : 14, weight: .medium)) }
            Text(testo).font(compatto ? .system(size: 13, weight: .semibold) : Tema.serif(16, relativeTo: .body))
        }
        .foregroundColor(!on ? Tema.ink(0.45) : (pieno ? .white : colore))
        .padding(.vertical, compatto ? 6 : 9).padding(.horizontal, compatto ? 14 : 20)
        .background(
            Capsule()
                .fill(on ? (pieno ? colore : colore.opacity(0.10)) : Tema.ink(0.06))
                .overlay(Capsule().stroke(on ? (pieno ? Color.clear : colore.opacity(0.55)) : Tema.ink(0.10), lineWidth: 1))
                .shadow(color: colore.opacity(on && pieno ? 0.25 : 0), radius: 3, y: 1)
        )
        .contentShape(Capsule())
    }
}

/// (1.2) Riquadro colorato con l'icona della sezione (come in Teca)
struct IconTile: View {
    let icona: String
    let colore: Color
    var lato: CGFloat = 40

    var body: some View {
        RoundedRectangle(cornerRadius: lato * 0.26, style: .continuous)
            .fill(LinearGradient(colors: [colore.opacity(0.85), colore], startPoint: .top, endPoint: .bottom))
            .frame(width: lato, height: lato)
            .overlay(Image(systemName: icona).font(.system(size: lato * 0.45, weight: .medium)).foregroundColor(.white))
            .shadow(color: colore.opacity(0.25), radius: 3, y: 1)
    }
}

/// (1.2) "Come funziona", come il "Come si fa" di Teca: pochi passi numerati,
/// ognuno in meno di un rigo; si apre e si chiude, e all'apertura è sempre chiuso.
struct ComeFunziona: View {
    let chiave: String
    let colore: Color
    let en: Bool
    // (1.2) chiuso ogni volta che si apre l'app o una finestra
    @State private var aperto = false

    init(_ chiave: String, colore: Color, en: Bool, apertoDiBase: Bool = false) {
        self.chiave = chiave
        self.colore = colore
        self.en = en
    }

    var body: some View {
        DisclosureGroup(isExpanded: $aperto) {
            VStack(alignment: .leading, spacing: 6) {
                ForEach(Array(Passi.per(chiave, en: en).enumerated()), id: \.offset) { n, s in
                    HStack(alignment: .firstTextBaseline, spacing: 10) {
                        Text("\(n + 1)")
                            .font(.system(size: 11, weight: .bold))
                            .foregroundColor(.white)
                            .frame(width: 17, height: 17)
                            .background(Circle().fill(colore.opacity(0.85)))
                        Text(s).font(.system(size: 13)).foregroundColor(Tema.sub)
                            .fixedSize(horizontal: false, vertical: true)
                    }
                }
            }
            .padding(.top, 8)
            .frame(maxWidth: .infinity, alignment: .leading)
        } label: {
            Text(en ? "How it works" : "Come funziona")
                .font(.system(size: 13)).foregroundColor(Tema.ink(0.55))
                .contentShape(Rectangle())
                .onTapGesture { withAnimation(.easeInOut(duration: 0.18)) { aperto.toggle() } }
        }
    }
}

/// (1.2) Un elemento che si raggiunge con le frecce e si attiva con Invio.
struct VoceTasto: Equatable {
    let id: String
    let attivo: Bool
    let riquadro: CGRect                     // dove si trova nella pagina
    let azione: () -> Void                   // Invio
    var cambia: ((Int) -> Void)? = nil       // ← (-1) e → (+1), nelle righe delle Opzioni
    nonisolated static func == (a: VoceTasto, b: VoceTasto) -> Bool {
        a.id == b.id && a.attivo == b.attivo && a.riquadro == b.riquadro
    }
}

/// Raccoglie gli elementi della pagina.
struct TastiChiave: PreferenceKey {
    static var defaultValue: [VoceTasto] = []
    static func reduce(value: inout [VoceTasto], nextValue: () -> [VoceTasto]) { value += nextValue() }
}

/// (1.2) Rende un pulsante raggiungibile da tastiera e lo contorna quando è scelto.
/// Va messo prima di .disabled, così sa se il pulsante è spento.
struct Tasto: ViewModifier {
    @Environment(\.isEnabled) private var attivo
    let id: String
    let scelto: Bool
    var raggio: CGFloat = 22
    var contorno = true                      // le righe delle Opzioni hanno la barretta, non il contorno
    var cambia: ((Int) -> Void)? = nil
    let azione: () -> Void

    func body(content: Content) -> some View {
        content
            .overlay(
                RoundedRectangle(cornerRadius: raggio, style: .continuous)
                    .stroke(Tema.ink(scelto && contorno ? 0.9 : 0), lineWidth: 2)
                    .padding(-4)
                    .allowsHitTesting(false)
            )
            .background(GeometryReader { g in
                Color.clear.preference(key: TastiChiave.self, value: [
                    VoceTasto(id: id, attivo: attivo, riquadro: g.frame(in: .named("tasti")).integral,
                              azione: azione, cambia: cambia)
                ])
            })
            .id("tasto." + id)
    }
}

/// (1.2) Da tastiera, nelle Opzioni: barretta del colore della sezione accanto al nome della riga scelta.
struct Barretta: ViewModifier {
    let accesa: Bool
    let colore: Color
    func body(content: Content) -> some View {
        content.overlay(alignment: .leading) {
            Capsule().fill(colore).frame(width: 3, height: 18)
                .offset(x: -10)
                .opacity(accesa ? 1 : 0)
                .allowsHitTesting(false)
        }
    }
}

/// (1.2) Riga delle Opzioni: nome a sinistra (colonna fissa), scelta a destra.
/// Il nome è acceso solo nella riga scelta con le frecce; se non ce n'è una, sono tutti attenuati.
struct RigaOpz<C: View>: View {
    @EnvironmentObject private var model: AppModel
    let titolo: String
    let colore: Color
    let contenuto: C
    @State private var mia: String? = nil      // l'elemento da tastiera che sta in questa riga

    var body: some View {
        let scelta = mia != nil && model.fuocoOpz == mia
        HStack(alignment: .center, spacing: 14) {
            Text(titolo).font(Tema.serif(16, relativeTo: .headline))
                .foregroundColor(Tema.ink(scelta ? 1 : 0.55))
                .frame(width: 160, alignment: .leading)
                .modifier(Barretta(accesa: scelta, colore: colore))
            contenuto
            Spacer(minLength: 0)
        }
        .onPreferenceChange(TastiChiave.self) { v in mia = v.first?.id }
    }
}

/// (1.2) Scelta tra poche voci, come il selettore del disco di Teca:
/// la voce scelta è piena del colore della sezione.
struct Segmenti<T: Hashable>: View {
    let voci: [(T, String)]
    @Binding var scelta: T
    let colore: Color
    var cambiato: () -> Void = {}
    // (1.2) tastiera nelle Opzioni
    @EnvironmentObject private var model: AppModel
    @State private var idTasto = UUID().uuidString

    /// Voce accanto; con giro, dopo l'ultima si torna alla prima.
    private func sposta(_ di: Int, giro: Bool = false) {
        guard let i = voci.firstIndex(where: { $0.0 == scelta }) else { return }
        let j = giro ? (i + di) % voci.count : min(max(i + di, 0), voci.count - 1)
        if j != i { scelta = voci[j].0; cambiato() }
    }

    var body: some View {
        HStack(spacing: 2) {
            ForEach(Array(voci.enumerated()), id: \.offset) { _, v in
                let on = v.0 == scelta
                Button { scelta = v.0; cambiato() } label: {
                    Text(v.1)
                        .font(.system(size: 13, weight: on ? .semibold : .regular))
                        .lineLimit(1)
                        .padding(.horizontal, 12).padding(.vertical, 5)
                        .foregroundColor(on ? .white : Tema.ink(0.85))
                        .background(RoundedRectangle(cornerRadius: 6).fill(on ? colore : Color.clear))
                        .contentShape(Rectangle())
                }
                .buttonStyle(.plain)
            }
        }
        .padding(2)
        .background(RoundedRectangle(cornerRadius: 8).fill(Tema.bg))
        .overlay(RoundedRectangle(cornerRadius: 8).stroke(Tema.linea, lineWidth: 1))
        .fixedSize()
        .modifier(Tasto(id: idTasto, scelto: model.fuocoOpz == idTasto, contorno: false,
                        cambia: { sposta($0) }, azione: { sposta(1, giro: true) }))
    }
}

/// (1.2) Altezza del contenuto delle Opzioni: la finestra è alta quanto serve
struct AltezzaChiave: PreferenceKey {
    static var defaultValue: CGFloat = 0
    static func reduce(value: inout CGFloat, nextValue: () -> CGFloat) { value = max(value, nextValue()) }
}

/// Colori dell'app, scuri o chiari.
/// Il tema chiaro non è il negativo di quello scuro: fondi avorio caldi, testo prugna
/// quasi nero, e gli stessi colori (salvia, albicocca, pervinca, rosa antico) più
/// profondi, perché i pastello su fondo chiaro non si leggerebbero.
enum Tema {
    static var chiaro: Bool = UserDefaults.standard.bool(forKey: "tema.chiaro")
    /// (1.2) proporzione dei caratteri rispetto alla finestra, come in Teca
    /// (la imposta la vista principale quando la finestra cambia misura)
    static var k: CGFloat = 1          // testo dell'app: grandezze fisse, come in Teca
    static var kHome: CGFloat = 1      // (1.2) riquadri della home: seguono la finestra (0,85–1,1)

    /// (1.2) Il carattere dei titoli, come in Teca: Baskerville (c'è su ogni Mac);
    /// se mancasse, il serif di sistema. Il resto del testo resta quello di sistema.
    static func serif(_ size: CGFloat, relativeTo style: Font.TextStyle = .body) -> Font {
        let s = size * k
        return NSFont(name: "Baskerville", size: s) != nil
            ? .custom("Baskerville", size: s, relativeTo: style)
            : .system(size: s, design: .serif)
    }

    private static func c(_ hex: UInt32) -> Color {
        Color(red: Double((hex >> 16) & 0xFF) / 255, green: Double((hex >> 8) & 0xFF) / 255,
              blue: Double(hex & 0xFF) / 255)
    }

    // (1.2) fondi, riquadri e bordi presi dal logo: di giorno il lino dello sfondo,
    // di sera la grafite calda delle setole (non i marroni di Teca)
    static var bg: Color       { chiaro ? c(0xE7E0D6) : c(0x262321) }
    static var bg2: Color      { chiaro ? c(0xE7E0D6) : c(0x262321) }
    static var card: Color     { chiaro ? c(0xF6F2EC) : c(0x312D2A) }
    static var cardTop: Color  { chiaro ? c(0xF6F2EC) : c(0x312D2A) }
    static var linea: Color    { chiaro ? c(0xD2C7B8) : c(0x46403B) }
    static var barra: Color    { chiaro ? c(0xDCD3C6) : c(0x1E1B19) }   // barra in basso
    static var sub: Color      { chiaro ? c(0x6C6056) : c(0xABA196) }   // testo secondario
    // (1.2) colore di ogni sezione, ripreso nei suoi pulsanti, numeri e scelte (come in Teca)
    static var sSuono: Color   { chiaro ? c(0x8A5A30) : c(0xA8743F) }   // tabacco
    static var sOrdine: Color  { chiaro ? c(0x36446E) : c(0x5E6CA3) }   // blu notte
    static var sSalute: Color  { chiaro ? c(0xB0502E) : c(0xC8643A) }   // arancio
    static var sAvvio: Color   { chiaro ? c(0x2F5A55) : c(0x4F8079) }   // petrolio
    // (1.2) gli stessi colori quando sono testo o contorno su un riquadro: sul tema scuro
    // più chiari, altrimenti non si leggono (contrasto almeno 4,5)
    static var tSuono: Color   { chiaro ? sSuono : c(0xD1A06C) }
    static var tOrdine: Color  { chiaro ? sOrdine : c(0x9AA6D6) }
    static var tSalute: Color  { chiaro ? sSalute : c(0xE58F69) }
    static var tAvvio: Color   { chiaro ? sAvvio : c(0x86B5AE) }
    static var accent: Color   { chiaro ? c(0x946639) : c(0xCFA679) }   // legno (caramello)
    static var accent2: Color  { chiaro ? c(0xB85C3C) : c(0xE0906F) }   // terracotta (attenzione)
    static var blu: Color      { chiaro ? c(0x5866B0) : c(0x9FA7DC) }   // pervinca
    static var bluSoft: Color  { chiaro ? c(0x7C87C6) : c(0x7A82BE) }
    static var rosso: Color    { chiaro ? c(0xB4536A) : c(0xDC7F8A) }   // rosa antico
    static var verde: Color    { chiaro ? c(0x3F7D74) : c(0x5E9E95) }   // (1.2) verde acqua: Avvio veloce nella home
    static var rossoTenue: Color { chiaro ? c(0xA6485E) : c(0xE6A0A8) }
    /// testo e icone sopra un pulsante pieno di colore
    static var suAccento: Color { chiaro ? c(0xFDFAF5) : c(0x1C1510) }

    /// Inchiostro: bianco sul tema scuro, prugna quasi nero sul chiaro.
    /// Sul chiaro i testi secondari (opacità medie) sono un po' più pieni,
    /// così restano leggibili quanto sul fondo scuro.
    static func ink(_ a: Double) -> Color {
        if !chiaro { return c(0xEEE9E3).opacity(a) }
        let alfa = a >= 0.3 ? min(1, a + 0.15) : a
        return c(0x2B231D).opacity(alfa)
    }

    /// Fondo "incavato" (riquadri del log): più scuro sul tema scuro, appena velato sul chiaro.
    static func incavo(_ a: Double) -> Color {
        chiaro ? c(0x2A211B).opacity(a * 0.18) : Color.black.opacity(a)
    }
}
