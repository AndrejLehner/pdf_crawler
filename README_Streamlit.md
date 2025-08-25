# 🕷️ PDF Web Crawler - Streamlit GUI

## 📋 Installation und Setup

### 1. Voraussetzungen
- Python 3.8 oder höher
- Anaconda/Miniconda (empfohlen)

### 2. Umgebung erstellen und aktivieren
```bash
# Neue Conda-Umgebung erstellen
conda create -n pdf_crawler python=3.10

# Umgebung aktivieren
conda activate pdf_crawler
```

### 3. Abhängigkeiten installieren
```bash
# Alle benötigten Pakete installieren
pip install streamlit requests beautifulsoup4 lxml
```

### 4. App starten
```bash
# Navigieren Sie zum Ordner mit der Datei
cd C:\Users\lehne\Downloads

# Streamlit App starten
streamlit run pdf_crawler_streamlit.py
```

## 🚀 Nutzung der Web-App

Nach dem Start öffnet sich automatisch ein Browser-Fenster mit der App. Falls nicht, öffnen Sie manuell:
**http://localhost:8501**

### Features der GUI:
- ✨ **Moderne Web-Oberfläche** mit intuitivem Design
- 🎛️ **Seitenpanel** für alle Einstellungen
- 📊 **Live-Fortschrittsanzeige** während des Crawlings
- 📈 **Statistiken** zu besuchten Seiten und gefundenen PDFs
- 📥 **Einzelne PDF-Downloads** direkt aus der App
- 📦 **ZIP-Download** aller gefundenen PDFs auf einmal
- 📋 **Detailliertes Crawling-Log** mit Zeitstempel
- 🎯 **Beispiel-URLs** für schnellen Start
- 💡 **Hilfe-Tooltips** für alle Optionen

### Bedienung:
1. **URL eingeben** in der Seitenleiste
2. **Download-Pfad** wählen (optional)
3. **Einstellungen anpassen** (Tiefe, Verzögerung)
4. **"Crawling starten"** klicken
5. **Ergebnisse herunterladen** wenn fertig

## ⚙️ Konfigurationsoptionen

| Option | Beschreibung | Empfehlung |
|--------|-------------|------------|
| **Crawling-Tiefe** | Wie tief in die Website-Struktur | 2-3 für die meisten Sites |
| **Verzögerung** | Pause zwischen Anfragen | 1-2 Sekunden (respektvoll) |
| **Download-Pfad** | Wo PDFs gespeichert werden | Standard: `./downloaded_pdfs` |

## 🔧 Erweiterte Features

### Automatische ZIP-Erstellung
- Alle gefundenen PDFs werden automatisch als ZIP-Archiv angeboten
- Einzelne PDFs können auch separat heruntergeladen werden

### Live-Status-Updates
- Echtzeit-Anzeige des Crawling-Fortschritts
- Detaillierte Log-Nachrichten mit Zeitstempel
- Farbcodierte Status-Meldungen (Erfolg, Warnung, Fehler)

### Intelligente PDF-Erkennung
- Erkennt PDFs über Dateiendung (.pdf)
- Analysiert Link-URLs auf PDF-Hinweise
- Prüft Link-Text auf "PDF"-Bezeichnungen

## 🛡️ Sicherheit und Ethik

Die App beachtet automatisch:
- ✅ **robots.txt** der jeweiligen Website
- ✅ **Domain-Beschränkung** (crawlt nicht auf andere Sites)
- ✅ **Respektvolle Verzögerungen** zwischen Anfragen
- ✅ **Timeout-Behandlung** für langsame Verbindungen
- ✅ **Fehlerbehandlung** für nicht erreichbare Seiten

## 🔍 Troubleshooting

### App startet nicht
```bash
# Prüfen Sie die Streamlit-Installation
streamlit --version

# Falls nicht installiert:
pip install streamlit
```

### Keine PDFs gefunden
- Erhöhen Sie die Crawling-Tiefe
- Prüfen Sie, ob PDFs hinter einem Login versteckt sind
- Kontrollieren Sie das Crawling-Log für Fehlermeldungen

### Browser öffnet sich nicht
- Öffnen Sie manuell: http://localhost:8501
- Prüfen Sie, ob Port 8501 frei ist

### Langsames Crawling
- Verringern Sie die Verzögerung (nicht unter 0.5s)
- Reduzieren Sie die Crawling-Tiefe
- Verwenden Sie spezifischere Start-URLs

## 📞 Support-Tipps

1. **Crawling-Log prüfen**: Das detaillierte Log zeigt alle Aktivitäten
2. **Einstellungen anpassen**: Experimentieren Sie mit Tiefe und Verzögerung
3. **Spezifische URLs**: Starten Sie bei Unterseiten statt der Hauptseite
4. **Browser-Konsole**: F12 für technische Fehlermeldungen

## 🎯 Beispiel-Workflows

### DAV-Website crawlen:
1. URL: `https://aktuar.de/de/ueber-uns/qualifizierung/dav-ausbildung/`
2. Tiefe: 4
3. Verzögerung: 2.0 Sekunden

### Universität-Downloads:
1. URL: Spezifische Download-Seite
2. Tiefe: 2-3
3. Verzögerung: 1.0 Sekunden

### Behördliche Formulare:
1. URL: Formular-Unterseite
2. Tiefe: 2
3. Verzögerung: 1.5 Sekunden

---

**Viel Erfolg mit dem PDF Web Crawler! 🎉**