import Foundation

// Estensione del Model: gestione preset (unica fonte di verità), fase Salute,
// e Avvio veloce (le tre fasi in sequenza con conferma).
@MainActor
extension AppModel {

    // MARK: - Preset <-> parametri

    /// Costruisce un Preset leggendo lo stato attuale dei parametri.
    func presetDaStatoCorrente(nome: String, builtin: Bool = false) -> Preset {
        var p = Preset(nome: nome)
        p.builtin = builtin
        p.targetLUFS = targetLUFS
        p.ceiling = ceiling
        p.lrEnabled = lrEnabled
        p.lrThreshold = lrThreshold
        p.normInplace = inplace
        p.normSaltaGia = normSaltaGia ? nil : false
        p.resampleTarget = resampleTarget
        p.resampleInplace = resampleInplace
        p.convFormato = convFormato == "same" ? nil : convFormato
        p.convBits = convBits == 0 ? nil : convBits
        p.convFlacLivello = convFlacLivello == 5 ? nil : convFlacLivello
        p.salFlac = salFlac
        p.renSpeciali = renSpeciali
        p.renBackslash = renBackslash
        p.renUnderscore = renUnderscore
        p.renSpazi = renSpazi
        p.renMarcatori = renMarcatori
        p.renVirgola = renVirgola
        p.renCapCartelle = renCapCartelle
        p.renCapFile = renCapFile
        p.tagPulisci = tagPulisci ? true : nil
        p.tagMaiuscole = tagMaiuscole ? true : nil
        p.tagExtra = tagExtra ? nil : false
        p.tagDJ = tagDJ ? nil : false
        p.tagCommenti = tagCommenti ? true : nil
        p.mostraDettagli = mostraDettagli ? true : nil
        p.pulDotUnderscore = pulDotUnderscore
        p.pulDsStore = pulDsStore
        p.pulNonAudio = pulNonAudio
        p.pulCustom = pulCustom
        p.pulExt = pulExt
        p.pulCancella = pulCancella
        p.salDoppioni = salDoppioni
        p.salRotti = salRotti
        p.salRottiCancella = salRottiCancella
        p.ctlVoci = ctlVociAccese()
        p.ctlMemoria = ctlMemoria ? nil : false
        return p
    }

    /// Applica un preset ai parametri (senza marcare "modificato").
    func applica(_ p: Preset) {
        targetLUFS = p.targetLUFS
        ceiling = p.ceiling
        lrEnabled = p.lrEnabled
        lrThreshold = p.lrThreshold
        inplace = p.normInplace
        normSaltaGia = p.normSaltaGia ?? true
        resampleTarget = p.resampleTarget
        resampleInplace = p.resampleInplace
        convFormato = p.convFormato ?? "same"
        convBits = p.convBits ?? 0
        convFlacLivello = p.convFlacLivello ?? 5
        salFlac = (p.salFlac ?? p.flacLivello ?? 8) == 5 ? 5 : 8
        renSpeciali = p.renSpeciali
        renBackslash = p.renBackslash
        renUnderscore = p.renUnderscore
        renSpazi = p.renSpazi
        renMarcatori = p.renMarcatori
        renVirgola = p.renVirgola
        renCapCartelle = p.renCapCartelle
        renCapFile = p.renCapFile
        tagPulisci = p.tagPulisci ?? false
        tagMaiuscole = p.tagMaiuscole ?? false
        tagExtra = p.tagExtra ?? true
        tagDJ = p.tagDJ ?? true
        tagCommenti = p.tagCommenti ?? false
        mostraDettagli = p.mostraDettagli ?? false
        pulDotUnderscore = p.pulDotUnderscore
        pulDsStore = p.pulDsStore
        pulNonAudio = p.pulNonAudio
        pulCustom = p.pulCustom
        pulExt = p.pulExt
        pulCancella = p.pulCancella
        salDoppioni = p.salDoppioni
        salRotti = p.salRotti
        salRottiCancella = p.salRottiCancella
        applicaCtlVoci(p.ctlVoci)
        ctlMemoria = p.ctlMemoria ?? true
        presetAttivoID = p.id
        presetModificato = false
        presetStore.lastUsedID = p.id.uuidString
    }

    var presetAttivo: Preset? {
        presets.first { $0.id == presetAttivoID }
    }

    /// All'avvio: carica Standard + preset utente, applica l'ultimo usato.
    func caricaPresets() {
        var tutti: [Preset] = [Preset.standard]
        tutti.append(contentsOf: presetStore.loadUserPresets())
        presets = tutti
        // ripristina l'ultimo usato, se esiste
        if let last = presetStore.lastUsedID,
           let p = tutti.first(where: { $0.id.uuidString == last }) {
            applica(p)
        } else {
            applica(tutti[0])   // Standard
        }
    }

    /// Chiamare quando l'utente cambia una spunta/valore in un pannello.
    func segnaModificato() {
        if let p = presetAttivo, !statoUgualeA(p) {
            presetModificato = true
        } else {
            presetModificato = false
        }
    }

    private func statoUgualeA(_ p: Preset) -> Bool {
        var corr = presetDaStatoCorrente(nome: p.nome, builtin: p.builtin)
        corr.id = p.id
        return completo(corr) == completo(p)
    }

    /// Il preset con tutti i valori scritti (nil = valore di base): così lo Standard e i preset
    /// vecchi non risultano "modificati" quando i valori sono gli stessi.
    private func completo(_ p: Preset) -> Preset {
        var q = p
        q.convFormato = p.convFormato ?? "same"
        q.convBits = p.convBits ?? 0
        q.normSaltaGia = p.normSaltaGia ?? true
        q.convFlacLivello = p.convFlacLivello ?? 5
        q.flacLivello = nil
        q.salFlac = p.salFlac ?? p.flacLivello ?? 8
        q.tagPulisci = p.tagPulisci ?? false
        q.tagMaiuscole = p.tagMaiuscole ?? false
        q.tagExtra = p.tagExtra ?? true
        q.tagDJ = p.tagDJ ?? true
        q.tagCommenti = p.tagCommenti ?? false
        q.ctlMemoria = p.ctlMemoria ?? true
        q.mostraDettagli = p.mostraDettagli ?? false
        // solo le voci che esistono ancora in Salute (applicaCtlVoci)
        let voci = p.ctlVoci.map { Set($0) } ?? AppModel.ctlVociBase
        q.ctlVoci = ["vuote", "lunghi", "lossy", "tagmanc", "rotti", "doppioni", "mono", "f24"].filter { voci.contains($0) }
        return q
    }

    /// Salva le modifiche sul preset attivo (se non è lo Standard).
    func salvaPresetAttivo() {
        guard let idx = presets.firstIndex(where: { $0.id == presetAttivoID }),
              !presets[idx].builtin else { return }
        let nome = presets[idx].nome
        var nuovo = presetDaStatoCorrente(nome: nome)
        nuovo.id = presets[idx].id
        presets[idx] = nuovo
        presetStore.saveUserPresets(presets)
        presetModificato = false
    }

    /// Crea un nuovo preset dallo stato corrente e lo rende attivo.
    func creaPreset(nome: String) {
        let nuovo = presetDaStatoCorrente(nome: nome.isEmpty ? T("Senza nome", "Untitled") : nome)
        presets.append(nuovo)
        presetStore.saveUserPresets(presets)
        applica(nuovo)
    }

    /// Elimina un preset utente.
    func eliminaPreset(_ p: Preset) {
        guard !p.builtin else { return }
        presets.removeAll { $0.id == p.id }
        presetStore.saveUserPresets(presets)
        if presetAttivoID == p.id, let primo = presets.first {
            applica(primo)
        }
    }

    // MARK: - SALUTE (doppioni + file rotti)

    func startDoppioni() {
        guard let f = folder,
              let script = ScriptRunner.bundledResource("health", ext: "py") else {
            addLog(T("Script Salute non trovato.", "Health script not found.")); return
        }
        guard envReady, !ffmpegPath.isEmpty else {
            addLog(T("Ambiente non pronto: serve ffmpeg.", "Environment not ready: ffmpeg is needed.")); return
        }
        running = true; finished = false; isDryRun = false; progress = 0
        doneCount = 0; totalCount = 0
        stimaAzzera()
        coppieDoppioni.removeAll()
        if !avvioInCorso { log.removeAll(); fails.removeAll() }
        opAttiva = .doppioni
        addLog(T("— Ricerca doppioni —", "— Looking for duplicates —"))

        let args = [script, "--mode", "doppioni", "--dir", f.path,
                    "--ffmpeg", ffmpegPath, "--ffprobe", ffprobePath,
                    "--jobs", String(Int(ctlJobs))] + memoriaSaluteArgs()
        healthRun(args: args, onEnd: { [weak self] in
            if let s = self { s.addLog(s.T("Doppioni trovati: \(s.coppieDoppioni.count) coppie.", "Duplicates found: \(s.coppieDoppioni.count) pairs.")) }
        })
    }

    /// Ferma la scansione Salute in corso (doppioni o rotti) in modo pulito:
    /// termina il processo Python. Le operazioni già completate restano valide
    /// (i file rotti già spostati restano in quarantena; nessuna corruzione).
    func stopHealth() {
        guard running else { return }
        healthRunner.cancel()
        addLog(T("Scansione interrotta.", "Scan stopped."))
        running = false
        finished = true
    }

    func startRotti() {
        guard let f = folder,
              let script = ScriptRunner.bundledResource("health", ext: "py") else {
            addLog(T("Script Salute non trovato.", "Health script not found.")); return
        }
        guard envReady, !ffmpegPath.isEmpty else {
            addLog(T("Ambiente non pronto: serve ffmpeg.", "Environment not ready: ffmpeg is needed.")); return
        }
        running = true; finished = false; isDryRun = false; progress = 0
        doneCount = 0; totalCount = 0
        stimaAzzera()
        rottiTrovati.removeAll()
        if !avvioInCorso { log.removeAll(); fails.removeAll() }
        opAttiva = .rotti
        addLog(T("— Ricerca file rotti —", "— Looking for broken files —"))

        let args = [script, "--mode", "rotti", "--dir", f.path,
                    "--ffmpeg", ffmpegPath, "--ffprobe", ffprobePath,
                    "--mode-azione", "sistema", "--jobs", String(Int(ctlJobs))]     // come Salute › Correggi
                    + memoriaSaluteArgs()
        cRiparati = 0; cQuar = 0
        healthRun(args: args, onEnd: { [weak self] in
            guard let self else { return }
            self.addLog(String(format: self.L("rip.fatto"), self.cRiparati, self.cQuar))
        })
    }

    /// Runner condiviso per gli script Salute (python).
    private func healthRun(args: [String], onEnd: @escaping () -> Void) {
        healthRunner.runCommand(executable: pyPath.isEmpty ? "/usr/bin/python3" : pyPath,
                                args: args, onLine: { [weak self] line in
            guard let self else { return }
            if line.hasPrefix("TOTAL ") {
                self.totalCount = Int(line.dropFirst(6)) ?? 0
                self.stimaParti()
            } else if line.hasPrefix("PROGRESS ") {
                let parts = line.dropFirst(9).split(separator: " ")
                if parts.count >= 2, let n = Int(parts[0]), let t = Int(parts[1]), t > 0 {
                    self.doneCount = n; self.progress = Double(n)/Double(t)
                    self.stimaPasso(n, t, quota: StimaTempo.quota(parts))
                }
            } else if let m = AppModel.memoDa(line) {
                self.addLog(String(format: self.L("log.memo"), m))
            } else if line.hasPrefix("PAIR ") {
                // "PAIR a TAB b TAB sim"
                let body = String(line.dropFirst(5))
                let parts = body.components(separatedBy: "\t")
                if parts.count >= 3 {
                    let sim = Int(parts[2]) ?? 0
                    self.coppieDoppioni.append((a: parts[0], b: parts[1], sim: sim))
                    self.addDettaglio(self.T("doppione", "duplicate") + " (\(sim)%): \(parts[0])  ⇆  \(parts[1])")
                }
            } else if line.hasPrefix("BROKEN ") {
                let p = String(line.dropFirst(7))
                self.rottiTrovati.append(p)
                self.addDettaglio(self.T("rotto: ", "broken: ") + p)
            } else if line.hasPrefix("RIPARATO ") || line.hasPrefix("QUARANTENA ") || line.hasPrefix("NONRIPARATO ")
                        || line.hasPrefix("LENTO ") {
                self.rigaRipara(line)
            } else if line.hasPrefix("MOVED ") {
                // già loggato come BROKEN
            } else if line.hasPrefix("PULITI ") {
                self.addLog(String(format: self.L("log.puliti"), Int(line.dropFirst(7)) ?? 0))
            } else if line.hasPrefix("ERR ") {
                self.addLog(self.testoErrore(line))
            }
        }, onEnd: { [weak self] _ in
            guard let self else { return }
            self.running = false; self.finished = true; self.progress = 1
            onEnd()
        })
    }

    // MARK: - AVVIO VELOCE (Suono -> Ordine -> Salute, in sequenza, col preset attivo)

    /// Nome della copia accanto all'originale: "Album - FonoCleaner" (poi " 2", " 3"…).
    func nomeCopia(per orig: URL) -> URL {
        let padre = orig.deletingLastPathComponent()
        let base = orig.lastPathComponent + " - FonoCleaner"
        var dest = padre.appendingPathComponent(base)
        var i = 2
        while FileManager.default.fileExists(atPath: dest.path) {
            dest = padre.appendingPathComponent("\(base) \(i)"); i += 1
        }
        return dest
    }

    /// 1° passo dell'Avvio veloce: conta cosa verrà fatto (senza toccare nulla)
    /// e poi apre la finestra di conferma.
    func preparaAvvioVeloce() {
        guard let base = folder else { addLog(T("Scegli prima una cartella.", "Choose a folder first.")); return }
        avvioCalcolo = true
        // leggo le impostazioni ora (sul main thread) e le passo al conteggio
        let audioExt: Set<String> = ["wav", "aif", "aiff", "flac", "m4a"]
        let pDot = pulDotUnderscore, pDs = pulDsStore, pNon = pulNonAudio
        let pCus = pulCustom
        let cusExt = Set(pulExt.lowercased().split(separator: " ").map { String($0).trimmingCharacters(in: CharacterSet(charactersIn: ".")) })
        let servizio: Set<String> = ["_QUARANTENA_pulizia", "_ROTTI_quarantena"]

        DispatchQueue.global(qos: .userInitiated).async {
            var audio = 0, serv = 0
            var byte: Int64 = 0
            let fm = FileManager.default
            let keys: [URLResourceKey] = [.isRegularFileKey, .fileSizeKey]
            if let en = fm.enumerator(at: base, includingPropertiesForKeys: keys) {
                for case let u as URL in en {
                    let nome = u.lastPathComponent
                    if servizio.contains(nome) || nome.hasSuffix("-NORM") { en.skipDescendants(); continue }
                    let v = try? u.resourceValues(forKeys: Set(keys))
                    guard v?.isRegularFile == true else { continue }
                    byte += Int64(v?.fileSize ?? 0)
                    let ext = u.pathExtension.lowercased()
                    let eAudio = audioExt.contains(ext) && !nome.hasPrefix("._")
                    if eAudio { audio += 1 }
                    if (pDot && nome.hasPrefix("._"))
                        || (pDs && nome == ".DS_Store")
                        || (pNon && !eAudio && !nome.hasPrefix("."))
                        || (pCus && !eAudio && cusExt.contains(ext)) {
                        serv += 1
                    }
                }
            }
            // sui dischi non APFS (exFAT, rete) il primo valore è 0: uso lo spazio libero semplice
            let v = try? base.resourceValues(forKeys: [.volumeAvailableCapacityForImportantUsageKey, .volumeAvailableCapacityKey])
            let utile = v?.volumeAvailableCapacityForImportantUsage ?? 0
            let liberi = utile > 0 ? utile : Int64(v?.volumeAvailableCapacity ?? 0)

            DispatchQueue.main.async { [weak self] in
                guard let self else { return }
                self.avvioFileAudio = audio
                self.avvioFileServizio = serv
                self.avvioByte = byte
                self.avvioLiberi = liberi
                self.contaRinomine(in: base)
            }
        }
    }

    /// Anteprima della rinomina (dry-run, non tocca nulla) per contare i nomi da sistemare.
    private func contaRinomine(in base: URL) {
        let ops = renameOps()
        guard !ops.isEmpty, let eng = renameEngine() else {
            avvioRinomine = 0; avvioCalcolo = false; avvioAnteprima = true; return
        }
        var n = 0
        previewRunner.runCommand(executable: eng.exe,
                          args: eng.pre + ["--dir", base.path, "--ops", ops.joined(separator: " "), "--dry-run"],
                          onLine: { line in if line.hasPrefix("REN ") { n += 1 } },
                          onEnd: { [weak self] _ in
            guard let self else { return }
            self.avvioRinomine = n
            self.avvioCalcolo = false
            self.avvioAnteprima = true
        })
    }

    /// 2° passo: dopo il "Vai" nella finestra di conferma.
    /// Tutte le fasi lavorano sulla STESSA cartella (la copia o gli originali),
    /// così il risultato è coerente: niente -48k / -NORM separati.
    func avvioVeloceEsegui() {
        guard let orig = folder else { addLog(T("Scegli prima una cartella.", "Choose a folder first.")); return }
        avvioAnteprima = false
        log = []; fails = []
        avvioAnnullato = false
        avvioInCorso = true
        addLog(T("— Avvio veloce: Salute → Pulizia → Suono → Rinomina → Tag —",
                 "— Quick run: Health → Cleanup → Sound → Rename → Tags —"))

        // le fasi girano "sul posto"; i valori del preset vengono ripristinati alla fine
        let salvaNorm = inplace, salvaRs = resampleInplace

        let fine: () -> Void = { [weak self] in
            guard let self else { return }
            self.inplace = salvaNorm
            self.resampleInplace = salvaRs
            self.avvioInCorso = false
            if self.avvioAnnullato {
                self.addLog(self.T("Avvio veloce interrotto.", "Quick run stopped."))
            } else {
                self.addLog(self.T("Avvio veloce completato. Cartella: ", "Quick run complete. Folder: ") + (self.folder?.lastPathComponent ?? ""))
            }
        }

        let parti: () -> Void = { [weak self] in
            guard let self else { return }
            if self.avvioAnnullato { fine(); return }
            self.inplace = true
            self.resampleInplace = true
            // (1.1) l'ordine consigliato nella guida: Salute → Pulizia → Ricampiona e converti
            // → Normalizza → Rinomina → Tag
            self.eseguiFaseSalute { [weak self] in
                guard let self, !self.avvioAnnullato else { fine(); return }
                self.eseguiPulizia { [weak self] in
                    guard let self, !self.avvioAnnullato else { fine(); return }
                    self.eseguiFaseSuono { [weak self] in
                        guard let self, !self.avvioAnnullato else { fine(); return }
                        self.eseguiRinominaTag { fine() }
                    }
                }
            }
        }

        guard avvioSuCopia else { parti(); return }

        // copia della cartella accanto all'originale, poi tutto lavora sulla copia
        let dest = nomeCopia(per: orig)
        addLog(T("Copio la cartella in “\(dest.lastPathComponent)”…", "Copying the folder to “\(dest.lastPathComponent)”…"))
        opAttiva = .avvio
        running = true; finished = false; isDryRun = false; progress = 0
        stimaAzzera()
        DispatchQueue.global(qos: .userInitiated).async {
            var errore: String? = nil
            do { try FileManager.default.copyItem(at: orig, to: dest) }
            catch { errore = error.localizedDescription }
            DispatchQueue.main.async { [weak self] in
                guard let self else { return }
                self.running = false
                if let e = errore {
                    self.addLog(self.T("Errore nella copia: ", "Copy error: ") + "\(e)")
                    self.avvioAnnullato = true
                    fine()
                } else {
                    self.folder = dest
                    self.addLog(self.T("Copia pronta. Gli originali restano intatti.", "Copy ready. The originals stay untouched."))
                    parti()
                }
            }
        }
    }

    private func eseguiFaseSuono(done: @escaping () -> Void) {
        // converti (se sox è pronto e c'è qualcosa da cambiare) poi normalizza
        if resampleReady && convHaQualcosa {
            startResample(dryRun: false)
            attendiFine { [weak self] in
                guard let self, !self.avvioAnnullato else { done(); return }
                self.start(dryRun: false)
                self.attendiFine(done)
            }
        } else {
            start(dryRun: false)
            attendiFine(done)
        }
    }

    private func eseguiPulizia(done: @escaping () -> Void) {
        startCleanup(dryRun: false)
        attendiFine(done)
    }

    private func eseguiRinominaTag(done: @escaping () -> Void) {
        startRename(dryRun: false)
        attendiFine { [weak self] in
            guard let self, !self.avvioAnnullato else { done(); return }
            // Tag (1.1): solo se spuntati nel preset e c'è Python con mutagen
            if !self.tagOps().isEmpty && self.tagsEngine() != nil {
                self.startTags(dryRun: false)
                self.attendiFine(done)
            } else { done() }
        }
    }

    private func eseguiFaseSalute(done: @escaping () -> Void) {
        if salRotti {
            startRotti()
            attendiFine { [weak self] in
                guard let self, !self.avvioAnnullato else { done(); return }
                if self.salDoppioni {
                    self.startDoppioni(); self.attendiFine(done)
                } else { done() }
            }
        } else if salDoppioni {
            startDoppioni(); attendiFine(done)
        } else { done() }
    }

    /// Attende la fine della fase in corso, poi chiama la closure.
    /// Aspetta prima che `running` diventi true (la fase è partita), e solo
    /// dopo che torni false (è finita): evita di "saltare" una fase appena avviata.
    private func attendiFine(_ done: @escaping () -> Void) {
        var vistoRunning = false
        func check() {
            if running { vistoRunning = true }
            if vistoRunning && !running { done(); return }
            // timeout di sicurezza: se dopo 2s non è mai partita, procedo comunque
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) { check() }
        }
        // do tempo alla fase di impostare running=true
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) {
            if !self.running && !vistoRunning {
                // la fase non è partita (es. nessuna operazione): non blocco la catena
                done()
            } else {
                check()
            }
        }
    }
}
