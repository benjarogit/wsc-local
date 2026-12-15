# Werkzeuge verständlich erklärt

Alle Projektwerkzeuge liegen unter **Verwalten → Werkzeuge**. Bestätigungen und Eingaben öffnen einen Dialog mit Wirkung, nächsten Schritten und gegebenenfalls einer Änderungsvorschau. Das Informationssymbol erklärt Begriffe, ohne einen Vorgang zu starten. Escape oder Abbrechen schließen einen Dialog; bereits gestartete Hintergrundvorgänge laufen weiter und verbinden sich nach Neuladen wieder mit der Oberfläche.

## Installierte Pakete und Styles

Direkt an der Projektkarte steht, welcher Stil Standard ist und welche Stile aktiv sind. **Pakete und Styles** öffnet die vollständige Liste in einem Dialog. Die Workbench liest sie aus der laufenden Datenbank: Name, Kennung, Version, Autor, bei Paketen die Art (Anwendung oder Paket) und bei Styles, ob der Stil Standard, aktiv oder deaktiviert ist. Die Liste ändert nichts. Ein gestopptes Projekt wird dafür nicht gestartet.

Dieselbe Liste gibt die Kommandozeile aus:

```bash
./wsc installed mein-forum
./wsc installed mein-forum --json
```

Eigene Dateien unter **Werkzeuge → Eigener Code** sind davon getrennt. Sie erscheinen in der Liste erst, wenn sie in WoltLab installiert sind.

## Lokaler HTTPS-Standardport

Für eine neue Testinstallation kann die CLI HTTPS auf Port 443 reservieren. Mit `./wsc create test-forum --suite 6.3 --experimental --standard-https --zip /pfad/zum/core.zip` und `./wsc install test-forum` erhält das Projekt die Adresse `https://test-forum.localhost`. Docker bindet den Port an `127.0.0.1`. HTTP und Mail behalten eigene lokale Ports. WSC Lokal nutzt die kanonische Domain ohne Portzusatz und überspringt die Core-Anpassung für hohe Ports. Wenn ein anderes Projekt oder ein Dienst einen benötigten Port belegt, bricht der Start mit der bisherigen Portzuordnung ab. Diese Option gilt beim Anlegen eines neuen Projekts.

**Standard HTTPS port.** For a new test installation, run `./wsc create test-forum --suite 6.3 --experimental --standard-https --zip /path/to/core.zip`, then `./wsc install test-forum`. The project uses `https://test-forum.localhost` with port 443 bound to `127.0.0.1`. HTTP and mail keep separate local ports. WSC Local uses the canonical domain without a port suffix and skips the Core workaround for high ports. If a required port is already in use, startup stops with the original port configuration in place.

**Paralleles HTTPS ohne Core-Patch.** Bei einem vorbereiteten, gestoppten Projekt vor der WoltLab-Installation `./wsc https-address test-forum 127.0.0.2` aufrufen. `./wsc install test-forum` verwendet dann `https://127.0.0.2/`. Auf dieser Loopback-Adresse benötigt das Projekt einen eigenen freien Port 443. HTTP, Mail und der Standardport anderer Projekte bleiben erhalten. Die Adresse muss für Docker auf dem Host verfügbar sein. Solange für dasselbe Projekt eine Adressänderung, ein Start, eine TLS-Änderung oder eine WoltLab-Installation läuft, meldet ein weiterer solcher Aufruf die belegte HTTPS-Konfiguration.

**Parallel HTTPS without a Core patch.** Before installing WoltLab in a prepared, stopped project, run `./wsc https-address test-forum 127.0.0.2`. Then `./wsc install test-forum` uses `https://127.0.0.2/`. Port 443 must be free on that loopback address. HTTP, mail and the standard HTTPS port of other projects keep their bindings. The address must be available to Docker on the host. While an address change, start, TLS change or WoltLab installation is in progress, another of these commands for the same project reports that the HTTPS configuration is busy.

## Verifiziertes Core-ZIP aus lokalen Quellen

Bei einem lokal gebauten Core-Installer kannst du Archiv und Quellstand für die spätere Abnahme festhalten. Lege das Projekt zunächst ohne ZIP an. Gib dann alle drei Angaben aus dem Buildnachweis gemeinsam an:

```bash
./wsc install-zip test-forum /pfad/zum/core.zip --sha256 SHA256 --source https://github.com/WoltLab/WCF --source-commit COMMIT
```

Der Import prüft die SHA-256-Prüfsumme vor dem Entpacken und speichert eine identische Kopie mit der Quellenreferenz. Das Verfahren ist für ein neues Projekt ohne Suite-Dateien vorgesehen. Nach einer Unterbrechung kannst du denselben Importbefehl erneut ausführen. Die eigentliche Einrichtung erfolgt nach dem vollständigen Import getrennt mit `./wsc install test-forum`.

**Verified local Core ZIP.** Create the project without a ZIP first. Then run the command above with the expected SHA-256, HTTPS repository URL and full Git commit from the build record. The Workbench checks the checksum before unpacking and retains an identical archive with its source reference. This option requires a new project without Suite files. To resume an interrupted import, run the same command again. Once the import finishes, run `./wsc install test-forum` separately to start setup.

## Buffer Pool

WoltLab bewertet einen InnoDB-Buffer-Pool von genau 128 MiB als Hinweis und alles darüber als empfohlen. Weniger als 128 MiB gilt dort als Fehler. Die Workbench lässt 128 MiB als Standard und bietet optional 256 oder 512 MiB an: beim Anlegen unter **Technik und Adminzugang** und danach unter **Verwalten → Übersicht**. Die Systemprüfung der Workbench zeigt 128 MiB als Hinweis. Das Gerät bleibt dabei bereit.

Eine laufende Datenbank wird für die neue Größe neu erstellt. Die Datenbankdateien bleiben im Projektordner. Ein gestopptes Projekt wird dafür nicht gestartet; die Größe gilt beim nächsten Start.

```bash
./wsc buffer-pool mein-forum
./wsc buffer-pool mein-forum 256
```

## Recovery

**Recovery einrichten** lädt das offizielle WoltLab-Hilfsskript, prüft die Antwort, erstellt eine Sicherung und legt die Datei vorübergehend im installierten Projekt ab. Nach Abschluss öffnet sich ein Dialog mit dem Recovery-Link und der offiziellen Anleitung. Solange die Datei vorhanden ist, zeigt die Workbench „Recovery ist aktiv“ und bietet das Entfernen an. Ein zweites Einrichten wird verhindert.

Die Wiederherstellung des Kontozugangs erfolgt im offiziellen Werkzeug. Dieses bietet eine zusätzliche Datei `wsc-recovery-auth.php` zum Download an. Speichere sie unverändert im Projektordner, den der Abschlussdialog nennt, und bestätige anschließend die Authentifizierung im Werkzeug.

**Recovery entfernen** löscht die verwaltete Skriptdatei, deren Prüfsumme noch dem Installationsnachweis entspricht, und eine vorhandene Authentifizierungsdatei im exakt erkannten offiziellen Format. Veränderte oder unbekannte Dateien werden zur Prüfung erhalten. Beide temporären Dateien werden weder in neue Snapshots noch in Exporte aufgenommen.

Quelle: [WoltLab Recovery Tool](https://manual.woltlab.com/de/recovery-tool/).

## Domain und Verzeichnisse

**Domain: Anleitung** und **Verzeichnisse: Anleitung** erstellen eine Sicherung und zeigen die passenden nächsten Schritte. Diese Schaltflächen ändern noch keine Domain und verschieben keine App-Dateien. Das steht bereits im Bestätigungsdialog.

Für eine neue Domain müssen Zieladresse und HTTPS erreichbar sein. Danach erfolgt die Übernahme über die WoltLab-Administration. Bei Verzeichnisänderungen hängen Dateien, App-Pfade und Konfiguration zusammen; die genaue Reihenfolge richtet sich nach der installierten App-Struktur.

Quelle: [WoltLab: Domain und Verzeichnisstruktur ändern](https://manual.woltlab.com/de/customize-directory-structure/).

## Sicherung, Export und Serverumzug

- **Sicherung erstellen** hält einen lokalen Stand aus Dateien und Datenbank für die Wiederherstellung desselben Projekts fest.
- **Server-Export erstellen** erzeugt ein herunterladbares Paket aus Dateien, Datenbank-Dump, Prüfsummen, Projektkonfiguration und `IMPORT.md`. Lokale Datenbankzugangsdaten in `config.inc.php` werden durch Platzhalter ersetzt.
- **Serverumzug vorbereiten** erklärt den vollständigen Umzugsablauf und erstellt dasselbe Exportpaket. Es ist der geführte Zugang zum Export, kein zweites Dateiformat. Im Abschlussdialog ist der Download direkt erreichbar; zusätzlich bleibt er unter Sicherungen verfügbar.

Auf dem Zielserver werden Dateien und Datenbank eingespielt und neue Datenbankzugangsdaten, Domain, HTTPS und Dateirechte eingerichtet. Die Workbench führt keinen SSH-Transfer durch und behauptet keinen abgeschlossenen Serverumzug. Das Paket enthält die Anleitung für diese Schritte.

Quellen: [Datensicherung](https://manual.woltlab.com/de/backup/), [Serverumzug](https://manual.woltlab.com/de/server-migration/).

## Eigener Code und GitHub

**Eigener Code** ist ein optionales Git nur für eigene Pakete und Styles. Die laufende Installation, `site/`, die Datenbank, TLS und Zugangsdaten bleiben außerhalb. GitHub ist erst der optionale dritte Schritt und für das lokale Repository nicht nötig.

**Git installieren**, wenn Git fehlt. Git merkt sich Änderungen an den Dateien. Der Dialog nennt den Befehl für das erkannte System (Linux, macOS oder Windows) und verlinkt [git-scm.com/downloads](https://git-scm.com/downloads). Die Workbench installiert Git nicht selbst. Danach die Workbench neu starten.

**GitHub-CLI einrichten**, wenn `gh` fehlt. Die GitHub-CLI öffnet die Anmeldung im Browser. Der Dialog nennt den Befehl für Fedora, Arch und CachyOS. Unter Ubuntu und Debian liegt `gh` nicht im Standard-Archiv; dort gilt die Anleitung auf [cli.github.com](https://cli.github.com/). Die Workbench installiert `gh` nicht selbst. Danach die Workbench neu starten.

**Bei GitHub registrieren** öffnet [github.com/signup](https://github.com/signup). Konto und Passwort legt man dort an.

**Bei GitHub anmelden** öffnet ein Systemterminal. Der Browser zeigt die GitHub-Seite. Dort werden die GitHub-Zugangsdaten eingegeben oder der Einmalcode bestätigt. Das Dashboard speichert kein Passwort und kein Token. Danach ist die Workbench mit diesem Konto verknüpft. Die Sitzung liegt unter `GH_CONFIG_DIR` in `~/.config/wsc-local/gh` und ersetzt eine andere `gh`-Anmeldung nicht.

**Privates Repository erstellen** legt `wsc-<projekt>` an und setzt nur `origin`. **Push** sendet die Commits erst nach einer weiteren Bestätigung. **Letzte Aktivität** zeigt Commits und Pull Requests nur dieses Repositorys.

## Uploadlimits

Der erste Dialog nimmt eine Größe wie `256M` oder `1G` entgegen. Danach zeigt die Workbench die geplanten PHP- und Webserverwerte. Erst „Änderungen anwenden“ schreibt die Konfiguration und startet betroffene Dienste neu. Abbrechen verwirft die Vorschau.

## Icons und Tests

Die Oberfläche nutzt eine lokal mitgelieferte Auswahl aus **Font Awesome Free 7.3.1**. Es wird kein Icon-CDN angesprochen. Originalquelle, Prüfsummen und Lizenz liegen unter `panel/vendor/fontawesome/`; die Icons stehen unter CC BY 4.0. Die Attribution ist auch unter Hilfe erreichbar.

Automatisierte HTTP-Tests decken alle Hintergrundaktionen und Konflikte ab. CLI-Tests prüfen Vorbedingungen und Recovery-Integrität. Browser-Tests prüfen Dialoge, Abbrechen, Wiederaufnahme, verständliche Ergebnisse, Löschschutz und Upload-Vorschau mit isolierten API-Antworten. Diese UI-Tests benötigen keine WoltLab-Lizenz oder laufende Docker-Instanz und verändern keine echten Projekte:

```bash
npm ci
npx playwright install chromium
npm run test:ui
```

Python-Tests:

```bash
python3 -m unittest discover -s tests -v
```

Die tatsächlich mit Docker und WoltLab ausgeführten Tests stehen im [Testprotokoll](user-test.md). Native macOS-/Windows-Abnahmen und ein echter Remote-Umzug bleiben gesonderte Prüfungen.


## Direkt in die Administration

**ACP öffnen** verwendet den lokal gespeicherten Adminzugang für eine normale WoltLab-Anmeldung. Es werden keine Passwörter zurückgesetzt und keine Zwei-Faktor-Prüfungen umgangen. Die Workbench übergibt die so erhaltenen Sitzungscookies per POST mit einem zufälligen Einmal-Token an die lokale Projektadresse. Das Hilfsskript löscht sich vor der Weiterleitung; die Übergabe ist maximal 60 Sekunden gültig. Passwort und Cookies werden nicht im Aufgabenprotokoll ausgegeben. Temporäre Anmeldeskripte sind von Sicherungen und Exporten ausgeschlossen.

Ein neues Browserfenster muss erlaubt sein. Bei verändertem Adminpasswort, Zwei-Faktor-Anmeldung oder fehlgeschlagener Anmeldung erklärt der Dialog den Fehler und bietet **ACP manuell öffnen** an. Nach einem Neuladen der Workbench klickst du erneut auf **ACP öffnen**, um eine neue Einmal-Übergabe zu erhalten.
