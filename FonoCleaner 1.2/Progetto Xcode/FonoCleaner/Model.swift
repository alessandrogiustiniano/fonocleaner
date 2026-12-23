import Foundation
import SwiftUI
import AppKit
import Combine

/// Stato globale dell'app, osservabile dalla GUI.
@MainActor
final class AppModel: ObservableObject {
    // --- lingua interfaccia (IT/EN, cambio in tempo reale) ---
    enum Lang: String { case it, en }
    @Published var lang: Lang = .it
    /// Tema chiaro o scuro (ricordato tra un avvio e l'altro).
    @Published var temaChiaro: Bool = Tema.chiaro {
        didSet {
            Tema.chiaro = temaChiaro
            UserDefaults.standard.set(temaChiaro, forKey: "tema.chiaro")
        }
    }
    /// Traduzione: L("chiave") restituisce la stringa nella lingua attiva.
    func L(_ key: String) -> String {
        let d = Strings.table[key]
        return (lang == .en ? d?.en : d?.it) ?? d?.it ?? key
    }

    /// (1.2) Testo breve nelle due lingue, per i messaggi del registro.
    func T(_ it: String, _ en: String) -> String { lang == .en ? en : it }

    // (1.2) Messaggi di errore dei motori nella lingua dell'app. I motori scrivono
    // un codice (PIENO_NORM, PIENO_16, INCOMPLETO) o un testo italiano fisso.
    func testoErrore(_ riga: String) -> String {
        String(format: L("log.error"), traduciMotore(String(riga.dropFirst(4))))
    }

    func traduciMotore(_ m: String) -> String {
        let p = m.split(separator: " ", maxSplits: 3).map(String.init)
        func n(_ i: Int) -> Int { i < p.count ? (Int(p[i]) ?? 0) : 0 }
        switch p.first ?? "" {
        case "PIENO_NORM": return String(format: L("err.pieno.norm"), n(1), n(2))
        case "PIENO_16":   return L("err.pieno.16")
        case "INCOMPLETO": return String(format: L("err.incompleto"), n(1), n(2), p.count > 3 ? p[3] : "")
        default: break
        }
        guard lang == .en else { return m }
        if let e = AppModel.erroriEN[m] { return e }
        for (it, en) in AppModel.prefissiEN where m.hasPrefix(it) {
            return en + String(m.dropFirst(it.count))
        }
        if m.hasSuffix(" non trovato") { return String(m.dropLast(12)) + " not found" }
        return m
    }

    static let erroriEN: [String: String] = [
        "nessuna cartella": "no folder",
        "cartella non trovata": "folder not found",
        "impossibile entrare nella cartella": "can't open the folder",
        "non esiste": "doesn't exist",
        "elenco non trovato": "list not found",
        "percorso non valido": "invalid path",
        "mutagen non disponibile": "mutagen not available",
        "Manca il modulo mutagen (verrà installato dall'app).": "The mutagen module is missing (the app will install it).",
        "Niente da cambiare: scegli un formato, una frequenza o una profondità.":
            "Nothing to change: choose a format, a sample rate or a bit depth.",
        "Serve una connessione a internet per installare i componenti.":
            "An internet connection is needed to install the components.",
        "Homebrew non installato: serve la password di un utente amministratore del Mac. Riapri l'app e inseriscila quando viene chiesta.":
            "Homebrew not installed: the password of a Mac administrator is needed. Reopen the app and enter it when asked.",
    ]
    static let prefissiEN: [(String, String)] = [
        ("Non installati:", "Not installed:"),
    ]

    // --- navigazione nuova struttura (home + pannelli) ---
    enum Schermata { case home, suono, ordine, salute, avvioVeloce }
    @Published var schermata: Schermata = .home

    // quale operazione ha prodotto il log attuale: così il progresso/log appare
    // subito sotto il blocco appena usato, non in fondo alla pagina.
    enum OpAttiva { case nessuna, ricampiona, normalizza, pulizia, rinomina, tag, doppioni, rotti, avvio, controllo, salute }
    @Published var opAttiva: OpAttiva = .nessuna

    // blocco selezionato nella home (frecce ↑/↓ da tastiera)
    @Published var homeSel: Int = 0

    // --- scheda attiva (compat. interna, non più mostrata come tab bar) ---
    enum Tab { case normalizza, ricampiona, rinomina, pulizia }
    @Published var tab: Tab = .pulizia   // primo passo del flusso consigliato

    // --- PRESET ---
    @Published var presets: [Preset] = []
    @Published var presetAttivoID: UUID? = nil
    @Published var presetModificato: Bool = false
    let presetStore = PresetStore()

    // --- SALUTE: parametri e risultati ---
    @Published var salDoppioni: Bool = true
    @Published var salRotti: Bool = true
    @Published var salRottiCancella: Bool = false
    @Published var coppieDoppioni: [(a: String, b: String, sim: Int)] = []
    @Published var rottiTrovati: [String] = []

    // --- Avvio veloce: riepilogo, conferma ed esecuzione ---
    @Published var avvioAnteprima: Bool = false   // finestra di conferma aperta
    @Published var avvioCalcolo: Bool = false     // sto preparando il riepilogo
    @Published var avvioSuCopia: Bool = true      // lavora su una copia (consigliato)
    @Published var avvioInCorso: Bool = false     // la sequenza sta girando
    @Published var avvioAnnullato: Bool = false   // l'utente ha premuto Interrompi
    @Published var avvioFileAudio: Int = 0
    @Published var avvioFileServizio: Int = 0
    @Published var avvioRinomine: Int = 0
    @Published var avvioByte: Int64 = 0           // peso della cartella (per la copia)
    @Published var avvioLiberi: Int64 = 0         // spazio libero sul disco
    var avvioSpazioOK: Bool { avvioLiberi == 0 || avvioByte < avvioLiberi }
    let previewRunner = ScriptRunner()

    // --- pulizia ---
    @Published var pulDotUnderscore = true     // file ._*
    @Published var pulDsStore = true           // file .DS_Store
    @Published var pulNonAudio = false         // tutto ciò che non è audio
    @Published var pulCustom = false           // estensioni personalizzate
    @Published var pulExt: String = ""         // es. "mp3 txt jpg"
    @Published var pulCancella = false         // false = quarantena, true = cancella
    @Published var pulBloccate: [String] = []  // estensioni audio bloccate (avviso)

    // --- rinomina: operazioni della catena (spuntabili) ---
    @Published var renSpeciali   = true
    @Published var renBackslash  = true
    @Published var renUnderscore = true
    @Published var renMarcatori  = false   // personale: off di default, spuntabile
    @Published var renVirgola    = false   // personale: off di default, spuntabile
    @Published var renSpazi      = true
    @Published var renCapCartelle = false  // personale: off di default, spuntabile
    @Published var renCapFile     = false  // personale: off di default, spuntabile
    // report / strumenti singoli selezionati (lista di chiavi op)

    // --- tag (Ordine › Tag): pulizia e maiuscole dei metadati ---
    @Published var tagPulisci   = false   // tiene solo i tag standard
    @Published var tagMaiuscole = false   // Title Case su titolo, artista, album
    @Published var tagExtra     = true    // tiene anche BPM, tonalità, etichetta, catalogo, ISRC
    @Published var tagDJ        = true    // tiene i dati dei programmi DJ (cue Serato, Traktor)

    // --- ambiente ---
    @Published var ffmpegPath: String = ""
    @Published var ffprobePath: String = ""
    @Published var soxPath: String = ""
    @Published var pyPath: String = ""
    @Published var envReady: Bool = false          // ffmpeg pronto (normalizza)
    @Published var resampleReady: Bool = false     // sox + mutagen pronti (ricampiona)
    @Published var bootstrapRunning: Bool = false
    @Published var bootstrapStatus: String = ""

    // --- cartella scelta ---
    @Published var folder: URL? = nil {
        didSet { if folder != oldValue { ctrl = nil; esito = nil } }   // risultati del Controllo non più validi
    }

    // --- parametri Converti (ex Ricampiona) ---
    @Published var convFormato: String = "same"    // same | flac | aiff | wav | alac
    @Published var convBits: Int = 0               // 0 = uguale, 24, 16
    @Published var convFlacLivello: Int = 5        // compressione FLAC 0…8 (5 = equilibrio)
    @Published var flacLivello: Int = 8            // (1.2) FLAC di Normalizza e Salute: 8 = più piccoli, 5 = più veloce
    @Published var resampleTarget: Int = 48000     // 0 = uguale, 48000, 44100
    @Published var resampleInplace: Bool = false
    @Published var resampleJobs: Double = 3         // consigliato 3 (I/O pesante)

    // --- parametri (con valori di default collaudati) ---
    @Published var targetLUFS: Double = -16.0     // consigliato -16
    @Published var ceiling: Double = -1.0         // consigliato -1.0 dBTP
    @Published var lrEnabled: Bool = false        // correzione L/R: spenta di default
    @Published var lrThreshold: Double = 1.5      // consigliato 1.5 dB
    // processi paralleli: default calcolato dai core del Mac (vedi init)
    @Published var jobs: Double = 6
    @Published var ctlJobs: Double = 4               // Salute › file rotti: file ascoltati insieme
    @Published var ctlMemoria: Bool = true           // (1.1) Salute: non riascoltare i file già controllati e non cambiati
    // estensioni audio: costante interna (usata da verify / non-audio), non più in GUI
    let formati: String = "wav aif aiff flac m4a"
    @Published var inplace: Bool = false          // true = sovrascrivi originali (NO -NORM)
    @Published var normSaltaGia: Bool = true      // salta i brani già normalizzati (marcatore)

    // numero di core "attivi" del Mac, per consigliare i processi paralleli
    let coreCount: Int = ProcessInfo.processInfo.activeProcessorCount
    /// (1.2) processi consigliati: circa metà dei core, tra 2 e 8
    var jobsConsigliati: Int { max(2, min(8, coreCount / 2)) }
    /// (1.2) proporzione dei caratteri rispetto alla finestra (come in Teca)
    // (1.2) come in Teca: solo i riquadri della home seguono la finestra (Tema.kHome)
    /// (1.2) tastiera nelle sezioni: elemento evidenziato, ed elenco di quelli raggiungibili
    @Published var fuoco: String? = nil
    var vociTasti: [VoceTasto] = []
    /// lo stesso per la finestra delle Opzioni ("primo" = il primo che c'è)
    @Published var fuocoOpz: String? = nil
    var vociOpz: [VoceTasto] = []
    @Published var scala: Double = 1 { didSet { Tema.kHome = CGFloat(scala) } }
    var homeCols = 2                 // (1.2) riquadri per riga nella home (due, come chiesto), per le frecce

    init() {
        // default sensato: ~metà dei core (la normalizzazione è I/O + CPU),
        // tra 2 e 8. Su disco esterno l'utente può abbassarlo.
        let consigliato = max(2, min(8, coreCount / 2))
        jobs = Double(consigliato)
        resampleJobs = Double(max(2, min(6, coreCount / 2)))
        ctlJobs = Double(consigliato)
    }

    // --- stato elaborazione ---
    @Published var running: Bool = false
    @Published var isDryRun: Bool = false
    @Published var progress: Double = 0      // 0..1
    @Published var doneCount: Int = 0
    @Published var totalCount: Int = 0
    @Published var log: [String] = []
    @Published var fails: [String] = []
    @Published var finished: Bool = false
    @Published var doneOK: Int = 0
    @Published var doneFAIL: Int = 0

    // --- conteggi live per categoria ---
    @Published var cAlzati: Int = 0
    @Published var cAbbassati: Int = 0
    @Published var cCopiati: Int = 0
    @Published var cLr: Int = 0
    @Published var cSaltati: Int = 0
    @Published var cGia: Int = 0                  // già normalizzati (marcatore)

    // --- stima tempo ---
    @Published var etaText: String = ""
    private var startTime: Date? = nil
    private var stima = StimaTempo()
    // (1.2) tempo rimanente della fase in corso del controllo di Salute
    var ctrlStima = StimaTempo()
    var ctrlStimaFase = ""

    // --- pausa / stop (via file-segnale nella cartella di controllo) ---
    @Published var paused: Bool = false
    private var controlDir: URL? = nil

    // --- verifica / spazio ---
    @Published var spaceWarning: String? = nil
    @Published var nonAudio: [String] = []
    @Published var verifyResult: String? = nil

    // --- Controllo libreria (stile CleanMyMac) ---
    @Published var ctrl: ControlloDati? = nil       // ultimo risultato
    @Published var ctrlInCorso: Bool = false
    @Published var ctrlFase: String = ""
    @Published var ctrlProgress: Double = 0
    /// spazio della barra del Controllo per ogni fase (vedi calcolaFasi)
    var ctrlFasi: [String: (Double, Double)] = [:]
    @Published var ctrlLoudness: Bool = false      // controlli lenti, a scelta
    @Published var ctrlRotti: Bool = false
    @Published var ctrlDoppioni: Bool = false
    @Published var ctrlMono: Bool = false          // falso stereo (canali identici)
    @Published var ctrlF24: Bool = false           // (1.2) falso 24 bit (audio a 16 bit)
    @Published var saluteTitolo: String = ""       // (1.2) operazione di Salute in corso
    @Published var saluteDaRiparazioni = false     // (1.2) l'avanzamento va sotto Riparazioni invece che sotto i risultati
    @Published var traktorTrovati: Int? = nil      // Riparazioni: WAV con dati Traktor (nil = non cercati)
    @Published var traktorInCorso: Bool = false
    @Published var ripInCorso: Bool = false            // Riparazioni: ripara file rotti in corso
    @Published var ripEsito: String? = nil             // ultimo esito della riparazione
    // voci veloci del Controllo: di base accese, si possono spegnere (salvate nel preset)
    @Published var ctlServizio: Bool = false
    @Published var ctlDaw: Bool = false
    @Published var ctlVuote: Bool = true
    @Published var ctlNonAudio: Bool = false
    @Published var ctlNomi: Bool = false
    @Published var ctlLunghi: Bool = true
    @Published var ctlDaNorm: Bool = false
    @Published var ctlLossy: Bool = true
    @Published var ctlTagManc: Bool = true         // (1.2) file senza titolo, artista o album
    var ctrlAnnullato: Bool = false
    /// Voci del Controllo che l'utente ha scelto di ignorare (restano tra un avvio e l'altro).
    @Published var ctrlIgnorati: Set<String> = Set(UserDefaults.standard.stringArray(forKey: "ctl.ignorati") ?? []) {
        didSet { UserDefaults.standard.set(Array(ctrlIgnorati).sorted(), forKey: "ctl.ignorati") }
    }
    let controlloRunner = ScriptRunner()

    private let bootRunner = ScriptRunner()
    private let engineRunner = ScriptRunner()
    private let toolRunner = ScriptRunner()
    let healthRunner = ScriptRunner()
    /// Operazioni di Salute (Togli, Elimina, Correggi, Riparazioni…)
    let saluteRunner = ScriptRunner()
    @Published var cRiparati: Int = 0
    @Published var cQuar: Int = 0

    /// (1.2) dove sono finiti i brani dell'ultima operazione di Suono o dell'Avvio veloce
    struct Esito { let url: URL; let testo: String; let schermata: Schermata }
    @Published var esito: Esito? = nil

    /// Solo se la cartella è stata creata davvero.
    func segnaEsito(_ url: URL?, _ testo: String, _ dove: Schermata) {
        guard let u = url, FileManager.default.fileExists(atPath: u.path) else { esito = nil; return }
        esito = Esito(url: u, testo: testo, schermata: dove)
    }
    /// L'esito vale solo nella scheda da cui è partito il lavoro
    var esitoQui: Esito? { esito?.schermata == schermata ? esito : nil }

    var outputFolderURL: URL? {
        guard let f = folder else { return nil }
        return URL(fileURLWithPath: f.path + "-NORM")
    }

    func addLog(_ s: String) {
        log.append(s)
        if log.count > 5000 { log.removeFirst(log.count - 5000) }
    }

    // MARK: - Bootstrap ambiente (Homebrew + ffmpeg)
    func checkEnvironment() {
        guard let script = ScriptRunner.bundledScript("bootstrap") else {
            bootstrapStatus = T("Script bootstrap non trovato nel bundle.", "Bootstrap script not found in the bundle.")
            return
        }
        bootstrapRunning = true
        bootstrapStatus = T("Verifica in corso…", "Checking…")
        bootRunner.run(script: script, args: [], onLine: { [weak self] line in
            guard let self else { return }
            if line.hasPrefix("STATUS ") {
                self.bootstrapStatus = String(line.dropFirst(7))
            } else if line.hasPrefix("FFMPEG ") {
                self.ffmpegPath = String(line.dropFirst(7))
            } else if line.hasPrefix("FFPROBE ") {
                self.ffprobePath = String(line.dropFirst(8))
            } else if line.hasPrefix("SOX ") {
                self.soxPath = String(line.dropFirst(4))
            } else if line.hasPrefix("PY ") {
                self.pyPath = String(line.dropFirst(3))
            } else if line == "NEED_NET" {
                self.bootstrapStatus = self.traduciMotore("Serve una connessione a internet per installare i componenti.")
            } else if line == "OK" {
                self.envReady = !self.ffmpegPath.isEmpty && !self.ffprobePath.isEmpty
                self.resampleReady = !self.soxPath.isEmpty && !self.pyPath.isEmpty
                self.bootstrapStatus = self.T("Pronto.", "Ready.")
            } else if line.hasPrefix("ERR ") {
                self.bootstrapStatus = self.traduciMotore(String(line.dropFirst(4)))
            }
        }, onEnd: { [weak self] _ in
            self?.bootstrapRunning = false
        })
    }

    // MARK: - Controllo spazio prima di partire
    func checkSpace(completion: @escaping () -> Void) {
        guard let f = folder, let script = ScriptRunner.bundledScript("tools") else { completion(); return }
        spaceWarning = nil
        var availKB: Double = 0
        var srcKB: Double = 0
        toolRunner.run(script: script, args: ["space", f.path], onLine: { line in
            if line.hasPrefix("AVAIL_KB ") { availKB = Double(line.dropFirst(9)) ?? 0 }
            if line.hasPrefix("SRC_KB ")  { srcKB  = Double(line.dropFirst(7)) ?? 0 }
        }, onEnd: { [weak self] _ in
            guard let self else { return }
            // serve spazio almeno pari alla sorgente: vale solo quando si crea una
            // copia (-NORM o cartella di Converti). L'avviso compare sotto quell'opzione.
            if availKB > 0 && availKB < srcKB {
                self.spaceWarning = String(format: self.L("spazio.copia.no"),
                                           AppModel.peso(Int64(srcKB * 1024)), AppModel.peso(Int64(availKB * 1024)))
            }
            completion()
        })
    }

    // MARK: - Normalizzazione (o dry-run)
    func start(dryRun: Bool) {
        guard let f = folder, let script = ScriptRunner.bundledScript("engine") else { return }
        guard envReady, !ffmpegPath.isEmpty else {
            addLog(T("Ambiente non pronto: verifica ffmpeg.", "Environment not ready: check ffmpeg."))
            return
        }
        running = true
        isDryRun = dryRun
        finished = false
        paused = false
        progress = 0; doneCount = 0; totalCount = 0
        cAlzati = 0; cAbbassati = 0; cCopiati = 0; cLr = 0; cSaltati = 0; cGia = 0
        doneOK = 0; doneFAIL = 0
        etaText = ""
        startTime = Date()
        stima = StimaTempo()
        if !avvioInCorso { log.removeAll(); fails.removeAll() }
        opAttiva = .normalizza
        esito = nil
        addLog(dryRun ? T("— Anteprima (dry-run) —", "— Preview (dry run) —") : T("— Normalizzazione —", "— Normalize —"))

        // cartella di controllo per pausa/stop (pulita a ogni avvio)
        let ctrl = FileManager.default.temporaryDirectory
            .appendingPathComponent("fonocleaner_ctrl_\(UUID().uuidString)")
        try? FileManager.default.createDirectory(at: ctrl, withIntermediateDirectories: true)
        controlDir = ctrl

        var args = ["--dir", f.path,
                    "--target", String(format: "%.1f", targetLUFS),
                    "--ceiling", String(format: "%.1f", ceiling),
                    "--lr-mode", lrEnabled ? "correggi" : "off",
                    "--lr-soglia", String(format: "%.1f", lrThreshold),
                    "--jobs", String(Int(jobs)),
                    "--formati", formati,
                    "--control", ctrl.path,
                    "--inplace", inplace ? "1" : "0",
                    "--salta-gia", normSaltaGia ? "1" : "0",
                    "--flac", String(flacLivello),
                    "--ffmpeg", ffmpegPath,
                    "--ffprobe", ffprobePath]
        // python con mutagen: il motore lo usa per ricopiare tag e copertine
        if !pyPath.isEmpty { args += ["--python", pyPath] }
        if dryRun { args.append("--dry-run") }

        engineRunner.run(script: script, args: args, onLine: { [weak self] line in
            guard let self else { return }
            if line.hasPrefix("TOTAL ") {
                self.totalCount = Int(line.dropFirst(6)) ?? 0
                self.stima.parti()
            } else if line.hasPrefix("GIA ") {
                if let n = Int(line.dropFirst(4)), n > 0 {
                    self.addLog(String(format: self.L("log.gia"), n, String(format: "%.1f", self.targetLUFS)))
                }
            } else if line.hasPrefix("PROGRESS ") {
                // "PROGRESS <fatti> <totali> <categoria>"
                let parts = line.dropFirst(9).split(separator: " ")
                if parts.count >= 2, let n = Int(parts[0]), let t = Int(parts[1]), t > 0 {
                    self.doneCount = n
                    self.progress = Double(n)/Double(t)
                    // contatore live per categoria
                    if parts.count >= 3 {
                        switch parts[2] {
                        case "alzato":    self.cAlzati += 1
                        case "abbassato": self.cAbbassati += 1
                        case "copiato":   self.cCopiati += 1
                        case "lr":        self.cLr += 1
                        case "saltato":   self.cSaltati += 1
                        case "gia":       self.cGia += 1
                        default: break
                        }
                    }
                    // stima del tempo rimanente sul ritmo dei file elaborati davvero
                    self.stima.passo(fatti: n, totali: t, categoria: parts.count >= 3 ? String(parts[2]) : nil)
                    self.etaText = self.etaOra()
                }
            } else if line.hasPrefix("DRY ") {
                self.addLog(String(line.dropFirst(4)))
            } else if line.hasPrefix("FAIL ") {
                let msg = String(line.dropFirst(5))
                self.fails.append(msg)
                self.addLog("FAIL: " + msg)
            } else if line.hasPrefix("SUMMARY ") {
                // "SUMMARY alzati=.. abbassati=.. copiati=.. lr=.. saltati=.."
                for tok in line.dropFirst(8).split(separator: " ") {
                    let kv = tok.split(separator: "=")
                    guard kv.count == 2, let v = Int(kv[1]) else { continue }
                    switch kv[0] {
                    case "alzati":    self.cAlzati = v
                    case "abbassati": self.cAbbassati = v
                    case "copiati":   self.cCopiati = v
                    case "lr":        self.cLr = v
                    case "saltati":   self.cSaltati = v
                    case "gia":       self.cGia = v
                    default: break
                    }
                }
            } else if line.hasPrefix("DONE") {
                // "DONE <ok> <fail>" — conteggi finali affidabili
                let parts = line.split(separator: " ")
                if parts.count >= 3, let fc = Int(parts[2]) {
                    self.doneOK = Int(parts[1]) ?? 0
                    self.doneFAIL = fc
                }
            } else if line.hasPrefix("PULITI ") {
                self.addLog(String(format: self.L("log.puliti"), Int(line.dropFirst(7)) ?? 0))
            } else if line.hasPrefix("ERR ") {
                self.addLog(self.testoErrore(line))
            }
            // righe OK/SKIP del run reale: ignorate (sarebbero migliaia nel log)
        }, onEnd: { [weak self] _ in
            guard let self else { return }
            self.running = false
            self.paused = false
            self.finished = true
            self.progress = 1
            self.etaText = ""
            // pulizia cartella di controllo
            if let c = self.controlDir { try? FileManager.default.removeItem(at: c) }
            self.controlDir = nil
            if dryRun {
                self.addLog(self.T("Anteprima completata.", "Preview complete."))
            } else {
                if !self.inplace { self.segnaEsito(URL(fileURLWithPath: f.path + "-NORM"), "folder.openNorm", .suono) }
                let dove = self.inplace ? self.T("originali sovrascritti in \(f.lastPathComponent)", "originals overwritten in \(f.lastPathComponent)")
                                        : self.T("Output in \(f.lastPathComponent)-NORM", "Output in \(f.lastPathComponent)-NORM")
                self.addLog(self.T("Completato. \(self.doneOK) elaborati, \(self.doneFAIL) falliti. \(dove)",
                                   "Done. \(self.doneOK) processed, \(self.doneFAIL) failed. \(dove)"))
                var dett: [String] = []
                if self.cAlzati > 0    { dett.append(self.T("\(self.cAlzati) alzati", "\(self.cAlzati) raised")) }
                if self.cAbbassati > 0 { dett.append(self.T("\(self.cAbbassati) abbassati", "\(self.cAbbassati) lowered")) }
                if self.cCopiati > 0   { dett.append(self.T("\(self.cCopiati) invariati", "\(self.cCopiati) unchanged")) }
                if self.cLr > 0        { dett.append(self.T("\(self.cLr) solo L/R", "\(self.cLr) L/R only")) }
                if self.cSaltati > 0   { dett.append(self.T("\(self.cSaltati) saltati (già fatti)", "\(self.cSaltati) skipped (already done)")) }
                if self.cGia > 0       { dett.append("\(self.cGia) \(self.L("cnt.gia"))") }
                if !dett.isEmpty { self.addLog(self.T("Dettaglio: ", "Details: ") + dett.joined(separator: ", ")) }
            }
        })
    }

    // MARK: - Converti (formato / frequenza / bit) — assorbe il vecchio Ricampiona
    /// Suffisso della cartella di uscita, uguale a quello del motore (convert.py).
    var convSuffisso: String {
        var parti: [String] = []
        switch convFormato {
        case "flac": parti.append("FLAC")
        case "aiff": parti.append("AIFF")
        case "wav":  parti.append("WAV")
        case "alac": parti.append("ALAC")
        default: break
        }
        if resampleTarget == 48000 { parti.append("48k") }
        if resampleTarget == 44100 { parti.append("441k") }
        if convBits > 0 { parti.append("\(convBits)bit") }
        return parti.joined(separator: "-")
    }

    /// true se le impostazioni di Converti chiedono almeno un cambiamento.
    var convHaQualcosa: Bool { !convSuffisso.isEmpty }

    func startResample(dryRun: Bool) {
        guard let f = folder,
              let script = ScriptRunner.bundledResource("convert", ext: "py") else {
            addLog(T("Script Converti non trovato.", "Convert script not found."))
            return
        }
        guard resampleReady, envReady, !soxPath.isEmpty, !pyPath.isEmpty else {
            addLog(T("Ambiente non pronto: servono ffmpeg, sox e mutagen.", "Environment not ready: ffmpeg, sox and mutagen are needed."))
            return
        }
        // niente da cambiare: non parto (l'Avvio veloce passa alla fase dopo)
        guard convHaQualcosa else {
            addLog(L("cv.niente"))
            return
        }
        running = true
        isDryRun = dryRun
        finished = false
        paused = false
        progress = 0; doneCount = 0; totalCount = 0
        cAlzati = 0; cAbbassati = 0; cCopiati = 0; cLr = 0; cSaltati = 0; cGia = 0
        doneOK = 0; doneFAIL = 0
        etaText = ""
        startTime = Date()
        stima = StimaTempo()
        if !avvioInCorso { log.removeAll(); fails.removeAll() }
        opAttiva = .ricampiona
        esito = nil
        addLog(dryRun ? "— \(L("cv.anteprima")) —" : "— \(L("rs.resample")) → \(convSuffisso) —")

        let ctrl = FileManager.default.temporaryDirectory
            .appendingPathComponent("fonocleaner_ctrl_\(UUID().uuidString)")
        try? FileManager.default.createDirectory(at: ctrl, withIntermediateDirectories: true)
        controlDir = ctrl

        var args = [script,
                    "--dir", f.path,
                    "--format", convFormato,
                    "--rate", String(resampleTarget),
                    "--bits", String(convBits),
                    "--inplace", resampleInplace ? "1" : "0",
                    // cambiando formato la cartella di uscita deve essere completa;
                    // se cambia solo la frequenza scrivo solo i file convertiti (come prima)
                    "--copy-unchanged", convFormato == "same" ? "0" : "1",
                    "--flac-level", String(convFlacLivello),
                    "--jobs", String(Int(resampleJobs)),
                    "--control", ctrl.path,
                    "--sox", soxPath,
                    "--ffmpeg", ffmpegPath]
        if dryRun { args.append("--dry-run") }

        engineRunner.runCommand(executable: pyPath, args: args, onLine: { [weak self] line in
            guard let self else { return }
            if line.hasPrefix("TOTAL ") {
                self.totalCount = Int(line.dropFirst(6)) ?? 0
                self.stima.parti()
            } else if line.hasPrefix("PROGRESS ") {
                let parts = line.dropFirst(9).split(separator: " ")
                if parts.count >= 2, let n = Int(parts[0]), let t = Int(parts[1]), t > 0 {
                    self.doneCount = n
                    self.progress = Double(n)/Double(t)
                    if parts.count >= 3 {
                        switch parts[2] {
                        case "convertito": self.cAlzati += 1   // contatore principale
                        case "copiato":    self.cCopiati += 1
                        case "saltato":    self.cSaltati += 1
                        default: break
                        }
                    }
                    // stima del tempo rimanente sul ritmo dei file elaborati davvero
                    self.stima.passo(fatti: n, totali: t, categoria: parts.count >= 3 ? String(parts[2]) : nil)
                    self.etaText = self.etaOra()
                }
            } else if line.hasPrefix("DRY ") {
                self.addLog(String(line.dropFirst(4)))
            } else if line.hasPrefix("SKIP lossy ") {
                self.addLog(self.L("cv.lossy") + " " + String(line.dropFirst(11)))
            } else if line.hasPrefix("FAIL ") {
                let msg = String(line.dropFirst(5))
                self.fails.append(msg)
                self.addLog("FAIL: " + msg)
            } else if line.hasPrefix("SUMMARY ") {
                for tok in line.dropFirst(8).split(separator: " ") {
                    let kv = tok.split(separator: "=")
                    guard kv.count == 2, let v = Int(kv[1]) else { continue }
                    switch kv[0] {
                    case "conv":    self.cAlzati = v
                    case "copiati": self.cCopiati = v
                    case "saltati": self.cSaltati = v
                    default: break
                    }
                }
            } else if line.hasPrefix("DONE") {
                let parts = line.split(separator: " ")
                if parts.count >= 3, let fc = Int(parts[2]) {
                    self.doneOK = Int(parts[1]) ?? 0
                    self.doneFAIL = fc
                }
            } else if line.hasPrefix("PULITI ") {
                self.addLog(String(format: self.L("log.puliti"), Int(line.dropFirst(7)) ?? 0))
            } else if line.hasPrefix("ERR ") {
                self.addLog(self.testoErrore(line))
            }
        }, onEnd: { [weak self] _ in
            guard let self else { return }
            self.running = false
            self.paused = false
            self.finished = true
            self.progress = 1
            self.etaText = ""
            if let c = self.controlDir { try? FileManager.default.removeItem(at: c) }
            self.controlDir = nil
            if dryRun {
                self.addLog(self.L("cv.anteprima.ok") + " \(self.cAlzati)")
            } else {
                if !self.resampleInplace {
                    self.segnaEsito(URL(fileURLWithPath: f.path + "-" + self.convSuffisso), "folder.openConv", .suono)
                }
                let dove = self.resampleInplace ? "\(self.L("cv.dove.orig")) \(f.lastPathComponent)"
                                                : "\(self.L("cv.dove.out")) \(f.lastPathComponent)-\(self.convSuffisso)"
                self.addLog("\(self.L("cv.fatto")) \(self.cAlzati) · \(self.L("log.errors")): \(self.doneFAIL). \(dove)")
                if self.cCopiati > 0 { self.addLog("\(self.L("cnt.unchanged")): \(self.cCopiati)") }
                if self.cSaltati > 0 { self.addLog("\(self.L("cnt.skipped")): \(self.cSaltati)") }
            }
        })
    }

    // costruisce la lista di operazioni (ordine consigliato) per rename.sh
    func renameOps() -> [String] {
        var ops: [String] = []
        if renSpeciali    { ops.append("speciali") }
        if renBackslash   { ops.append("backslash") }
        if renUnderscore  { ops.append("underscore") }
        if renMarcatori   { ops.append("marcatori") }
        if renVirgola     { ops.append("virgola") }
        if renSpazi       { ops.append("spazi") }
        if renCapCartelle { ops.append("capcartelle") }
        if renCapFile     { ops.append("capfile") }
        return ops
    }

    /// Motore di rinomina: rename.py (veloce, con avanzamento) se c'è Python,
    /// altrimenti rename.sh. Restituisce eseguibile + argomenti iniziali.
    func renameEngine() -> (exe: String, pre: [String])? {
        if !pyPath.isEmpty, let py = ScriptRunner.bundledResource("rename", ext: "py") {
            return (pyPath, [py])
        }
        if let sh = ScriptRunner.bundledScript("rename") { return ("/bin/bash", [sh]) }
        return nil
    }

    // MARK: - Rinomina
    func startRename(dryRun: Bool, onlyOps: [String]? = nil) {
        guard let f = folder, let eng = renameEngine() else {
            addLog(T("Script di rinomina non trovato.", "Rename script not found."))
            return
        }
        let ops = onlyOps ?? renameOps()
        guard !ops.isEmpty else {
            addLog(T("Nessuna operazione selezionata.", "No operation selected."))
            return
        }
        running = true
        isDryRun = dryRun
        finished = false
        paused = false
        progress = 0; doneCount = 0; totalCount = 0
        cAlzati = 0; cAbbassati = 0; cCopiati = 0; cLr = 0; cSaltati = 0; cGia = 0
        doneOK = 0; doneFAIL = 0
        etaText = ""
        startTime = Date()
        if !avvioInCorso { log.removeAll(); fails.removeAll() }
        opAttiva = .rinomina
        addLog(dryRun ? T("— Anteprima rinomina —", "— Rename preview —") : T("— Rinomina —", "— Rename —"))

        var args = ["--dir", f.path, "--ops", ops.joined(separator: " ")]
        if dryRun { args.append("--dry-run") }

        engineRunner.runCommand(executable: eng.exe, args: eng.pre + args, onLine: { [weak self] line in
            guard let self else { return }
            if line.hasPrefix("REN ") {
                self.addLog(String(line.dropFirst(4)))
                self.cAlzati += 1
            } else if line.hasPrefix("TOTAL ") {
                self.totalCount = Int(line.dropFirst(6)) ?? 0
                self.stima.parti()
            } else if line.hasPrefix("PROGRESS ") {
                let parts = line.dropFirst(9).split(separator: " ")
                if parts.count >= 2, let n = Int(parts[0]), let t = Int(parts[1]), t > 0 {
                    self.doneCount = n
                    self.progress = Double(n)/Double(t)
                }
            } else if line.hasPrefix("REPORT ") {
                self.addLog(String(line.dropFirst(7)))
            } else if line.hasPrefix("SKIP ") {
                self.addLog(self.T("saltato: ", "skipped: ") + String(line.dropFirst(5)))
            } else if line.hasPrefix("FAIL ") {
                let msg = String(line.dropFirst(5))
                self.fails.append(msg)
                self.addLog("FAIL: " + msg)
            } else if line.hasPrefix("DONE") {
                let parts = line.split(separator: " ")
                if parts.count >= 3, let fc = Int(parts[2]) {
                    self.doneOK = Int(parts[1]) ?? 0
                    self.doneFAIL = fc
                }
            } else if line.hasPrefix("PULITI ") {
                self.addLog(String(format: self.L("log.puliti"), Int(line.dropFirst(7)) ?? 0))
            } else if line.hasPrefix("ERR ") {
                self.addLog(self.testoErrore(line))
            }
        }, onEnd: { [weak self] _ in
            guard let self else { return }
            self.running = false
            self.paused = false
            self.finished = true
            self.progress = 1
            self.etaText = ""
            if dryRun {
                self.addLog(self.T("Anteprima completata. \(self.cAlzati) rinomine previste.", "Preview complete. \(self.cAlzati) renames planned."))
            } else {
                self.addLog(self.T("Completato. \(self.doneOK) rinominati, \(self.doneFAIL) falliti.", "Done. \(self.doneOK) renamed, \(self.doneFAIL) failed."))
            }
        })
    }

    // MARK: - Tag (pulizia e maiuscole dei metadati)
    func tagOps() -> [String] {
        var ops: [String] = []
        if tagPulisci   { ops.append("pulisci") }
        if tagMaiuscole { ops.append("maiuscole") }
        return ops
    }

    /// Motore dei tag: tags.py (serve Python con mutagen, come Converti).
    func tagsEngine() -> (exe: String, pre: [String])? {
        if !pyPath.isEmpty, let py = ScriptRunner.bundledResource("tags", ext: "py") {
            return (pyPath, [py])
        }
        return nil
    }

    func startTags(dryRun: Bool) {
        guard let f = folder, let eng = tagsEngine() else {
            addLog(L("tag.nomotore"))
            return
        }
        let ops = tagOps()
        guard !ops.isEmpty else { return }
        running = true
        isDryRun = dryRun
        finished = false
        paused = false
        progress = 0; doneCount = 0; totalCount = 0
        cAlzati = 0; cAbbassati = 0; cCopiati = 0; cLr = 0; cSaltati = 0; cGia = 0
        doneOK = 0; doneFAIL = 0
        etaText = ""
        startTime = Date()
        stima = StimaTempo()
        if !avvioInCorso { log.removeAll(); fails.removeAll() }
        opAttiva = .tag
        addLog("— \(L("tag.titolo.log")) —")

        var args = ["--dir", f.path, "--ops", ops.joined(separator: " ")]
        if tagExtra { args.append("--extra") }
        if tagDJ { args.append("--dj") }
        if dryRun { args.append("--dry-run") }

        engineRunner.runCommand(executable: eng.exe, args: eng.pre + args, onLine: { [weak self] line in
            guard let self else { return }
            if line.hasPrefix("TAG ") {
                // "TAG <tolti> <maiuscole> <percorso>\t<nomi tolti>"
                let corpo = String(line.dropFirst(4))
                let tab = corpo.split(separator: "\t", maxSplits: 1, omittingEmptySubsequences: false)
                let testa = tab.first.map { String($0) } ?? ""
                let nomi = tab.count > 1 ? String(tab[1]) : ""
                let p = testa.split(separator: " ", maxSplits: 2, omittingEmptySubsequences: false)
                if p.count == 3 {
                    let tolti = Int(p[0]) ?? 0, cap = Int(p[1]) ?? 0
                    var riga = String(p[2])
                    if tolti > 0 { riga += " · " + String(format: self.L("tag.log.tolti"), tolti) + (nomi.isEmpty ? "" : " (\(nomi))") }
                    if cap > 0 { riga += " · " + String(format: self.L("tag.log.cap"), cap) }
                    self.addLog(riga)
                }
                self.cAlzati += 1
            } else if line.hasPrefix("TOTAL ") {
                self.totalCount = Int(line.dropFirst(6)) ?? 0
                self.stima.parti()
            } else if line.hasPrefix("PROGRESS ") {
                let parts = line.dropFirst(9).split(separator: " ")
                if parts.count >= 2, let n = Int(parts[0]), let t = Int(parts[1]), t > 0 {
                    self.doneCount = n
                    self.progress = Double(n)/Double(t)
                    self.stima.passo(fatti: n, totali: t, categoria: nil)
                    self.etaText = self.etaOra()
                }
            } else if line.hasPrefix("FAIL ") {
                let msg = String(line.dropFirst(5))
                self.fails.append(msg)
                self.addLog("FAIL: " + msg + " — " + self.L("tag.log.illeggibile"))
            } else if line.hasPrefix("DONE") {
                let parts = line.split(separator: " ")
                if parts.count >= 3 {
                    self.doneOK = Int(parts[1]) ?? 0
                    self.doneFAIL = Int(parts[2]) ?? 0
                }
            } else if line.hasPrefix("PULITI ") {
                self.addLog(String(format: self.L("log.puliti"), Int(line.dropFirst(7)) ?? 0))
            } else if line.hasPrefix("ERR ") {
                self.addLog(self.testoErrore(line))
            }
        }, onEnd: { [weak self] _ in
            guard let self else { return }
            self.running = false
            self.paused = false
            self.finished = true
            self.progress = 1
            self.etaText = ""
            self.addLog(String(format: self.L("tag.log.fine"), self.doneOK, self.totalCount, self.doneFAIL))
        })
    }

    // MARK: - Pulizia (o anteprima)
    /// Motore di pulizia: cleanup.py (avanzamento per cartelle, come Windows);
    /// cleanup.sh solo se Python non c'è.
    func cleanupEngine() -> (exe: String, pre: [String])? {
        if !pyPath.isEmpty, let py = ScriptRunner.bundledResource("cleanup", ext: "py") {
            return (pyPath, [py])
        }
        if let sh = ScriptRunner.bundledScript("cleanup") { return ("/bin/bash", [sh]) }
        return nil
    }

    func startCleanup(dryRun: Bool) {
        guard let f = folder, let eng = cleanupEngine() else {
            addLog(T("Script di pulizia non trovato.", "Cleanup script not found."))
            return
        }
        var tipi: [String] = []
        if pulDotUnderscore { tipi.append("dotunderscore") }
        if pulDsStore       { tipi.append("dsstore") }
        if pulNonAudio      { tipi.append("nonaudio") }
        if pulCustom        { tipi.append("custom") }
        guard !tipi.isEmpty else { addLog(T("Nessun tipo selezionato.", "No type selected.")); return }

        running = true
        isDryRun = dryRun
        finished = false
        paused = false
        progress = 0; doneCount = 0; totalCount = 0
        cAlzati = 0; cAbbassati = 0; cCopiati = 0; cLr = 0; cSaltati = 0; cGia = 0
        doneOK = 0; doneFAIL = 0
        pulBloccate = []
        etaText = ""
        if !avvioInCorso { log.removeAll(); fails.removeAll() }
        let modo = pulCancella ? T("cancellazione", "delete") : T("quarantena", "quarantine")
        opAttiva = .pulizia
        addLog(dryRun ? T("— Anteprima pulizia —", "— Cleanup preview —") : T("— Pulizia (\(modo)) —", "— Cleanup (\(modo)) —"))

        var args = ["--dir", f.path,
                    "--mode", pulCancella ? "cancella" : "quarantena",
                    "--tipi", tipi.joined(separator: " ")]
        if pulCustom { args.append("--ext"); args.append(pulExt) }
        if dryRun { args.append("--dry-run") }

        engineRunner.runCommand(executable: eng.exe, args: eng.pre + args, onLine: { [weak self] line in
            guard let self else { return }
            if line.hasPrefix("TOTAL ") {
                self.totalCount = Int(line.dropFirst(6)) ?? 0
            } else if line.hasPrefix("BLOCK ") {
                let e = String(line.dropFirst(6))
                self.pulBloccate.append(e)
                self.addLog(self.T("estensione audio bloccata: .", "audio extension blocked: .") + e)
            } else if line.hasPrefix("HIT ") {
                // "HIT <tipo> <percorso>"
                let resto = String(line.dropFirst(4))
                self.addLog(resto)
            } else if line.hasPrefix("PROGRESS ") {
                let parts = line.dropFirst(9).split(separator: " ")
                if parts.count >= 2, let n = Int(parts[0]), let t = Int(parts[1]), t > 0 {
                    self.doneCount = n
                    self.progress = Double(n)/Double(t)
                }
            } else if line.hasPrefix("FAIL ") {
                let msg = String(line.dropFirst(5))
                self.fails.append(msg)
                self.addLog("FAIL: " + msg)
            } else if line.hasPrefix("DONE") {
                let parts = line.split(separator: " ")
                if parts.count >= 3, let fc = Int(parts[2]) {
                    self.doneOK = Int(parts[1]) ?? 0
                    self.doneFAIL = fc
                }
            } else if line.hasPrefix("PULITI ") {
                self.addLog(String(format: self.L("log.puliti"), Int(line.dropFirst(7)) ?? 0))
            } else if line.hasPrefix("ERR ") {
                self.addLog(self.testoErrore(line))
            }
        }, onEnd: { [weak self] _ in
            guard let self else { return }
            self.running = false
            self.finished = true
            self.progress = 1
            if dryRun {
                self.addLog(self.T("Anteprima completata. \(self.totalCount) file interessati.", "Preview complete. \(self.totalCount) files affected."))
            } else {
                let verbo = self.pulCancella ? self.T("cancellati", "deleted") : self.T("spostati in quarantena", "moved to quarantine")
                self.addLog(self.T("Completato. \(self.doneOK) file \(verbo), \(self.doneFAIL) falliti.", "Done. \(self.doneOK) files \(verbo), \(self.doneFAIL) failed."))
            }
            if !self.pulBloccate.isEmpty {
                self.addLog(self.T("Protette (non toccate): ", "Protected (not touched): ") + self.pulBloccate.map { "." + $0 }.joined(separator: " "))
            }
        })
    }

    func cancel() {
        // segnale STOP: i worker già avviati finiscono il file in corso, poi si fermano
        if let c = controlDir {
            FileManager.default.createFile(atPath: c.appendingPathComponent("STOP").path, contents: nil)
        }
        // dopo un attimo forzo comunque la chiusura del processo padre
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) { [weak self] in
            self?.engineRunner.cancel()
        }
        addLog(T("Interruzione in corso… (i file già iniziati vengono completati)", "Stopping… (files already started are completed)"))
    }

    // stop diretto per rinomina e pulizia (non usano la control dir):
    // termina il processo. Le operazioni già completate restano fatte.
    func stopNow() {
        engineRunner.cancel()
        addLog(T("Interrotto dall'utente.", "Stopped by the user."))
    }

    func togglePause() {
        guard running, let c = controlDir else { return }
        let pausePath = c.appendingPathComponent("PAUSE").path
        if paused {
            try? FileManager.default.removeItem(atPath: pausePath)
            paused = false
            stima.pausa(false)
            addLog(T("Ripreso.", "Resumed."))
        } else {
            FileManager.default.createFile(atPath: pausePath, contents: nil)
            paused = true
            stima.pausa(true)
            addLog(T("In pausa.", "Paused."))
        }
    }

    func openOutputInFinder() {
        // (1.2) i brani appena creati, se sono in una cartella a parte; altrimenti la cartella scelta
        guard let t = esitoQui?.url ?? folder, FileManager.default.fileExists(atPath: t.path) else {
            addLog(T("Cartella non trovata.", "Folder not found."))
            return
        }
        NSWorkspace.shared.open(t)
    }

    // MARK: - Strumenti
    func runQuarantine() {
        guard let f = folder, let script = ScriptRunner.bundledScript("tools") else { return }
        addLog(T("Quarantena file ._ …", "Quarantining ._ files…"))
        var moved = 0
        toolRunner.run(script: script, args: ["quarantine", f.path], onLine: { [weak self] line in
            if line.hasPrefix("MOVED ") { moved += 1 }
            if line.hasPrefix("QDONE ") { if let s = self { s.addLog(s.T("Quarantena: \(moved) file spostati.", "Quarantine: \(moved) files moved.")) } }
        }, onEnd: { _ in })
    }

    func runNonAudio() {
        guard let f = folder, let script = ScriptRunner.bundledScript("tools") else { return }
        nonAudio.removeAll()
        toolRunner.run(script: script, args: ["nonaudio", f.path, formati], onLine: { [weak self] line in
            if line.hasPrefix("NONAUDIO ") { self?.nonAudio.append(String(line.dropFirst(9))) }
        }, onEnd: { [weak self] _ in
            if let s = self { s.addLog(s.T("File non-audio trovati: \(s.nonAudio.count)", "Non-audio files found: \(s.nonAudio.count)")) }
        })
    }

    func runVerify() {
        guard let f = folder, let out = outputFolderURL,
              let script = ScriptRunner.bundledScript("tools") else { return }
        verifyResult = nil
        var orig = 0, norm = 0, missing: [String] = []
        toolRunner.run(script: script, args: ["verify", f.path, out.path, formati], onLine: { line in
            if line.hasPrefix("ORIG ") { orig = Int(line.dropFirst(5)) ?? 0 }
            if line.hasPrefix("NORM ") { norm = Int(line.dropFirst(5)) ?? 0 }
            if line.hasPrefix("MISSING ") { missing.append(String(line.dropFirst(8))) }
        }, onEnd: { [weak self] _ in
            guard let s = self else { return }
            if orig == norm {
                s.verifyResult = s.T("✓ Conteggi uguali: \(orig) file. Tutto a posto.", "✓ Same count: \(orig) files. All good.")
            } else {
                s.verifyResult = s.T("⚠︎ Originali: \(orig), normalizzati: \(norm). Mancano \(missing.count) file.",
                                     "⚠︎ Originals: \(orig), normalized: \(norm). \(missing.count) files missing.")
                for m in missing.prefix(50) { s.addLog(s.T("mancante: ", "missing: ") + m) }
            }
        })
    }

    func deleteSource(confirmed: Bool) {
        guard confirmed, let f = folder, let script = ScriptRunner.bundledScript("tools") else { return }
        addLog(T("Cancellazione cartella originale…", "Deleting the original folder…"))
        toolRunner.run(script: script, args: ["delsrc", f.path], onLine: { [weak self] line in
            if line.hasPrefix("DELETED "), let s = self { s.addLog(s.T("Cartella originale eliminata.", "Original folder deleted.")) }
            if line.hasPrefix("ERR "), let s = self { s.addLog(s.testoErrore(line)) }
        }, onEnd: { _ in })
    }

    // MARK: - utilità
    /// Formatta i secondi rimanenti in testo leggibile e tradotto (es. "~3 min rimasti").
    func testoETA(_ seconds: Double) -> String {
        guard seconds.isFinite, seconds >= 1 else { return "" }
        let s = Int(seconds.rounded())
        if s < 60 { return String(format: L("eta.sec"), max(1, s)) }
        let m = s / 60
        if m < 60 { return String(format: L("eta.min"), m) }
        let h = m / 60, rm = m % 60
        return rm > 0 ? String(format: L("eta.hmin"), h, rm) : String(format: L("eta.h"), h)
    }

    /// Tempo rimanente adesso: la vista lo rilegge ogni secondo, così scende anche
    /// mentre un file lungo è in lavorazione.
    func etaOra() -> String {
        guard running, !paused else { return "" }
        return testoETA(stima.secondi())
    }

    // (1.2) tempo rimanente anche per le operazioni di Salute (Model+Controllo.swift)
    func stimaAzzera() { stima = StimaTempo() }
    func ctrlEta() -> String { testoETA(ctrlStima.secondi()) }
    func stimaParti() { stima.parti() }
    func stimaPasso(_ fatti: Int, _ totali: Int, quota: Double? = nil) {
        stima.passo(fatti: fatti, totali: totali, categoria: nil, quota: quota)
    }
}

/// Stima del tempo rimanente (1.1, rifatta; uguale a StimaTempo di Windows).
/// - Conta i FILE finiti (differenza tra due PROGRESS), non le righe.
/// - Ritmo medio su tutto il lavoro fatto (tempo attivo / file elaborati): stabile
///   e coerente con la barra, senza i salti della media sugli ultimi file.
/// - I file saltati in un attimo (già fatti, già normalizzati, lossy) non contano
///   nel ritmo; la quota di file "veri" da fare è la più alta tra quella totale e
///   quella recente (una ripresa dopo un'interruzione non viene sottostimata).
/// - Il tempo parte quando il motore ha contato i file (TOTAL); le pause non contano.
/// - La scadenza viene smussata e scende da sola secondo per secondo.
struct StimaTempo {
    private static let veloci: Set<String> = ["saltato", "gia", "lossy"]
    private static func ora() -> Double { ProcessInfo.processInfo.systemUptime }

    private var inizio = StimaTempo.ora()
    private var partito = false
    private var ultimoN = 0
    private var lavoro = 0
    private var salti = 0
    private var storia: [Bool] = []
    private var pausaTot: Double = 0
    private var pausaDa: Double? = nil
    private var scadenza: Double? = nil
    // (1.2) inizio del lavoro vero, quando il motore dice quanta parte ne ha fatta
    private var quotaDa: (tempo: Double, quota: Double)? = nil

    mutating func parti() {
        if !partito { partito = true; inizio = StimaTempo.ora() }
    }

    mutating func pausa(_ on: Bool) {
        let now = StimaTempo.ora()
        if on, pausaDa == nil {
            pausaDa = now
        } else if !on, let da = pausaDa {
            let d = now - da
            pausaTot += d
            if let s = scadenza { scadenza = s + d }
            pausaDa = nil
        }
    }

    private func attivo() -> Double {
        let now = StimaTempo.ora()
        let p = pausaTot + (pausaDa.map { now - $0 } ?? 0)
        return now - inizio - p
    }

    /// quota = parte di lavoro già fatta (0–1) secondo il motore: tiene conto di quanto pesa
    /// ogni file, quindi è più precisa del conto dei file. Il motore la scrive come "w0.25".
    static func quota(_ parti: [Substring]) -> Double? {
        guard let u = parti.last, u.hasPrefix("w") else { return nil }
        return Double(u.dropFirst())
    }

    mutating func passo(fatti n: Int, totali t: Int, categoria: String?, quota: Double? = nil) {
        if let q = quota {
            ultimoN = n
            let att = attivo()
            guard let da = quotaDa else {
                quotaDa = (att, q); scadenza = nil      // il ritmo si misura da qui
                return
            }
            guard q < 1 else { scadenza = nil; return }
            guard q > da.quota, att - da.tempo >= 10 else { return }
            let nuova = StimaTempo.ora() + (att - da.tempo) * (1 - q) / (q - da.quota)
            if let s = scadenza { scadenza = s + 0.1 * (nuova - s) } else { scadenza = nuova }
            return
        }
        let d = n - ultimoN
        guard d > 0 else { return }
        ultimoN = n
        let veloce = categoria.map { StimaTempo.veloci.contains($0) } ?? false
        if veloce { salti += d } else { lavoro += d }
        storia.append(contentsOf: Array(repeating: !veloce, count: min(d, 60)))
        if storia.count > 60 { storia.removeFirst(storia.count - 60) }
        let att = attivo()
        guard n < t, lavoro >= 3, att >= 10 else { return }
        let qTot = Double(lavoro) / Double(lavoro + salti)
        let qRec = Double(storia.filter { $0 }.count) / Double(max(1, storia.count))
        let resto = Double(t - n) * max(qTot, qRec) * att / Double(lavoro)
        let nuova = StimaTempo.ora() + resto
        if let s = scadenza { scadenza = s + 0.3 * (nuova - s) } else { scadenza = nuova }
    }

    /// Secondi rimanenti (0 = non ancora stimabile o in pausa).
    func secondi() -> Double {
        guard let s = scadenza, pausaDa == nil else { return 0 }
        return max(0, s - StimaTempo.ora())
    }
}
