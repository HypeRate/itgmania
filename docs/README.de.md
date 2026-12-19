# HypeRate für ITGmania · v0.7.1

Live-Herzfrequenz als eigenständiges Lua-Modul für **Simply Love 5.9 / ITGmania 1.3 oder neuer**. Nutzer geben nur ihre HypeRate-ID ein. Der Anwendungsschlüssel ist bereits enthalten. Das Spiel zeigt eine eigene Banderole mit großem Puls in der Simply-Love-Schrift „Wendy“, Empfangsstatus, 30-Sekunden-Änderung und 60-Sekunden-Verlauf. Das Spielmodul braucht kein Begleitprogramm, keinen Engine-Build und keine Änderungen an bestehenden Theme-Skripten. Optional enthält das Paket ein weiteres Pulsband als separate Browserquelle für Aufnahme und Stream.

## Installation ohne Python

1. Den passenden eigenständigen Installer von [GitHub Releases](https://github.com/HypeRate/itgmania/releases/latest) herunterladen:

   | System | Paket |
   | --- | --- |
   | Windows x64 | `…-Windows-x64.exe` doppelklicken |
   | Mac mit Apple Silicon | `…-macOS-arm64.dmg` öffnen, App nach Programme ziehen und starten |
   | Mac mit Intel | `…-macOS-x64.dmg` öffnen, App nach Programme ziehen und starten |
   | Linux x86_64 | `…-Linux-x86_64.AppImage` in den Dateieigenschaften ausführbar machen und doppelklicken |

2. ITGmania einmal starten und anschließend schließen. Im HypeRate-Fenster den Spielordner mit `Themes` auswählen, am Mac die `.app`. Übliche Pfade werden automatisch erkannt. Bei Bedarf kann ein eigener Datenordner gewählt werden.
3. **Install / Update** anklicken. Das Fenster zeigt Ergebnis und Backupordner. Python und die grafische Oberfläche sind bereits im Download enthalten.
4. ITGmania starten, im Hauptmenü **F8** drücken und die HypeRate-ID eingeben. Groß-/Kleinschreibung bleibt erhalten. Mit **Enter** bestätigen.

Im selben Fenster stehen **Uninstall** und **Start OBS pulse band** bereit. Die gewählten Ordner werden für den nächsten Start gespeichert. Der Windows-Installer ist unsigniert; die Mac-App ist ad-hoc signiert, aber nicht Apple-notarisiert. Eine Freigabe beim ersten Öffnen kann erforderlich sein: [Apples Anleitung](https://support.apple.com/de-de/102445). Linux benötigt ein grafisches x86_64-System mit glibc 2.35+ und X11/XWayland; bei fehlendem FUSE unterstützt das AppImage auch `--appimage-extract-and-run`.

Das ZIP mit den bisherigen `.cmd`-, `.command`- und `.sh`-Startern bleibt optional für die Installation aus dem Quellcode verfügbar; **nur diese Skriptvariante** benötigt Python 3.9+. Die eigenständigen Downloads benötigen keine Python-Installation. Details zu Skriptaufrufen und Builds stehen in der [englischen Anleitung](../README.md#quick-start).

Je nach macOS-Tastatureinstellung ist zusätzlich die **Fn**-Taste nötig. Die ID ist die HypeRate-Geräte-/Session-ID, keine komplette Widget-URL. Die HypeRate-App muss laufend senden.

Standard-Datenordner: Windows `%APPDATA%\ITGmania`, macOS `~/Library/Application Support/ITGmania`, Linux `~/.itgmania`. Ein vorhandenes `Portable.ini` wird erkannt: Dann werden `Save` und `Themes` direkt im Spielordner verwendet, am Mac neben der `.app`. Der Installer legt selbst kein `Portable.ini` an. Portable Installationen müssen für den Benutzer beschreibbar sein; ohne Administratorrechte ausführen.

Bei der Python-Skriptvariante lassen sich eigene Pfade mit `--game-dir "/pfad/zum/spiel"` und optional `--data-dir "/pfad/zu/benutzerdaten"` angeben. Unter Windows `py -3` statt `python3` verwenden. Bei portablen Installationen den Spielordner bei Installation, Deinstallation und OBS-Start stets angeben oder im interaktiven Starter auswählen.

Der Installer legt sechs Lua-Dateien ab, hier am Beispiel macOS:

```text
~/Library/Application Support/ITGmania/
  Themes/Simply Love/Modules/
    HypeRate.lua
    HypeRate/
      client.lua
      settings.lua
      config.lua
      history.lua
      viewport.lua
```

ITGmania führt auf macOS die Theme-Dateien im Benutzerordner mit den mitgelieferten Ressourcen zusammen. Das bestehende Simply-Love-Theme bleibt aktiv; eine vollständige Kopie des Themes ist nicht nötig. Das App-Bundle wird nicht verändert.

Zusätzlich ergänzt der Installer `app.hyperate.io` in `Save/Preferences.ini` unter `HttpAllowHosts`. Bestehende Freigaben bleiben erhalten. Vorherige Dateien werden unter `Save/HypeRateAddonBackups/` gesichert. Änderungen an lokal angepassten Moduldateien werden nicht überschrieben.

Erneutes Ausführen installiert ein Modul-Update. ID und die bereichsspezifischen Kompaktpositionen bleiben erhalten. Version 0.5 ordnet die Banderole in zwei Zeilen an und rückt den Infoblock nach rechts ein. Beim Wechsel von 0.4 wird die bisherige Höhe einmal im Verhältnis 44/64 verkleinert; die alte Standardhöhe 64 wird dadurch zu 44. Über F9 und B kann zur Kompaktansicht gewechselt werden. Beim Update von 0.1 werden die bisherigen globalen Koordinaten durch automatische Kompaktpositionen ersetzt. Die vorherige `HypeRate.json` wird beim Installieren gesichert. Benutzerordner, Themes und Save-Dateien beim Aktualisieren des Spiels beibehalten; die neue Theme-Version muss weiterhin das Simply-Love-Modulsystem unterstützen.

## Bedienung

| Taste | Funktion |
| --- | --- |
| F8 | HypeRate-ID ändern; leere Eingabe deaktiviert den Empfang |
| F9 | Anzeige bearbeiten |
| B | Im Bearbeitungsmodus zwischen Banderole und Kompaktansicht wechseln |
| Tab | In der Kompaktansicht zwischen Hauptmenü, Auswahl, Gameplay und Ergebnis wechseln |
| Links / Rechts | Im Banderolenmodus den Infoblock einrücken; im Kompaktmodus die Anzeige bewegen |
| Hoch / Runter | Kompaktanzeige im Bearbeitungsmodus bewegen |
| + / - | Höhe der Banderole bzw. Größe der Kompaktanzeige ändern |
| R | Standardhöhe und Einzug der Banderole bzw. automatische Kompaktposition wiederherstellen |
| Enter oder F9 | Position speichern |
| Esc | Positionsänderung verwerfen / ID-Eingabe abbrechen |

F8 und F9 stehen im Hauptmenü, bei der Song-/Kursauswahl und auf den unterstützten Ergebnisbildschirmen zur Verfügung. Während des Spielens bleiben diese Eingriffe gesperrt. Die Banderole hat für alle Bereiche dieselbe Höhe und denselben Einzug. In der Kompaktansicht lässt sich mit Tab das Gameplay-Layout vom Menü aus bearbeiten und vorab ansehen. Esc verwirft alle Änderungen der aktuellen Bearbeitung, einschließlich Ansicht, Höhe, Einzug und bereichsspezifischer Positionen.

Die **Banderole** reserviert einen eigenen Streifen über der Spielansicht. Sie hat zwei Zeilen: Beschriftung und Verbindungsstatus oben, Herz, Pulswert und 30-Sekunden-Änderung darunter. Rechts stehen Kurvenbeschriftung und Skala ebenfalls in der oberen Zeile, die Verlaufskurve in der unteren. Sie nutzt die im Theme vorhandene Wendy-Schrift; es werden keine Fontdateien kopiert. Die Standardhöhe beträgt 44 der 480 logischen Bildpunkte und ist von 36 bis 60 einstellbar. Der Infoblock startet mit 76 Einheiten Abstand vom linken Rand; Links/Rechts im F9-Modus verändert diesen Einzug zwischen 16 und 160. Die Spielansicht nutzt darunter die volle Bildschirmbreite ohne seitliche Balken. Für den Platz der Banderole wird die Darstellung nur in der Höhe verkleinert; Lebensleisten, Songtitel und Pfeile bleiben sichtbar. Spiellogik, Timing und Benutzereinstellungen zur Bildschirmauflösung werden nicht verändert. Die Darstellung lässt sich im Bearbeitungsmodus sofort auf Kompakt zurückstellen.

Die alternative **Kompaktanzeige** sitzt im Hauptmenü links oben. In Auswahl und Ergebnis passt sie in die 32 Einheiten hohe Kopfzeile zwischen Uhr und Spielmodus. Im Gameplay nutzt sie bei Einzelspiel die freie Spielerseite; bei zwei Spielern oder Double die mittlere Lücke unter der Song-BPM-Anzeige. Die vier Bereiche haben getrennte gespeicherte Positionen. Im automatischen Modus passt sich die Position an das Seitenverhältnis und die Spielerbelegung an. Die Tastenhinweise erscheinen nur im Hauptmenü und im Bearbeitungsmodus.

Der Spielverlauf sammelt ausschließlich echte empfangene Messungen, maximal eine pro Sekunde. Nach 30 Sekunden wird die Änderung berechnet. Bei unregelmäßiger Übertragung wird der Vergleichswert am 30-Sekunden-Zeitpunkt zwischen zwei benachbarten Messungen interpoliert. Lücken über 15 Sekunden werden weder in der Kurve noch im Vergleich überbrückt. Die beschriftete Kurvenskala passt sich dem sichtbaren BPM-Bereich an. Es gibt keine pauschalen Belastungszonen oder EKG-Simulation. Neustart und ID-Wechsel beginnen den Verlauf neu.

Die Texte folgen der Theme-Sprache: Deutsch bei `de`, sonst Englisch.

## Verbindungsstatus

| Anzeige | Bedeutung |
| --- | --- |
| ID eingeben / Enter ID | Kein Kanal konfiguriert; F8 öffnet die Eingabe |
| Verbinde / Connecting | Verbindungsaufbau |
| Anmeldung / Joining | Socket offen; Kanalbeitritt läuft |
| Warte auf Puls / Waiting for pulse | Kanalbeitritt bestätigt; bisher kein gültiger Puls empfangen |
| Live | Aktueller Puls empfangen |
| Kein aktueller Puls / No recent pulse | Seit 15 Sekunden keine neue gültige Messung; der alte Wert wird entfernt |
| Offline | Verbindung unterbrochen; erneuter Versuch mit 2 bis maximal 30 Sekunden Abstand |
| Zugriff abgelehnt / Access rejected | Kanalbeitritt abgelehnt; das Modul versucht es erneut |
| Host nicht freigegeben / Host not allowed | Netzwerk deaktiviert oder HypeRate-Host fehlt in der Freigabeliste; nach Korrektur neu starten |

„Waiting for pulse“ bestätigt nur die Anmeldung am Kanal. Es bestätigt nicht, dass die Uhr tatsächlich unter dieser ID sendet. HypeRate-ID und Sendeverbindung prüfen, wenn der Status stehen bleibt. Der Key kann serverseitig gesperrt oder noch nicht aktiviert sein; ein offener Socket allein beweist keinen Datenempfang.

## Manuelle Installation

Den Inhalt von `addon/Modules/` in den `Modules`-Ordner der **aktiven Simply-Love-Installation** kopieren. Keine bestehenden Theme-Dateien ersetzen. Das Spiel muss geschlossen sein.

In der vom Spiel verwendeten `Save/Preferences.ini` die bestehende Liste erweitern, beispielsweise:

```ini
[Options]
HttpEnabled=1
HttpAllowHosts=*.groovestats.com,*.itgmania.com,app.hyperate.io
```

Eigene vorhandene Hosts zusätzlich beibehalten. Die Freigabe lässt sich absichtlich nicht aus dem Theme heraus ändern. Danach ITGmania neu starten und F8 drücken. Der Python-Installer unterstützt Windows, Linux und macOS einschließlich portabler Installationen. Automatische Tests prüfen Installation und lokalen HTTP-Dienst auf allen drei Systemen; der tatsächliche Spielbetrieb wurde bisher nur am Mac geprüft.

![Desktop-Installer mit Beispielpfaden](images/desktop-installer.png)

## Deinstallation

ITGmania schließen, im Desktop-Installer denselben Spiel-/Datenordner auswählen und **Uninstall** anklicken. Bei Verwendung der Python-Skripte alternativ ausführen:

```sh
python3 tools/install.py uninstall --interactive
```

Die installierten Moduldateien werden in den Backupordner verschoben. Die Hostfreigabe wird nur entfernt, wenn dieser Installer sie ursprünglich ergänzt hat. Die persönlichen Einstellungen in `Save/HypeRate.json` bleiben erhalten. Bei manueller Installation `Modules/HypeRate.lua` und `Modules/HypeRate/` entfernen; gegebenenfalls die nur dafür ergänzte Hostfreigabe zurücknehmen.

## Pulsband für Aufnahme und Stream

Einrichtungsseite, Browser-Pulsband und Statusmeldungen sind auf Englisch.

Die zusätzliche Browserquelle wird in **OBS zwischen Fußkamera und Spielfeld** platziert. Sie ist optional und unabhängig von der neuen Banderole direkt im Spiel. Wer nur das Spiel aufnimmt, bekommt die Spielbanderole bereits in der Aufnahme; für eine eigene Kamera-/Spiel-Komposition steht dieses separate Streamband zur Verfügung.

1. Im Desktop-Installer denselben Spiel-/Datenordner wählen und **Start OBS pulse band** anklicken. Das Fenster während der Aufnahme geöffnet lassen; **Stop OBS pulse band** oder Schließen des Fensters beendet den Dienst. Alternativ bleiben die bisherigen Python-Starter verwendbar.
2. In OBS eine **Browserquelle** anlegen. „Lokale Datei“ ausschalten. URL: **`http://127.0.0.1:8123/overlay`**, Breite **1080**, Höhe **360**.
3. Das Band im Aufnahme-Layout zwischen Fußkamera und Spielaufnahme platzieren und auf die gewünschte Breite skalieren. Beide Optionen zum Herunterfahren/Neuladen der Browserquelle beim Szenenwechsel ausgeschaltet lassen, damit der Verlauf erhalten bleibt.

Die ID wird automatisch aus der bestehenden `Save/HypeRate.json` gelesen und alle 3 Sekunden auf Änderungen geprüft. Nur bei fehlender ID im Spiel F8 verwenden; im Band müssen weder ID noch Key erneut eingetragen werden. Die HypeRate-App muss laufend senden. ITGmania darf danach geschlossen sein; der Starter muss laufen. Die Browserquelle baut eine eigene, nur lesende WSS-Verbindung zu HypeRate auf.

Das Band zeigt den aktuellen Puls, die Änderung über **30 Sekunden vor dem aktuellen Messzeitpunkt** und eine **60-Sekunden-Verlaufskurve**. Während der ersten 30 Sekunden bleibt die Differenz leer. Bei unregelmäßiger Übertragung wird der Vergleichswert am 30-Sekunden-Zeitpunkt aus zwei benachbarten Messungen linear interpoliert und die Differenz auf ganze BPM gerundet. Die beiden Messungen dürfen höchstens 15 Sekunden auseinanderliegen; sonst bleibt die Differenz leer. Nach 15 Sekunden ohne neue Messung wird der aktuelle Wert entfernt. Verbindungsfehler werden angezeigt und automatisch erneut versucht.

Die Kurve enthält echte Messungen, maximal eine pro Sekunde, und verbindet keine Lücken über 15 Sekunden. Ihre beschriftete BPM-Skala passt sich an den sichtbaren Bereich an. Sie ist eine Pulsverlaufskurve; es werden keine EKG-Zacken oder pauschalen Belastungszonen erzeugt. Die Differenz ist eine Änderung in BPM, keine medizinische Belastungsbewertung. Verlauf und Vergleich beginnen beim Neuladen oder ID-Wechsel neu.

Einrichtung und Live-Vorschau: `http://127.0.0.1:8123/`. Für Gestaltung ohne sendende Uhr gibt es `/preview`, deutlich als **Beispieldaten** gekennzeichnet und ohne HypeRate-Verbindung. Für Aufnahmen immer `/overlay` verwenden.

Alternativer Start, beispielsweise für einen anderen Port oder einen eigenen ITGmania-Datenordner:

```sh
python3 tools/stream_server.py --port 8123 --data-dir "$HOME/Library/Application Support/ITGmania"
```

Der Dienst ist ausschließlich auf `127.0.0.1` erreichbar und liefert nur die fest vorgesehenen Overlay-Dateien. Er schreibt keine ID-, Key- oder Pulsprotokolle. Ein belegter Port führt zu einer Fehlermeldung; vorhandenen Starter schließen oder einen anderen Port wählen und die OBS-URL entsprechend ändern. Das Spielmodul kann unverändert ohne Stream-Starter verwendet werden.

## Daten und Grenzen

Ein Kanal für einen Spieler, keine Songstatistik. ID, Ansicht, Banderolenhöhe, Einzug und Kompaktpositionen liegen in `Save/HypeRate.json`; der Anwendungsschlüssel liegt in `Modules/HypeRate/config.lua`. Der mitgelieferte Schlüssel ist im verteilten Lua-Code lesbar. Das Spielmodul hält höchstens 60 Sekunden Verlauf im Arbeitsspeicher. Ebenso hält das optionale Streamband seinen eigenen Verlauf im Arbeitsspeicher jeder Browserquelle. Es wird keine Pulshistorie auf die Festplatte geschrieben. Beim Laden erhält die lokale Browserquelle den enthaltenen Anwendungsschlüssel und die gespeicherte ID. Die Übertragung erfolgt direkt zu HypeRate über WSS. Aufzeichnung und Veröffentlichung des sichtbaren Pulses erfolgen über die vom Nutzer eingerichtete Aufnahme/Streaming-Software.

## Entwicklung und Prüfung

Lua-Code ist mit der Lua-5.1-Syntax des Spiels kompatibel. Die lokalen Tests können mit einem aktuellen Lua-Interpreter laufen:

```sh
lua tests/client_test.lua
lua tests/module_test.lua
lua tests/history_test.lua
python3 -m unittest discover -s tests -p '*_test.py'
node --test tests/stream_test.mjs
```

Der Modultest prüft auch den persistenten ScreenSystemLayer ohne OnCommand, Kollisionen zwischen MessageCommand und Command, sowie die Eingabeumleitung im Positionsmodus. Der Clienttest deckt u. a. Kanalfilter, ungültige Werte, Datenalterung, Reconnect, veraltete Socket-Callbacks, Ping, Timeouts und ID-Wechsel ab. Der Installertest läuft ausschließlich in temporären Testordnern.

Die Streamtests benötigen Node.js 22+ und prüfen die 30-Sekunden-Wartezeit, positive/negative Differenzen, Messlücken, Datenalterung, begrenzten Verlaufsspeicher, Protokoll und Wiederverbindung. Python prüft den lokalen HTTP-Dienst einschließlich ID-Wechsel, fehlender Konfiguration, Zugriffsschutz und erlaubter Dateien. Es gibt keine zusätzlichen npm-/pip-Abhängigkeiten.

Für einen direkten, nur lesenden API-Test mit Node.js 22+:

```sh
node tools/probe.mjs DEINE_ID
```

Der Test gibt nur Ereignisnamen, Status und die Anzahl empfangener Messungen aus. Token und Pulswerte werden nicht ausgegeben. Ein erfolgreicher automatisierter Test ersetzt keinen Live-Test mit einem sendenden Gerät.

Quellen: [Simply Love Modules](https://github.com/Simply-Love/Simply-Love-SM5/blob/itgmania-release/Modules/README.md), [ITGmania NetworkManager 1.3](https://github.com/itgmania/itgmania/blob/v1.3.0/src/NetworkManager.cpp), [HypeRate-WebSocket-Referenz](https://github.com/alexholzreiter/HypeRate-Websocket-API/blob/main/docs/WEBSOCKET_API.md), [OBS-Browserquelle](https://obsproject.com/kb/browser-source).
