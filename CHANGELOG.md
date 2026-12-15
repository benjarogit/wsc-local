# Änderungen / Changelog

## 1.3.0 – 2026-12-15

### Deutsch

- Lokale Projekte können getrennte Loopback-Adressen für HTTPS auf Port 443 verwenden. Für die inoffizielle Suite 6.3 stehen PHP 8.6 und MySQL 8.4 zur Auswahl. Bestehende Projekte behalten ihr Datenbankprofil.
- Beim optionalen verifizierten Core-Import prüft die Workbench die angegebene SHA-256-Prüfsumme und speichert die Quellenangabe. Der Apache-Start berücksichtigt numerische Benutzerkennungen.
- Lokale Snapshots verwenden unter Linux nach Möglichkeit Copy-on-Write und sonst eine normale Kopie. Neue Snapshots speichern das Datenbankprofil. Eine abweichende Suite-Version oder Datenbank verhindert das Einspielen. Bei teilweise gestarteten Projekten oder laufendem Mail-Testdienst bricht die Sicherung vor Änderungen ab.
- Die Oberfläche zeigt unbekannte Datenbankprofile ausdrücklich an. Die Browserprüfungen verwenden Playwright 1.65.2.
- Die Shell-Hilfen lesen lange Prozesslisten vollständig und erkennen Fehler der aufrufenden Programme. Der ZIP-Import kopiert Verzeichnisse mit der portablen Option `cp -R`.
- CLI und Dashboard unterscheiden ausgeschöpfte Docker-Adresspools und überschneidende Subnetze von anderen Startfehlern. Das vollständige Docker-Protokoll bleibt verfügbar und die Einrichtung lässt sich mit demselben Projekt erneut starten.
- Meldet Docker beim Wiederholen eines Portstarts einen Netzwerkfehler, bleiben die ursprünglichen Porteinstellungen erhalten. Nach einer fertigen Sicherung werden ihr Speicherort und ein fehlgeschlagener Wiederanlauf gemeinsam angezeigt.
- Sicherung und Wiederherstellung behalten das vorhandene Docker-Netz des Projekts. Beim Einspielen startet zunächst nur die Datenbank.
- Beim Dashboard-Neustart liest der Server die Anfrage vor der Antwort vollständig, damit Windows bei laufenden Aufgaben die Rückmeldung erhält.
- „Website öffnen“ und „ACP öffnen“ verwenden die eigene lokale HTTPS-Adresse des Projekts. Bei widersprüchlichen Adressen stoppt die Anmeldung vor dem Lesen der Zugangsdaten.
- Die automatische Installation unterstützt die Paketwarteschlange der Suite 6.3 und den bisherigen Ablauf.
- Bei unbekanntem Datenbankprofil verhindert WSC Lokal den Start mit einem falschen Datenbankserver. Verwenden Sie eine Version, die das Profil unterstützt.
- Die automatische Einrichtung und der ACP-Direktlogin senden bei Formularen die geprüfte Projektadresse als Origin. Damit erkennt die Suite 6.3 die erste ACP-Anmeldung auch ohne bestehende Sitzung.
- Das 6.3-Entwicklungsprofil lehnt PHP-Versionen unter 8.4.28 ab. Der Hinweis im Dashboard übernimmt die Mindestversion aus dem Profilkatalog.

### English

- Local projects can use separate loopback addresses for HTTPS on port 443. PHP 8.6 and MySQL 8.4 are available for the unofficial Suite 6.3 build. Existing projects keep their database profile.
- The optional verified Core import checks the supplied SHA-256 checksum and records the source reference. Apache startup handles numeric user IDs.
- On Linux, local snapshots use copy-on-write where supported and fall back to regular copies. New snapshots include the database profile. Restore rejects a declared Suite version or database profile mismatch. Backup requires a fully started or stopped project with the mail test service stopped.
- The dashboard identifies unknown database profiles explicitly. Browser tests use Playwright 1.65.2.
- Shell helpers now consume long listings in full and preserve command failures. The ZIP installer uses portable `cp -R` for directories.
- The CLI and dashboard distinguish exhausted Docker address pools and overlapping subnets from other startup failures. The full Docker log remains available and setup can be retried on the same project.
- A network failure during a port retry preserves the original port settings. If a restart fails after a backup completes, Workbench reports both the backup location and the restart error.
- Backups and restores retain the existing project Docker network. Restore starts only the database before importing data.
- The dashboard reads the restart request before replying so Windows receives the response when a task is running.
- “Open website” and “Open ACP” use the project's own local HTTPS address. If addresses disagree, sign-in stops before reading credentials.
- Automatic installation supports both the Suite 6.3 package queue and the previous workflow.
- WSC Lokal prevents startup with the wrong database engine when the database profile is unknown. Use a version that supports the profile.
- Automatic setup and direct ACP login now send the verified project origin with form submissions so Suite 6.3 accepts the first ACP login without an existing session.
- The 6.3 development profile rejects PHP versions below 8.4.28. The dashboard reads the minimum version from the profile catalogue.

## 1.2.7 – 2026-11-12

### Deutsch

- Die Projektkarte zeigt den Standard- und die aktiven Stile. **Pakete und Styles** öffnet die Liste in einem Dialog. `./wsc installed <projekt>` gibt dieselbe Liste aus. Ein gestopptes Projekt wird dafür nicht gestartet.
- Der InnoDB-Buffer-Pool bleibt standardmäßig 128 MiB. Optional sind 256 und 512 MiB, beim Anlegen und unter **Verwalten → Übersicht**. `./wsc buffer-pool <projekt> [128|256|512]` setzt dieselbe Größe. Eine laufende Datenbank wird dafür neu erstellt, eine gestoppte nicht gestartet.
- Die Systemprüfung zeigt 128 MiB als Hinweis und markiert das Gerät dafür nicht als unbereit. Ein Import übernimmt 256 oder 512 MiB aus dem Export; fehlt die Angabe, bleibt es bei 128 MiB.

### English

- The project card shows the default and the active styles. **Packages and styles** opens the list in a dialog. `./wsc installed <project>` prints the same list. A stopped project is not started for that.
- The InnoDB buffer pool stays at 128 MiB by default. 256 and 512 MiB are optional, when creating a project and under **Manage → Overview**. `./wsc buffer-pool <project> [128|256|512]` sets the same size. A running database is recreated for that, a stopped one is not started.
- The system check shows 128 MiB as a hint and does not mark the machine unready for it. An import keeps 256 or 512 MiB from the export; when the value is absent, it stays at 128 MiB.

**Geltungsbereich / Scope:** Die Workbench aktualisiert sich selbst, nicht die WoltLab-Suite. WSC 6.3 bleibt ein inoffizieller Entwicklungsbuild; native macOS-/Windows-Docker-Abnahmen bleiben gesonderte Plattformtests.

## 1.2.6 – 2026-11-12

### Deutsch

- Die Update-Seite unterscheidet den laufenden Prozess, die Programmdateien und die veröffentlichte Version. Aktuell ist die Workbench nur, wenn Prozess und Dateien übereinstimmen.
- Liegt die veröffentlichte Version schon in den Dateien und der Prozess ist älter, bietet die Seite **Dashboard neu starten**. Ein Update wird erst installiert, wenn beides wieder übereinstimmt. Eine laufende Einrichtung blockiert den Neustart.
- Die Browser-Tests nutzen Playwright 1.65.

### English

- The update page distinguishes the running process, the program files and the published version. The Workbench is current only when the process and the files match.
- When the published version is already in the files and the process is older, the page offers **Restart dashboard**. An update is installed only after the two match again. A running setup blocks the restart.
- The browser tests use Playwright 1.65.

**Geltungsbereich / Scope:** Die Workbench aktualisiert sich selbst, nicht die WoltLab-Suite. WSC 6.3 bleibt ein inoffizieller Entwicklungsbuild; native macOS-/Windows-Docker-Abnahmen bleiben gesonderte Plattformtests.

## 1.2.5 – 2026-11-12

### Deutsch

- Fehlt Git oder die GitHub-CLI, erklärt „Eigener Code“ in Alltagssprache, was fehlt, und zeigt den Befehl für das erkannte System. Die Workbench installiert beide Programme nicht selbst. Unter Ubuntu und Debian liegt `gh` nicht im Standard-Archiv; dort gilt die Anleitung auf cli.github.com.
- Die Anmeldung sagt, dass die GitHub-Zugangsdaten im Browser auf github.com eingegeben oder der Einmalcode dort bestätigt wird. Danach ist die Workbench mit diesem Konto verknüpft. Das Dashboard speichert kein Passwort und kein Token.
- Sicherheitsmeldungen zur Workbench laufen über `SECURITY.md` und die private GitHub-Meldung. Dependabot-Alarme, Sicherheitsupdates und Secret Scanning mit Push-Schutz sind für das öffentliche Repository eingeschaltet. Die bestehenden kostenlosen Workflows bleiben unverändert.

### English

- If Git or the GitHub CLI is missing, “Custom code” explains what is missing in plain language and shows the command for the detected system. The Workbench does not install either program itself. On Ubuntu and Debian, `gh` is not in the default archive; the instructions on cli.github.com apply there.
- Sign-in states that GitHub credentials are entered in the browser on github.com, or the one-time code is confirmed there. The Workbench is then linked to that account. The dashboard does not store a password or a token.
- Security reports for the Workbench go through `SECURITY.md` and GitHub private reporting. Dependabot alerts, security updates and secret scanning with push protection are enabled for the public repository. The existing free workflows stay unchanged.

**Geltungsbereich / Scope:** Die Workbench aktualisiert sich selbst, nicht die WoltLab-Suite. WSC 6.3 bleibt ein inoffizieller Entwicklungsbuild; native macOS-/Windows-Docker-Abnahmen bleiben gesonderte Plattformtests.

## 1.2.4 – 2026-11-12

### Deutsch

- Optionaler eigener Code unter Werkzeuge: lokales Git nur für Pakete und Styles, Arbeitskopien für ein zweites Agenten-Fenster und wahlweise ein privates GitHub-Repository `wsc-<projekt>`. Die laufende Installation, Datenbank und Zugangsdaten bleiben außerhalb.
- GitHub-Passwort und Token werden nicht in das Dashboard eingetippt. Die Anmeldung öffnet ein Systemterminal und github.com; den Einmalcode bestätigt man dort. Die Sitzung bleibt in der eigenen Workbench-Anmeldung.
- Das Informationssymbol und die Werkzeug-Anleitung erklären Registrierung, Anmeldung und den getrennten Push. Ein Push braucht eine eigene Bestätigung und kein Force-Push.
- Arbeitskopien werden erkannt, wenn Git den aufgelösten Pfad ausgibt. Der Vergleich nutzt denselben aufgelösten Pfad auf Linux, macOS und Windows.

### English

- Optional custom code under Tools: local Git for packages and styles only, worktrees for a second agent window, and optionally a private GitHub repository `wsc-<project>`. The running installation, database and credentials stay outside.
- A GitHub password or token is not typed into the dashboard. Sign-in opens a system terminal and github.com; the one-time code is confirmed there. The session stays in the Workbench sign-in.
- The information button and the tools guide explain sign-up, sign-in and the separate push. A push needs its own confirmation and never uses a force-push.
- Worktrees are recognized when Git prints the resolved path. The comparison uses the same resolved path on Linux, macOS and Windows.

**Geltungsbereich / Scope:** Die Workbench aktualisiert sich selbst, nicht die WoltLab-Suite. WSC 6.3 bleibt ein inoffizieller Entwicklungsbuild; native macOS-/Windows-Docker-Abnahmen bleiben gesonderte Plattformtests.

## 1.2.3 – 2026-10-29

### Deutsch

- Die README zeigt die aktuelle Version automatisch über einen Release-Badge und verlinkt `releases/latest`. Der ZIP-Link nutzt den stabilen Namen `wsc-local.zip`. Eine Veröffentlichung braucht damit keine manuelle Versionspflege in der Dokumentation mehr.
- Jede Veröffentlichung lädt zusätzlich `wsc-local.zip` und `wsc-local-SHA256SUMS.txt` als stabile Namen hoch; die versionierten Dateien bleiben erhalten.
- Neue Repository-Prüfung `python3 scripts/check_repo.py`: keine Laufzeit-, Projekt- oder Zugangsdateien im Repository, keine übergroßen Dateien, saubere Zeilenenden und gültige relative Markdown-Verweise.
- `python3 scripts/check.py --metadata` prüft nur `VERSION`, den Changelog-Abschnitt und die automatischen README-Verweise; `--release` baut zusätzlich das ZIP probeweise.
- GitHub: neuer Hygiene- und Lint-Job (ruff, shellcheck), CodeQL für Python und JavaScript, Dependabot für GitHub Actions und npm. Der Release-Workflow verlangt, dass der Tag auf `main` liegt.
- Drei Shellcheck-Befunde behoben: maskierter Rückgabewert beim PATH-Export, ungenutzte Variable in `scripts/setup-pwa.sh` und ein abgesicherter `rm`-Pfad in `tools.sh`.

### English

- The README shows the current version automatically through a release badge and links `releases/latest`. The ZIP link uses the stable `wsc-local.zip` name, so a release no longer needs a documentation commit.
- Every release also uploads `wsc-local.zip` and `wsc-local-SHA256SUMS.txt` as stable names; the versioned files remain available.
- New repository check `python3 scripts/check_repo.py`: no runtime, project or credential files in the repository, no oversized files, clean line endings and valid relative Markdown links.
- `python3 scripts/check.py --metadata` validates only `VERSION`, the changelog section and the automatic README links; `--release` additionally builds the ZIP as a trial run.
- GitHub: a new hygiene and lint job (ruff, shellcheck), CodeQL for Python and JavaScript, and Dependabot for GitHub Actions and npm. The release workflow requires the tag to be on `main`.
- Fixed three shellcheck findings: masked exit status on a PATH export, an unused variable in `scripts/setup-pwa.sh`, and a guarded `rm` path in `tools.sh`.

**Geltungsbereich / Scope:** Die Workbench aktualisiert sich selbst, nicht die WoltLab-Suite. WSC 6.3 bleibt ein inoffizieller Entwicklungsbuild; native macOS-/Windows-Docker-Abnahmen bleiben gesonderte Plattformtests.

## 1.2.2 – 2026-10-29

### Deutsch

- Dokumentation korrigiert: 1.2.1 ist seit dem 29.10.2026 veröffentlicht. README, Screenshot-Dokumentation und Testprotokoll behaupten das nicht mehr fälschlich.
- `python3 scripts/check.py --release` prüft `VERSION`, den Changelog-Abschnitt und die Versionslinks beider README-Dateien, verlangt einen sauberen Commit und baut das Release-ZIP samt Dateikatalog und Prüfsummen probeweise.
- Das Dashboard erkennt, wenn die Programmdateien von der beim Start geladenen Version abweichen, nennt beide Werte und blockiert das automatische Update bis zum Neustart.
- Neue Regressionstests für die Release-Metadaten und die Laufzeitwarnung.

### English

- Corrected the documentation: 1.2.1 has been public since 29 October 2026. The README, screenshot documentation, and test notes no longer claim otherwise.
- `python3 scripts/check.py --release` validates `VERSION`, the changelog section, and the version links in both README files, requires a clean commit, and builds the release ZIP including manifest and checksums as a trial run.
- The dashboard detects when the program files differ from the version loaded at startup, names both values, and blocks automatic updates until it restarts.
- Added regression tests for the release metadata and the runtime warning.

**Geltungsbereich / Scope:** Die Workbench aktualisiert sich selbst, nicht die WoltLab-Suite. WSC 6.3 bleibt ein inoffizieller Entwicklungsbuild; native macOS-/Windows-Docker-Abnahmen bleiben gesonderte Plattformtests.

## 1.2.1 – 2026-10-29

### Deutsch

- Die Update-Sperre `var/update.lock` erkennt jetzt verwaiste Sperren nach einem Absturz oder Neustart, wiederverwendete Prozess-IDs und alte unvollständige Sperren. Eine tatsächlich laufende Sperre blockiert weiterhin.
- Formulargrenzen und Fokusring im hellen Modus erfüllen jetzt WCAG 1.4.11 (3:1). Der Dark Mode bleibt unverändert.
- Neue Arbeitsübergabe `AGENTS.md` und lokale Prüf-Harness `python3 scripts/check.py`; mit `--ui` laufen zusätzlich die Chromium-Tests.
- Zusätzliche Regressionstests für tote, laufende und alte Update-Sperren.

### English

- `var/update.lock` now recovers locks left by crashed or restarted updates, reused process IDs, and old incomplete locks. A genuinely running update still blocks.
- Light-mode form borders and focus rings now meet WCAG 1.4.11 (3:1); dark mode is unchanged.
- Added the `AGENTS.md` handoff and the local `python3 scripts/check.py` harness, with `--ui` to include Chromium tests.
- Added regression tests for dead, live, and old update locks.

**Geltungsbereich / Scope:** Die Workbench aktualisiert sich selbst, nicht die WoltLab-Suite. WSC 6.3 bleibt ein inoffizieller Entwicklungsbuild; native macOS-/Windows-Docker-Abnahmen bleiben gesonderte Plattformtests.

## 1.2.0 – 2026-10-28

### Deutsch

- Neue Update-Meldung und eigener Bereich **Updates** in deutscher und englischer Oberfläche; aktuelle Version im Dashboard-Fußbereich. Hintergrundprüfung mit Cache, manuelles erneutes Prüfen und Release-Hinweise.
- Automatische Workbench-Updates über Dashboard und `./wsc update`, wahlweise manuelle Anleitung. Git wird per Fast-forward aktualisiert; ZIP-Dateien werden anhand ihres Dateikatalogs ausgetauscht. Die erste Aktualisierung von 1.1.0 oder älter erfolgt noch manuell.
- Feste offizielle Release-Quelle, SHA-256- und Dateiprüfung, Schutz persönlicher Daten, lokaler Änderungen und kollidierender Dateien. Laufende Aufträge und gleichzeitig eintreffende Änderungen blockieren den Programmaustausch.
- Wiederherstellungsstand vor jedem Update, persistenter Fortschritt über den Dashboard-Neustart und Rückkehr zum alten Programm bei Schreib- oder Startfehlern. Zwischenzeitlich geänderte Dateien werden bei der Wiederherstellung geschützt.
- Neue GitHub-Release-Automation: stabiler Versions-Tag, Prüfungen des exakten Commits, Abgleich von VERSION und Changelog, ZIP mit Dateikatalog und Prüfsummen, Veröffentlichung erst nach erfolgreichen Tests.
- Zusätzliche Tests für ZIP und Git, Fehlerfälle, echte Dashboard-Neustarts, Wiederherstellung, Browser-Wiederverbindung und Paketbau. Erweiterte Anleitungen und aktuelle Screenshots.

### English

- Update notifications, a dedicated Updates page, release notes and a visible application version in both dashboard languages.
- Guided automatic application updates for Git and ZIP installations, with preview, confirmation and offline manual instructions. Users on 1.1.0 or earlier perform the first upgrade manually.
- Official stable release downloads, SHA-256 and managed-file verification, local-change and collision guards, and preserved project data and credentials.
- Recovery points, persistent progress across a real dashboard restart and automatic recovery after file or startup failures. Tests include a live browser update and a failed replacement followed by a verified restart of the old version.
- Tag-driven GitHub release automation tests the pinned commit and verifies the version before building and publishing archives, file manifests and checksums.

**Geltungsbereich / Scope:** Aktualisiert wird die Workbench, nicht die WoltLab-Suite. Das 6.3-Profil bleibt ein inoffizieller Entwicklungsbuild. Native Paketinstallationen und vollständige Docker-Abnahmen auf macOS/Windows bleiben gesonderte Zielsystemtests; die CI prüft portable Logik auf allen drei Systemen.

## 1.1.0 – 2026-10-28

- Neue WoltLab-Installationen übernehmen die gewählte Dashboard-Sprache für Suite-Standard und Adminbenutzer. CLI: Systemsprache bzw. `--language de|en`; gespeicherte Auswahl bei Wiederaufnahme. Sprachprüfung vor Freigabe. / New installations inherit the dashboard language, with CLI locale fallback, explicit override, and final language verification.
- ACP-Direktlogin über normale WoltLab-Anmeldung und kurz gültige Einmal-Übergabe; verständlicher Rückfall auf die manuelle Anmeldung bei geändertem Zugang oder Zwei-Faktor-Prüfung.
- Geführte Einrichtung fehlender Voraussetzungen im Systemterminal, per Dashboard oder nativem Linux-/macOS-/Windows-Einstieg; abschließende Systemprüfung statt pauschaler Erfolgsmeldung.
- DE/EN-Schalter mit Globus-Icon und gespeichertem Zustand. Zentrierte README-Galerien und erneuerte Screenshots in beiden Sprachen.
- Zusätzliche Tests für Anmeldesicherheit, Hintergrundendpunkte, Terminalübergabe, Sprachschalter und Installationsvorschau.

English: direct ACP login using a normal WoltLab session and a one-use handoff; guided prerequisite setup in the system terminal; globe language switch; centered screenshot galleries and additional regression coverage. Native macOS/Windows package installations still require device testing.

## 1.0.0 – 2026-10-28

Erste versionierte Veröffentlichung der neu konzipierten WoltLab Workbench.

### Deutsch

- Mehrere voneinander getrennte WoltLab-Projekte mit gemeinsamer CLI und lokalem Dashboard.
- Geführte Vorbereitung, prüfbare Adminzugänge und vollständige automatische WoltLab-Installation mit abschließender Website-/Admin-Prüfung.
- Profile ab WSC 5.5, Standard WSC 6.2 und optionaler inoffizieller WSC-6.3-Entwicklungsbuild; Nginx/PHP-FPM, Apache und optionale Dienste.
- Projektbezogene Portvergabe, lokale Geheimnisse, mkcert-HTTPS und Systemprüfung für Linux, macOS und Windows/WSL2.
- Zusammengehörige Datei-/Datenbanksicherungen, Wiederherstellung, Exportpakete, Recovery-Hilfe sowie geführte Domain-, Verzeichnis- und Umzugshinweise.
- Hintergrundvorgänge mit Wiederaufnahme nach Verbindungsabbruch oder Neuladen; Dialoge, lokale Font-Awesome-Free-Icons und direkte Theme-Auswahl.
- Deutsch als Standardsprache, gespeicherter Englisch-Umschalter, deutsch-/englischsprachige Dokumentation und aktuelle Screenshot-Galerien.
- Automatisierte Plattform-, HTTP-, CLI- und Browser-Regressionstests samt CI.

**Umstieg:** Der normale Einstieg führt jetzt in die Workbench. Bestehende Workbench-Daten liegen außerhalb des Repos. Der alte Einzel-Stack bleibt unter `--legacy` verfügbar; dessen rohe Datenbankablage wird nicht automatisch migriert.

**Geltungsbereich:** WSC 6.3 bleibt ein inoffizieller Entwicklungsbuild. Server-Exporte enthalten eine Anleitung statt eines SSH-Deployments. Domain-/Verzeichnisaktionen sichern und leiten an. Vollständige native macOS-/Windows-Docker-Abnahmen und weitere nicht ausgeführte Fälle stehen im [Testprotokoll](docs/user-test.md).

### English

- First versioned WoltLab Workbench release: isolated projects, shared CLI/dashboard, automatic installation, and actual website/admin verification.
- Curated WSC/PHP profiles, Nginx/PHP-FPM and Apache, local HTTPS, independent ports and secrets, and platform checks.
- Consistent backups/restores, export packages, official Recovery Tool integration, and guided migration/domain/directory workflows.
- Reconnectable background tasks, accessible dialogs, bundled Font Awesome Free icons, and System/Light/Dark icon controls.
- German default with a saved English dashboard option, matching READMEs, screenshot galleries, and automated regression checks.

**Migration:** Default entry points now launch the Workbench. The old single-instance stack is explicit under `--legacy`; raw database directories are not automatically migrated.

**Scope:** WSC 6.3 is an unofficial development build. Remote restore remains guided. See the [test notes](docs/user-test.md) for executed checks and platform limitations.
