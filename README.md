# wsc-local · WoltLab Workbench

**[Deutsch](README.md) · [English](README.en.md)**

Eine lokale Werkbank für die WoltLab Suite. Du installierst Foren auf deinem Rechner, startest und stoppst sie, sicherst sie und bereitest den Umzug auf einen Server vor. Das Dashboard im Browser und der Befehl `./wsc` steuern dieselben Projekte. Jedes Projekt hat eigene Dateien, eine eigene Datenbank, eigene Ports und eigene Zugangsdaten.

Die Oberfläche ist auf Deutsch. Englisch schaltest du im Dashboard um. Die Zahl im Versions-Badge ist die letzte Veröffentlichung.

[![Version](https://img.shields.io/github/v/release/benjarogit/wsc-local?sort=semver&label=Version)](https://github.com/benjarogit/wsc-local/releases/latest)
[![ZIP herunterladen](https://img.shields.io/badge/Download-ZIP-0969da)](https://github.com/benjarogit/wsc-local/releases/latest/download/wsc-local.zip)
![Linux](https://img.shields.io/badge/Linux-6e7781?logo=linux&logoColor=white)
![macOS](https://img.shields.io/badge/macOS-6e7781?logo=apple&logoColor=white)
![Windows über WSL2](https://img.shields.io/badge/Windows%20WSL2-6e7781?logo=windows&logoColor=white)

[Änderungen](CHANGELOG.md) · [Sicherheitsmeldungen](SECURITY.md)

## Starten

Zwei Wege: den Befehlsblock klonen oder das ZIP über den Download-Badge laden und entpacken. Danach in diesem Ordner arbeiten. Dort liegen auch die Windows-Starter. Jeder Befehlsblock hat auf GitHub einen eigenen Kopierknopf.

### Linux und macOS

```bash
git clone https://github.com/benjarogit/wsc-local.git
cd wsc-local
./setup.sh
```

`./setup.sh` prüft die Voraussetzungen, begleitet die einmalige HTTPS-Vertrauensstellung im Terminal und öffnet das Dashboard. Was noch fehlt, steht unter **Systemprüfung**.

Beim nächsten Mal nur noch starten. `./panel.sh` macht dasselbe.

```bash
./start.sh
```

Ohne Browserfenster:

```bash
./start.sh --no-open
```

Anderer Dashboard-Port:

```bash
./start.sh --port 9199
```

Adresse im Browser:

```text
http://127.0.0.1:9099/
```

### Windows

1. [WSL2](https://learn.microsoft.com/windows/wsl/install) mit einer Linux-Distribution einrichten.
2. Docker Desktop starten, **Linux-Container** verwenden und die WSL-Integration für diese Distribution aktivieren.
3. Python und mkcert in WSL installieren. mkcert zusätzlich unter Windows installieren, damit der Windows-Browser derselben lokalen Zertifizierungsstelle vertraut.
4. Repository klonen und **`Start-wsc-local.cmd` doppelklicken**, oder im WSL-Terminal `./setup.sh` ausführen.

Bei mehreren Distributionen:

```powershell
Start-wsc-local.ps1 -Distribution Ubuntu
```

[Details und Befehle](docs/platforms.md#windows-mit-wsl2)

<details>
<summary><strong>Welche Programme einmalig gebraucht werden</strong></summary>

Linux und macOS:

```bash
bash ./setup.sh --install-deps
```

Windows, in PowerShell:

```powershell
Start-wsc-local.ps1 -InstallDependencies
```

Oder `Install-wsc-local.cmd` doppelklicken. Danach den normalen Starter öffnen. Läuft das Dashboard schon, bietet **Systemprüfung → Fehlendes einrichten** denselben Ablauf mit Vorschau an.

Die Einrichtung installiert fehlende Pakete und richtet lokales HTTPS im Systemterminal ein. Linux verwendet apt, dnf oder pacman, macOS Homebrew, Windows winget und WSL2. Systempasswörter gibst du nur im Terminal oder im Dialog des Betriebssystems ein. WSL-Ersteinrichtung, Docker-Desktop-Freigabe, Neustart oder erneutes Anmelden können nötig bleiben. Eine vorhandene Docker-Installation wird nicht ersetzt. Bei einem Konflikt nennt die Systemprüfung den nächsten Schritt. [Plattformen und Grenzen](docs/platforms.md)

Selbst installieren geht auch:

| Programm | Wofür |
|---|---|
| Python 3.10 oder neuer | Dashboard und Kommando `./wsc` |
| Docker mit Docker Compose, Linux-Container, vom aktuellen Benutzer erreichbar | Webserver, PHP und Datenbank |
| mkcert, unter Linux gegebenenfalls NSS für den Browser | vertrauenswürdiges lokales HTTPS |
| Internet | Container-Images und der Core-Download. Ein eigenes Installations-ZIP geht ebenfalls |

Die [Plattform-Anleitung](docs/platforms.md) beschreibt Linux, macOS und Windows/WSL2 einschließlich der Zertifikatsfreigabe. Node.js brauchst du nur für die Entwicklungstests.

</details>

## Drei Schritte im Dashboard

| Schritt | Was du tust | Was du danach hast |
|---|---|---|
| 1. Vorbereiten | **Neues Projekt:** Name und Suite-Version wählen, dann die erzeugten Zugangsdaten ansehen. | Eine vorbereitete Installation, noch ohne fertige Website |
| 2. Einrichten | **Einrichten** klicken und warten. | Eine lokale Website |
| 3. Anmelden | **ACP öffnen** klicken. | Du bist in der Administration |

Du klickst den WoltLab-Installer nicht selbst durch. Ein Spinner zeigt den Fortschritt. Lädst du die Seite neu, verbindet sie sich wieder mit dem laufenden Vorgang.

<details>
<summary><strong>Was beim Einrichten genau passiert</strong></summary>

1. **Projekt vorbereiten:** Name, Suite-Version und Quelle wählen. Nginx/PHP-FPM mit MariaDB ist der Standard. Apache, passende PHP-Profile, MySQL 8.0 oder 8.4 und eigene Adminwerte stehen unter den optionalen Einstellungen. Bei WoltLab 6.3 unterstützt das Erstellungsformular MariaDB oder MySQL 8.4. Bestehende MySQL-8.0-Projekte behalten ihr Profil. Bei unbekanntem Datenbankprofil verhindert WSC Lokal den Start mit einem falschen Datenbankserver.
2. **Sprache und Login-Daten prüfen:** Oben DE oder EN wählen; diese Sprache übernimmt die Suite bei der Einrichtung. Den sicher erzeugten Adminzugang ansehen und bei Bedarf Name, E-Mail und Passwort ändern.
3. **Einrichten:** Die Workbench startet die Umgebung, richtet HTTPS ein und installiert WoltLab vollständig. Website, Ressourcen und tatsächliche Admin-Anmeldung werden geprüft. Danach öffnest du die Website oder meldest dich über **ACP öffnen** direkt in der Administration an.

Es gibt keine manuelle WoltLab-Installer-Klickstrecke. Spinner und Arbeitsschritte zeigen den Fortschritt. Nach Neuladen verbindet sich die Oberfläche wieder mit laufenden Vorgängen – auch wenn die erste Startantwort verloren gegangen ist.

</details>

<a href="docs/screenshots/home-de.png"><img src="docs/screenshots/home-de.png" alt="wsc-local: erster Start ohne Projekte mit geführtem Einstieg" width="1100"></a>

<p align="center">Vorschau anklicken, um den Screenshot groß zu öffnen.</p>

<details>
<summary><strong>Alle Bildschirme</strong></summary>

<table align="center">
  <tr>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/create-de.png" title="Projekt vorbereiten"><img src="docs/screenshots/create-de.png" alt="Projekt vorbereiten" width="160"><br><sub>Projekt vorbereiten</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/advanced-de.png" title="Erweiterte Einstellungen"><img src="docs/screenshots/advanced-de.png" alt="Erweiterte Einstellungen" width="160"><br><sub>Erweiterte Einstellungen</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/installing-de.png" title="Automatische Einrichtung"><img src="docs/screenshots/installing-de.png" alt="Automatische Einrichtung" width="160"><br><sub>Automatische Einrichtung</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/overview-de.png" title="Projektübersicht"><img src="docs/screenshots/overview-de.png" alt="Projektübersicht" width="160"><br><sub>Projektübersicht</sub></a></td>
  </tr>
  <tr>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/credentials-de.png" title="Zugangsdaten – verborgen"><img src="docs/screenshots/credentials-de.png" alt="Zugangsdaten – verborgen" width="160"><br><sub>Zugangsdaten – verborgen</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/services-de.png" title="Dienste und Logs"><img src="docs/screenshots/services-de.png" alt="Dienste und Logs" width="160"><br><sub>Dienste und Logs</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/backups-de.png" title="Sicherungen und Export"><img src="docs/screenshots/backups-de.png" alt="Sicherungen und Export" width="160"><br><sub>Sicherungen und Export</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/tools-de.png" title="WoltLab-Werkzeuge"><img src="docs/screenshots/tools-de.png" alt="WoltLab-Werkzeuge" width="160"><br><sub>WoltLab-Werkzeuge</sub></a></td>
  </tr>
  <tr>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/system-de.png" title="Systemprüfung"><img src="docs/screenshots/system-de.png" alt="Systemprüfung" width="160"><br><sub>Systemprüfung</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/help-de.png" title="Hilfe und Einstieg"><img src="docs/screenshots/help-de.png" alt="Hilfe und Einstieg" width="160"><br><sub>Hilfe und Einstieg</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/migration-de.png" title="Umzugsdialog"><img src="docs/screenshots/migration-de.png" alt="Umzugsdialog" width="160"><br><sub>Umzugsdialog</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/dark-de.png" title="Dark Mode"><img src="docs/screenshots/dark-de.png" alt="Dark Mode" width="160"><br><sub>Dark Mode</sub></a></td>
  </tr>
  <tr>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/setup-language-de.png" title="Installationssprache"><img src="docs/screenshots/setup-language-de.png" alt="Installationssprache" width="160"><br><sub>Installationssprache</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/acp-de.png" title="Direkt im ACP"><img src="docs/screenshots/acp-de.png" alt="Direkt im ACP" width="160"><br><sub>Direkt im ACP</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/prerequisites-de.png" title="Voraussetzungen (Beispiel)"><img src="docs/screenshots/prerequisites-de.png" alt="Voraussetzungen (Beispiel)" width="160"><br><sub>Voraussetzungen (Beispiel)</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/mobile-de.png" title="Mobile Ansicht"><img src="docs/screenshots/mobile-de.png" alt="Mobile Ansicht" height="110"><br><sub>Mobile Ansicht</sub></a></td>
  </tr>
  <tr>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/updates-de.png" title="Update-Übersicht (Beispiel)"><img src="docs/screenshots/updates-de.png" alt="Update-Übersicht (Beispiel)" width="160"><br><sub>Update-Übersicht (Beispiel)</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/update-confirm-de.png" title="Update bestätigen"><img src="docs/screenshots/update-confirm-de.png" alt="Update bestätigen" width="160"><br><sub>Update bestätigen</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/update-guide-de.png" title="Update-Anleitung"><img src="docs/screenshots/update-guide-de.png" alt="Update-Anleitung" width="160"><br><sub>Update-Anleitung</sub></a></td>
    <td align="center" valign="top" width="25%"><a href="docs/screenshots/update-progress-de.png" title="Update-Fortschritt"><img src="docs/screenshots/update-progress-de.png" alt="Update-Fortschritt" width="160"><br><sub>Update-Fortschritt</sub></a></td>
  </tr>
</table>

Die Bilder zeigen die Workbench mit echten lokalen WoltLab-Testprojekten. Passwörter bleiben verborgen. Die veröffentlichte Version steht im Badge oben, nicht in den Bildern. Zwei Aufnahmen sind Beispiele: die Systemprüfung mit fehlender HTTPS-Freigabe und ein Update-Dialog. Die Versionsnummer in diesem Dialog ist ein Beispiel und nicht die installierte Version. [Aufnahmen und Ablauf](docs/screenshots/README.md)

</details>

## Bereiche im Dashboard

| Bereich | Wofür |
|---|---|
| Projektkarte | Zustand, Website öffnen, Administration, Start und Stopp, die Liste der installierten Pakete und Styles, und der optionale Buffer Pool |
| Verwalten | Übersicht, Zugangsdaten, Dienste, Sicherungen, Werkzeuge |
| Systemprüfung | Fehlt Python, Docker oder die lokale HTTPS-Freigabe, steht hier der nächste Schritt |
| Updates | Neue Workbench-Version prüfen und installieren. Das Forum selbst wird dabei nicht aktualisiert |
| Hilfe | Kurzer Einstieg in derselben Oberfläche |

Informationssymbole öffnen Erklärungen. Bestätigungen erscheinen in Dialogen mit Abbrechen und Tastaturbedienung. [Werkzeuge und Umzug im Detail](docs/tools.md)

<details>
<summary><strong>Projekte, Zugangsdaten, Dienste</strong></summary>

- **ACP öffnen:** Meldet dich mit dem gespeicherten Adminzugang direkt in der Administration an. Die Sitzung wird über eine kurz gültige Einmal-Übergabe übertragen; Passwörter stehen nicht in URLs. Bei geändertem Passwort oder Zwei-Faktor-Anmeldung bietet der Dialog die normale ACP-Anmeldung an.
- **Zugangsdaten:** Anzeigen und Kopieren von Admin- und getrennten Datenbankdaten. Passwörter bleiben zunächst verborgen. Nach der Installation änderst du den Adminzugang in WoltLab.
- **Dienste:** Status und Logs von Webserver, PHP und Datenbank. Den optionalen Mailpit-Testdienst schaltest du separat ein. Für Test-E-Mails in WoltLab, ohne Anmeldung:

```text
mail:1025
```

- **Sicherungen:** Dateisystem und Datenbank gemeinsam sichern, Prüfsummen kontrollieren und einen Stand wiederherstellen. Vor dem Restore wird der aktuelle Stand gesichert. Unter Linux verwendet die Workbench für Website-Dateien Copy-on-Write, soweit das Dateisystem es unterstützt. Andernfalls erstellt sie eine gewöhnliche Kopie. Vor dem Kopieren eines lokalen Snapshots meldet der Befehl die geschätzte Größe einer vollständigen Kopie und den freien Platz am Ziel. Die Schätzung umfasst den Datenbank-Dump und basiert auf den logischen Dateigrößen. Scheitert der anschließende Projektstart, meldet die Workbench den Pfad zur fertigen Sicherung und den Startfehler.
- **Vor dem Sichern und Wiederherstellen** den Mail-Testdienst stoppen und das Projekt vollständig starten oder stoppen. Neue lokale Sicherungen enthalten das Datenbankprofil. Weicht es oder die Suite-Version vom Ziel ab, bricht die Wiederherstellung vor dem ersten Dienstwechsel ab. Bei alten Sicherungen ohne Profil bitte die Datenbank selbst abgleichen.
- **Export und Serverumzug:** Ein Paket mit Dateien, SQL-Dump, Projektkonfiguration, Prüfsummen und Importanleitung erstellen und herunterladen. **Serverumzug vorbereiten** ergänzt die Erklärung für den Zielserver und verwendet dasselbe Exportformat. Das Einspielen auf dem Server ist geführt; SSH-Deployments sind nicht enthalten.
- **WoltLab-Werkzeuge:** Diagnose, Uploadlimits mit Änderungsvorschau, offizielles Recovery Tool und dessen Entfernung. Domain- und Verzeichniswerkzeuge erstellen eine Sicherung und öffnen die Anleitung; sie ändern App-Pfade oder Datenbankwerte nicht automatisch.
- **Eigener Code (optional):** Unter Werkzeuge ein lokales Git nur für Pakete und Styles anlegen, Arbeitskopien für weitere Agenten-Fenster und wahlweise ein privates GitHub-Repository `wsc-<projekt>` verbinden. Die laufende Installation und Zugangsdaten bleiben außerhalb. Fehlen Git oder die GitHub-CLI, zeigt ein Dialog den Befehl für das System. Die Workbench installiert sie nicht selbst. Die Anmeldung auf github.com fragt deine Zugangsdaten ab. Das Dashboard speichert kein Passwort und kein Token. Das Informationssymbol erklärt die Schritte. Beim Projekt-Löschen bleibt ein verknüpftes GitHub-Repository bestehen.
- **Entfernen:** Projektdateien, Datenbank, Container, Netzwerke und lokale Zugangsdaten nach Bestätigung des Projektnamens entfernen. Gemeinsame Basisimages, Download-Caches und die lokale CA bleiben erhalten.

</details>

<details>
<summary><strong>Sprache und Hell oder Dunkel</strong></summary>

**Deutsch ist der Standard**, unabhängig von der Browsersprache. Über den **DE/EN-Schalter mit Globus-Icon** oben wechselst du die Dashboard-Sprache; die Auswahl bleibt in diesem Browser gespeichert. Die aktuellen Projektbereiche werden beim Wechsel wieder geöffnet. CLI-Ausgaben und technische Dienstprotokolle bleiben in ihrer Originalsprache.

Bei **Einrichten** übernimmt eine neue WoltLab-Installation die aktuelle Dashboard-Sprache für die Suite-Standardsprache und den ersten Adminbenutzer. Ein Sprachwechsel während der laufenden Einrichtung ändert diese Auswahl nicht mehr. Bereits installierte Websites bleiben unverändert. Die CLI verwendet die Systemsprache (`LC_ALL`, `LC_MESSAGES`, `LANG`; Englisch → EN, sonst Deutsch) oder eine explizite Wahl. Bei einer Wiederaufnahme bleibt die gespeicherte Auswahl erhalten.

```bash
./wsc install mein-forum --language en
```

Monitor, Sonne und Mond wählen **System, Hell oder Dunkel** direkt aus. Der aktive Modus ist markiert; System folgt der Geräteeinstellung. Die Darstellung ändert die Workbench, nicht das Design deiner WoltLab-Website.

</details>

<details>
<summary><strong>Welche WoltLab-Version</strong></summary>

Die Profile orientieren sich am [offiziellen WoltLab-Handbuch](https://manual.woltlab.com/de/php-compatibility/). Alpha und Legacy erfordern eine bewusste Bestätigung.

| Profil | Badge | Was du bekommst |
|---|---|---|
| WSC 6.2 | ![Standard](https://img.shields.io/badge/Standard-2da44e) | Core 6.2.8 automatisch, mit SHA-256-Prüfung, oder eigenes ZIP. PHP 8.4 und lokales HTTPS |
| WSC 6.3 | ![inoffiziell](https://img.shields.io/badge/inoffiziell-bf8700) | Entwicklungsbuild aus [YoureCom/wsc-63-testbuilds](https://github.com/YoureCom/wsc-63-testbuilds), gebaut aus WoltLab/WCF. Das Profil setzt mindestens PHP 8.4.28 voraus. Im Dashboard stehen PHP 8.5 (Standard) und 8.6 für lokale Tests mit HTTPS zur Wahl. |
| WSC 5.5, 6.0, 6.1 | ![eigenes ZIP](https://img.shields.io/badge/eigenes_ZIP-6e7781) | Ein passendes Installations-ZIP von dir. Die Profile sind als Legacy gekennzeichnet |

Eigene ZIPs wählst du direkt im Dashboard aus, maximal 256 MiB und mit `install.php`. Lizenzpflichtige Anwendungen benötigen dein eigenes geeignetes Archiv und eine passende WoltLab-Lizenz. Der freie Core benötigt beim lokalen Setup keine Lizenzzugangsdaten.

Die geprüften WSC-6.2/6.3-Dateien benötigen eine gezielte Korrektur für lokale Ports. Die Workbench ersetzt ausschließlich den exakt erkannten Codeblock und dokumentiert Originaldatei sowie Prüfsummen unter `config/compatibility/`. Nach WoltLab-Updates muss diese Kompatibilität erneut geprüft werden.

</details>

<details>
<summary><strong>Dieselben Aufgaben in der Kommandozeile</strong></summary>

Version und Systemprüfung:

```bash
./wsc --version
./wsc check
```

Projekt anlegen und installieren. `mein-forum` ist der Beispielname:

```bash
./wsc create mein-forum --download-core
./wsc install mein-forum
```

Alltag:

```bash
./wsc list
./wsc start mein-forum
./wsc stop mein-forum
./wsc status mein-forum
```

Logs und Diagnose:

```bash
./wsc logs mein-forum --service database
./wsc doctor mein-forum
```

Sicherung und Export:

```bash
./wsc snapshot mein-forum
./wsc snapshots mein-forum
./wsc export mein-forum
```

Wiederherstellen. `PFAD_ZUR_SICHERUNG` durch den echten Pfad ersetzen:

```bash
./wsc restore mein-forum PFAD_ZUR_SICHERUNG
```

Entfernen fragt den Projektnamen ab und löscht dieses Projekt:

```bash
./wsc remove mein-forum
```

Ein unter **Übersicht** heruntergeladenes Projektprofil enthält nur Suite-, PHP-, Webserver- und Datenbankauswahl, ohne Passwörter und lokale Ports:

```bash
./wsc create zweites-projekt --profile mein-forum.wsc-local.json --download-core
```

Das neue Projekt bekommt eigene Zugangsdaten und Ports. Das Profil enthält keine Website-Dateien oder Datenbankinhalte; dafür dienen Sicherung und Export.

</details>

<details>
<summary><strong>Wo Dateien, Passwörter und HTTPS liegen</strong></summary>

Projekte und Geheimnisse liegen getrennt. Unter Windows gelten die Pfade innerhalb von WSL. `WSC_LOCAL_HOME` und `XDG_CONFIG_HOME` ändern sie.

```text
~/.local/share/wsc-local/projects/
~/.config/wsc-local/secrets/
```

Das Dashboard und veröffentlichte Containerports binden an Loopback. Lokales HTTPS nutzt mkcert. Let's Encrypt ist für öffentliche Domains am Zielserver vorgesehen, nicht für `localhost`.

Exporte entfernen Workbench-eigene lokale Datenbankzugangsdaten aus `config.inc.php` und enthalten keine lokale `.env` oder TLS-Schlüssel. WoltLab-Inhalte und dessen Datenbank bleiben Bestandteil des Pakets; behandle es wie eine vollständige Datensicherung. Temporäre Recovery- und Authentifizierungsdateien sind ausgeschlossen.

```bash
./wsc import QUELLE projektname
```

Der Befehl erkennt ältere wsc-local-Dateien, alte Snapshots und Workbench-Exportpakete. Alte rohe Datenbankordner werden nicht zwischen Datenbankprofilen kopiert; ein vollständiger Stand benötigt einen passenden Dump bzw. Export. [Teststand und Grenzen](docs/user-test.md)

</details>

<details>
<summary><strong>Die Workbench selbst aktualisieren</strong></summary>

Ab **1.2.0** meldet die Workbench neue stabile Releases direkt im Dashboard. Unter **Updates** kannst du nach Vorschau automatisch aktualisieren oder die manuelle Anleitung öffnen. Git- und ZIP-Installationen werden erkannt. Prüfsummen, Schutz lokaler Änderungen, Wiederherstellungsstand und automatischer Dashboard-Neustart gehören zum Ablauf; WoltLab-Projekte und Zugangsdaten bleiben erhalten.

Neue Version suchen:

```bash
./wsc update --check
```

Nach Vorschau und Bestätigung installieren:

```bash
./wsc update
```

Wahlweise selbst aktualisieren:

```bash
./wsc update --guide
```

**Von 1.1.0 oder älter**, einmalig:

```bash
git pull --ff-only
./start.sh
```

Bei einer ZIP-Installation die Programmdateien nach Anleitung in den bestehenden Ordner übernehmen und persönliche Daten erhalten. Danach steht die Updatefunktion für kommende Releases bereit. [Update, Konflikte und Wiederherstellung im Detail](docs/updating.md)

**Releases entstehen automatisch:** Ein neuer Versions-Tag startet die GitHub-Prüfungen; nach deren Erfolg veröffentlicht der Workflow ZIP und SHA-256-Prüfsumme. Die Version steht oben in dieser README und im Dashboard-Fußbereich.

Der frühere Einzel-Stack ist ausdrücklich über `./setup.sh --legacy` und `./start.sh --legacy` verfügbar. `tools.sh` und `reset.sh` gehören zu diesem alten Stack; für Workbench-Projekte verwende das Dashboard beziehungsweise `./wsc`.

</details>

<details>
<summary><strong>Prüfungen und Herkunft</strong></summary>

Der Reihe nach, nur wenn du die Workbench selbst prüfst:

```bash
python3 -m unittest discover -s tests -v
npm ci
npx playwright install chromium
npm run test:ui
```

Für die lokale Kurzprüfung gibt es `python3 scripts/check.py`; mit `--ui` laufen zusätzlich die Chromium-Tests, mit `--release` werden Release-Metadaten und das ZIP probeweise geprüft, mit `--metadata` nur die Versionsangaben. `python3 scripts/check_repo.py` prüft die Repository-Sauberkeit. Die CI bleibt maßgeblich und prüft portable Logik auf Linux, macOS und Windows sowie Browserabläufe mit isolierten API-Antworten. Echte WoltLab-/Docker-Installationen wurden lokal unter Linux geprüft. Vollständige Docker-/Browser-Abnahmen auf macOS und Windows/WSL2 sind gesonderte Plattformtests. [Ausführliches Testprotokoll](docs/user-test.md)

[wsc-dockerized](https://github.com/SoftCreatRMedia/wsc-dockerized) liefert WoltLab-spezifische Anregungen; [DDEV](https://github.com/ddev/ddev) projektbezogene Konfiguration; [Lando](https://docs.lando.dev/plugins/) Profile und optionale Dienste; [XAMPP](https://github.com/ApacheFriends/xampp-control-windows) direkte Dienststeuerung. Die Workbench bleibt ausschließlich auf WoltLab ausgerichtet. Font Awesome Free ist lokal samt [Lizenz und Quellen](panel/vendor/fontawesome/) eingebunden.

[Produktgrundsätze](docs/product.md) · [Änderungen und Release-Hinweise](CHANGELOG.md) · [Sicherheitsmeldungen](SECURITY.md) · [GitHub-Releases](https://github.com/benjarogit/wsc-local/releases)

</details>
