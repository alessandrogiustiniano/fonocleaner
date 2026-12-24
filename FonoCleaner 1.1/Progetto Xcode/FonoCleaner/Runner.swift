import Foundation

/// Esegue uno script di shell incluso nel bundle dell'app e inoltra le righe
/// di output a una callback, riga per riga, in tempo reale.
final class ScriptRunner {
    private var process: Process?

    /// Percorso di uno script dentro Resources del bundle.
    static func bundledScript(_ name: String) -> String? {
        Bundle.main.path(forResource: name, ofType: "sh", inDirectory: "Resources")
            ?? Bundle.main.path(forResource: name, ofType: "sh")
    }

    /// Percorso di una risorsa qualsiasi (es. uno script .py) in Resources.
    static func bundledResource(_ name: String, ext: String) -> String? {
        Bundle.main.path(forResource: name, ofType: ext, inDirectory: "Resources")
            ?? Bundle.main.path(forResource: name, ofType: ext)
    }

    /// Esegue /bin/bash <script> con gli argomenti dati.
    func run(script: String, args: [String],
             onLine: @escaping (String) -> Void,
             onEnd: @escaping (Int32) -> Void) {
        runCommand(executable: "/bin/bash", args: [script] + args, onLine: onLine, onEnd: onEnd)
    }

    /// Esegue un eseguibile arbitrario (es. python3 per gli script .py).
    func runCommand(executable: String, args: [String],
                    onLine: @escaping (String) -> Void,
                    onEnd: @escaping (Int32) -> Void) {

        let proc = Process()
        proc.executableURL = URL(fileURLWithPath: executable)
        proc.arguments = args

        // ambiente: assicura che i percorsi Homebrew siano nel PATH
        var env = ProcessInfo.processInfo.environment
        let extra = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
        env["PATH"] = extra + ":" + (env["PATH"] ?? "")
        proc.environment = env

        let pipe = Pipe()
        proc.standardOutput = pipe
        proc.standardError = pipe
        self.process = proc

        let handle = pipe.fileHandleForReading
        // (1.1) il lettore e la fine del processo girano su code diverse: un lucchetto
        // li mette in fila, e alla fine si legge anche quello che è rimasto nel tubo
        // (prima le ultime righe, come il conteggio finale, potevano andare perse)
        let lucchetto = NSLock()
        let buffer = NSMutableData()
        let stato = NSMutableDictionary()          // "finito" = il processo è chiuso

        handle.readabilityHandler = { h in
            lucchetto.lock(); defer { lucchetto.unlock() }
            guard stato["finito"] == nil else { return }
            let chunk = h.availableData
            if chunk.isEmpty { h.readabilityHandler = nil; return }      // tubo chiuso
            buffer.append(chunk)
            for line in ScriptRunner.righe(buffer) { DispatchQueue.main.async { onLine(line) } }
        }

        proc.terminationHandler = { p in
            lucchetto.lock(); defer { lucchetto.unlock() }
            stato["finito"] = true
            handle.readabilityHandler = nil
            // senza aspettare: un processo figlio ancora aperto terrebbe il tubo occupato
            let fd = handle.fileDescriptor
            _ = fcntl(fd, F_SETFL, fcntl(fd, F_GETFL) | O_NONBLOCK)
            var pezzo = [UInt8](repeating: 0, count: 65536)
            while true {
                let n = read(fd, &pezzo, pezzo.count)
                if n <= 0 { break }
                buffer.append(pezzo, length: n)
            }
            for line in ScriptRunner.righe(buffer) { DispatchQueue.main.async { onLine(line) } }
            // l'eventuale ultima riga senza "a capo"
            if buffer.length > 0 {
                let line = String(decoding: buffer as Data, as: UTF8.self)
                DispatchQueue.main.async { onLine(line) }
            }
            DispatchQueue.main.async { onEnd(p.terminationStatus) }
        }

        do {
            try proc.run()
        } catch {
            DispatchQueue.main.async {
                onLine("ERR impossibile avviare: \(error.localizedDescription)")
                onEnd(1)
            }
        }
    }

    /// Toglie dal buffer le righe complete e le restituisce. Un nome di file con caratteri
    /// non validi non fa perdere la riga.
    nonisolated private static func righe(_ buffer: NSMutableData) -> [String] {
        let dati = buffer as Data
        guard let ultimo = dati.lastIndex(of: 0x0A) else { return [] }
        let pronte = dati[dati.startIndex..<ultimo]
        let resto = Data(dati[dati.index(after: ultimo)...])
        buffer.setData(resto)
        return pronte.split(separator: 0x0A, omittingEmptySubsequences: false)
            .map { String(decoding: $0, as: UTF8.self) }
            .filter { !$0.isEmpty }
    }

    func cancel() {
        if let p = process, p.isRunning { p.terminate() }
    }

    /// Ferma tra poco il lavoro in corso ADESSO: se nel frattempo ne parte un altro, quello non si tocca.
    func cancel(tra secondi: Double) {
        guard let p = process else { return }
        DispatchQueue.main.asyncAfter(deadline: .now() + secondi) {
            if p.isRunning { p.terminate() }
        }
    }
}
