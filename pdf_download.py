# PDF Web Crawler - Installation und Nutzung

## 📋 Voraussetzungen

#Das Skript benötigt Python 3.6 oder höher und einige zusätzliche Bibliotheken.

## 🔧 Installation

### 1. Python-Abhängigkeiten installieren

#Öffnen Sie eine Kommandozeile/Terminal und führen Sie folgenden Befehl aus:


#pip install requests beautifulsoup4 lxml


### 2. Skript herunterladen

#Speichern Sie das PDF-Crawler-Skript als `pdf_crawler.py` auf Ihrem Computer.

## 🚀 Nutzung

### Methode 1: Interaktive Nutzung

#Führen Sie das Skript ohne Parameter aus:


#python pdf_crawler.py


#Das Skript fragt Sie dann nach:
#- Start-URL der Website
#- Download-Pfad für die PDFs

### Methode 2: Kommandozeilen-Parameter

#```bash
#python pdf_crawler.py --url https://beispiel.de --path ./meine_pdfs --depth 2 --delay 1.5
#```

#### Parameter:
#- `--url`: Start-URL für das Crawling
#- `--path`: Download-Pfad für PDFs (optional, Standard: ./downloaded_pdfs)
#- `--depth`: Maximale Crawling-Tiefe (optional, Standard: 3)
#- `--delay`: Verzögerung zwischen Anfragen in Sekunden (optional, Standard: 1.0)

### Beispiele

#### Beispiel 1: DAV-Website crawlen
#```bash
python pdf_crawler.py --url https://aktuar.de/de/ueber-uns/qualifizierung/dav-ausbildung/ --path ./DAV_PDFs --depth 4 --delay 2.0
#```

#### Beispiel 2: Universitäts-Website crawlen
#```bash
#python pdf_crawler.py --url https://www.uni-beispiel.de/downloads --path "C:\Users\IhrName\Downloads\Uni_PDFs" --depth 2
#```

## 📁 Ausgabe

#Das Skript erstellt folgende Struktur:

```
#Download-Pfad/
#├── document_1.pdf
├── formular_anmeldung.pdf
├── lernzielkatalog_mathematik.pdf
├── ...
└── crawler.log
```

### Log-Datei

Die `crawler.log` Datei enthält detaillierte Informationen über:
- Besuchte URLs
- Gefundene PDFs
- Download-Status
- Eventulle Fehler

## ⚙️ Konfiguration

### Crawling-Tiefe anpassen

- `depth 1`: Nur die Start-Seite
- `depth 2`: Start-Seite + direkt verlinkte Seiten
- `depth 3`: Start-Seite + zwei Ebenen tiefer (Standard)
- `depth 4+`: Tiefere Ebenen (Vorsicht: kann sehr lange dauern!)

### Verzögerung anpassen

- `delay 0.5`: Schneller, aber möglicherweise blockiert
- `delay 1.0`: Standard-Geschwindigkeit
- `delay 2.0+`: Langsamer, aber respektvoller gegenüber dem Server

## 🛡️ Ethische Nutzung

Das Skript beachtet:
- **robots.txt** der Website
- **Verzögerungen** zwischen Anfragen
- **Gleiche Domain** (crawlt nicht auf andere Websites)

### Wichtige Hinweise:

1. **Respektieren Sie die Website-Regeln**: Prüfen Sie die Nutzungsbedingungen der Website
2. **Verwenden Sie angemessene Verzögerungen**: Überlasten Sie nicht den Server
3. **Nur für erlaubte Inhalte**: Laden Sie nur öffentlich verfügbare PDFs herunter
4. **Urheberrechte beachten**: Respektieren Sie die Rechte der Inhaltsersteller

## 🔍 Troubleshooting

### Problem: "ModuleNotFoundError"
**Lösung**: Installieren Sie die fehlenden Module:
```bash
pip install requests beautifulsoup4 lxml
```

### Problem: "Permission denied" beim Speichern
**Lösung**:
- Stellen Sie sicher, dass der Ziel-Ordner beschreibbar ist
- Unter Windows: Führen Sie die Kommandozeile als Administrator aus
- Unter Linux/Mac: Prüfen Sie die Ordner-Berechtigungen

### Problem: Keine PDFs gefunden
**Mögliche Ursachen**:
- Die Website verwendet JavaScript zum Laden von PDFs
- PDFs sind hinter einem Login versteckt
- Die Crawling-Tiefe ist zu gering
- Die Website blockiert automatisierte Zugriffe

### Problem: Zu langsam
**Lösungen**:
- Reduzieren Sie die `--depth`
- Verringern Sie die `--delay` (aber nicht unter 0.5 Sekunden)
- Verwenden Sie einen spezifischeren Start-URL

## 📊 Erweiterte Features

### Nur bestimmte PDF-Typen herunterladen

Sie können das Skript modifizieren, um nur PDFs mit bestimmten Namensmustern zu laden:

```python
# In der _extract_pdf_links Methode:
if ('formular' in absolute_url.lower() or
    'anmeldung' in absolute_url.lower()):
    pdf_links.add(absolute_url)
```

### Größenbeschränkungen

Um sehr große PDFs zu vermeiden, können Sie eine Größenbeschränkung hinzufügen:

```python
# In der _download_pdf Methode vor dem Herunterladen:
response = self.session.head(pdf_url)
content_length = int(response.headers.get('content-length', 0))
if content_length > 50 * 1024 * 1024:  # 50 MB Limit
    self.logger.info(f"PDF zu groß, übersprungen: {pdf_url}")
    return False
```

## 📞 Support

Bei Problemen oder Fragen können Sie:
1. Das Log-File `crawler.log` prüfen
2. Die Crawling-Parameter anpassen
3. Den Code für spezielle Anforderungen modifizieren
