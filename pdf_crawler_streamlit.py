#!/usr/bin/env python3
"""
PDF Web Crawler - Streamlit GUI Version
Moderne Web-Oberfläche für das Crawling und Herunterladen von PDF-Dokumenten
"""

import streamlit as st
import os
import requests
from urllib.parse import urljoin, urlparse, unquote
from urllib.robotparser import RobotFileParser
import time
from bs4 import BeautifulSoup
import re
from pathlib import Path
import logging
from typing import Set, List
import threading
import queue
import zipfile
import io

# Streamlit Konfiguration
st.set_page_config(
    page_title="PDF Web Crawler",
    page_icon="🕷️",
    layout="wide",
    initial_sidebar_state="expanded"
)

class StreamlitPDFCrawler:
    def __init__(self, start_url: str, download_path: str, max_depth: int = 3, delay: float = 1.0):
        """Initialisiert den PDF Web Crawler für Streamlit"""
        self.start_url = start_url
        self.download_path = Path(download_path)
        self.max_depth = max_depth
        self.delay = delay
        
        # Sets für bereits besuchte URLs und gefundene PDFs
        self.visited_urls: Set[str] = set()
        self.found_pdfs: Set[str] = set()
        self.downloaded_pdfs: List[str] = []
        
        # Status-Tracking für UI
        self.status_messages = []
        self.current_status = "Bereit"
        self.progress = 0
        self.total_links = 0
        
        # Domain der Start-URL extrahieren
        self.base_domain = urlparse(start_url).netloc
        
        # Download-Ordner erstellen
        self.download_path.mkdir(parents=True, exist_ok=True)
        
        # Session für HTTP-Requests
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Robots.txt prüfen
        self.robots_parser = self._load_robots_txt()
    
    def add_status_message(self, message: str, type: str = "info"):
        """Fügt eine Statusnachricht hinzu"""
        self.status_messages.append({"message": message, "type": type, "time": time.strftime("%H:%M:%S")})
        if len(self.status_messages) > 100:  # Begrenzen der Nachrichten
            self.status_messages.pop(0)
    
    def _load_robots_txt(self) -> RobotFileParser:
        """Lädt und parst die robots.txt der Website"""
        robots_url = urljoin(self.start_url, '/robots.txt')
        rp = RobotFileParser()
        rp.set_url(robots_url)
        try:
            rp.read()
            self.add_status_message(f"✅ robots.txt geladen von {robots_url}", "success")
        except Exception as e:
            self.add_status_message(f"⚠️ Konnte robots.txt nicht laden: {e}", "warning")
        return rp
    
    def _is_allowed_by_robots(self, url: str) -> bool:
        """Prüft, ob die URL durch robots.txt erlaubt ist"""
        try:
            return self.robots_parser.can_fetch('*', url)
        except:
            return True
    
    def _is_same_domain(self, url: str) -> bool:
        """Prüft, ob die URL zur gleichen Domain gehört"""
        return urlparse(url).netloc == self.base_domain
    
    def _clean_filename(self, filename: str) -> str:
        """Bereinigt Dateinamen für das Dateisystem"""
        filename = unquote(filename)
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        filename = re.sub(r'_+', '_', filename)
        return filename.strip('_')
    
    def _extract_links(self, html_content: str, base_url: str) -> Set[str]:
        """Extrahiert alle Links aus dem HTML-Inhalt"""
        links = set()
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                absolute_url = urljoin(base_url, href)
                
                if self._is_same_domain(absolute_url):
                    links.add(absolute_url)
                    
        except Exception as e:
            self.add_status_message(f"❌ Fehler beim Extrahieren der Links: {e}", "error")
        
        return links
    
    def _extract_pdf_links(self, html_content: str, base_url: str) -> Set[str]:
        """Extrahiert PDF-Links aus dem HTML-Inhalt"""
        pdf_links = set()
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                absolute_url = urljoin(base_url, href)
                
                if (absolute_url.lower().endswith('.pdf') or 
                    'pdf' in absolute_url.lower() or
                    link.get_text().lower().find('pdf') != -1):
                    pdf_links.add(absolute_url)
                    
        except Exception as e:
            self.add_status_message(f"❌ Fehler beim Extrahieren der PDF-Links: {e}", "error")
        
        return pdf_links
    
    def _download_pdf(self, pdf_url: str) -> bool:
        """Lädt eine einzelne PDF-Datei herunter"""
        try:
            self.add_status_message(f"📥 Lade PDF herunter: {os.path.basename(urlparse(pdf_url).path)}", "info")
            
            response = self.session.get(pdf_url, stream=True, timeout=30)
            response.raise_for_status()
            
            # Content-Type prüfen
            content_type = response.headers.get('content-type', '').lower()
            if 'pdf' not in content_type and not pdf_url.lower().endswith('.pdf'):
                self.add_status_message(f"⚠️ Datei ist möglicherweise kein PDF: {pdf_url}", "warning")
            
            # Dateiname bestimmen
            filename = os.path.basename(urlparse(pdf_url).path)
            if not filename or not filename.lower().endswith('.pdf'):
                filename = f"document_{len(self.downloaded_pdfs) + 1}.pdf"
            
            filename = self._clean_filename(filename)
            filepath = self.download_path / filename
            
            # Datei bereits vorhanden?
            counter = 1
            original_filepath = filepath
            while filepath.exists():
                name, ext = original_filepath.stem, original_filepath.suffix
                filepath = self.download_path / f"{name}_{counter}{ext}"
                counter += 1
            
            # Datei herunterladen
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            file_size = filepath.stat().st_size
            self.add_status_message(f"✅ PDF heruntergeladen: {filename} ({file_size:,} bytes)", "success")
            self.downloaded_pdfs.append(str(filepath))
            return True
            
        except Exception as e:
            self.add_status_message(f"❌ Fehler beim Herunterladen von {pdf_url}: {e}", "error")
            return False
    
    def _crawl_page(self, url: str, depth: int = 0) -> Set[str]:
        """Crawlt eine einzelne Seite und extrahiert Links und PDFs"""
        if depth > self.max_depth or url in self.visited_urls:
            return set()
        
        if not self._is_allowed_by_robots(url):
            self.add_status_message(f"🚫 URL durch robots.txt blockiert: {url}", "warning")
            return set()
        
        self.visited_urls.add(url)
        new_links = set()
        
        try:
            self.current_status = f"Crawle Seite (Tiefe {depth})"
            self.add_status_message(f"🕷️ Crawle Seite (Tiefe {depth}): {urlparse(url).path}", "info")
            
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            # Nur HTML-Seiten verarbeiten
            content_type = response.headers.get('content-type', '').lower()
            if 'html' not in content_type:
                return set()
            
            html_content = response.text
            
            # PDF-Links extrahieren und herunterladen
            pdf_links = self._extract_pdf_links(html_content, url)
            for pdf_url in pdf_links:
                if pdf_url not in self.found_pdfs:
                    self.found_pdfs.add(pdf_url)
                    self._download_pdf(pdf_url)
            
            # Weitere Links für das Crawling extrahieren
            if depth < self.max_depth:
                page_links = self._extract_links(html_content, url)
                new_links.update(page_links)
            
            # Progress aktualisieren
            self.progress += 1
            
        except Exception as e:
            self.add_status_message(f"❌ Fehler beim Crawlen von {url}: {e}", "error")
        
        # Verzögerung zwischen Anfragen
        time.sleep(self.delay)
        
        return new_links
    
    def crawl(self, progress_callback=None):
        """Startet das Crawling der Website"""
        self.current_status = "Starte Crawling..."
        self.add_status_message(f"🚀 Starte Crawling von: {self.start_url}", "success")
        self.add_status_message(f"📁 Download-Pfad: {self.download_path}", "info")
        self.add_status_message(f"🔍 Maximale Tiefe: {self.max_depth}", "info")
        
        # Queue für zu besuchende URLs (mit Tiefe)
        url_queue = [(self.start_url, 0)]
        self.total_links = 1
        self.progress = 0
        
        while url_queue:
            current_url, depth = url_queue.pop(0)
            
            # Neue Links von der aktuellen Seite erhalten
            new_links = self._crawl_page(current_url, depth)
            
            # Neue Links zur Queue hinzufügen
            for link in new_links:
                if link not in self.visited_urls and depth + 1 <= self.max_depth:
                    url_queue.append((link, depth + 1))
                    self.total_links += 1
            
            # Progress-Callback aufrufen
            if progress_callback:
                progress_callback(self.progress, self.total_links)
        
        self.current_status = "Crawling abgeschlossen"
        self.add_status_message(f"🎉 Crawling abgeschlossen! {len(self.downloaded_pdfs)} PDFs heruntergeladen", "success")
        
        return {
            'visited_pages': len(self.visited_urls),
            'found_pdfs': len(self.found_pdfs),
            'downloaded_pdfs': len(self.downloaded_pdfs),
            'pdf_files': self.downloaded_pdfs
        }

def create_zip_file(pdf_files: List[str]) -> bytes:
    """Erstellt eine ZIP-Datei mit allen heruntergeladenen PDFs"""
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for pdf_path in pdf_files:
            if os.path.exists(pdf_path):
                filename = os.path.basename(pdf_path)
                zip_file.write(pdf_path, filename)
    
    zip_buffer.seek(0)
    return zip_buffer.getvalue()

def main():
    """Hauptfunktion der Streamlit App"""
    
    # Header mit Style
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0;">
        <h1 style="color: #1f77b4; font-size: 3rem; margin-bottom: 0;">🕷️ PDF Web Crawler</h1>
        <p style="font-size: 1.2rem; color: #666; margin-top: 0;">Intelligentes Crawling und Download von PDF-Dokumenten</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar für Einstellungen
    with st.sidebar:
        st.markdown("### ⚙️ Crawler-Einstellungen")
        
        # URL Input
        start_url = st.text_input(
            "🌐 Start-URL:",
            value="https://aktuar.de/de/ueber-uns/qualifizierung/dav-ausbildung/zulassungsvoraussetzung/",
            help="Geben Sie die URL der Website ein, die Sie crawlen möchten"
        )
        
        # Download-Pfad
        download_path = st.text_input(
            "📁 Download-Pfad:",
            value="./downloaded_pdfs",
            help="Pfad zum Speichern der heruntergeladenen PDFs"
        )
        
        # Erweiterte Einstellungen
        st.markdown("#### 🔧 Erweiterte Einstellungen")
        
        max_depth = st.slider(
            "🔍 Maximale Crawling-Tiefe:",
            min_value=1,
            max_value=5,
            value=3,
            help="Wie tief soll in die Website-Struktur gegangen werden?"
        )
        
        delay = st.slider(
            "⏱️ Verzögerung zwischen Anfragen (Sekunden):",
            min_value=0.5,
            max_value=5.0,
            value=1.0,
            step=0.5,
            help="Verzögerung zwischen HTTP-Anfragen (höher = respektvoller)"
        )
        
        # Info-Box
        st.markdown("""
        <div style="background-color: #e6f3ff; padding: 1rem; border-radius: 0.5rem; margin-top: 1rem;">
            <h4 style="color: #1f77b4; margin-top: 0;">ℹ️ Hinweise</h4>
            <ul style="margin-bottom: 0; font-size: 0.9rem;">
                <li>Respektiert robots.txt</li>
                <li>Bleibt auf derselben Domain</li>
                <li>Lädt nur öffentliche PDFs herunter</li>
                <li>Protokolliert alle Aktivitäten</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    # Hauptbereich
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Start-Button
        if st.button("🚀 Crawling starten", type="primary", use_container_width=True):
            if not start_url:
                st.error("❌ Bitte geben Sie eine Start-URL ein!")
                return
            
            # URL validieren
            if not start_url.startswith(('http://', 'https://')):
                start_url = 'https://' + start_url
            
            # Session State für Crawler initialisieren
            if 'crawler' not in st.session_state:
                st.session_state.crawler = None
            
            # Crawler erstellen
            crawler = StreamlitPDFCrawler(
                start_url=start_url,
                download_path=download_path,
                max_depth=max_depth,
                delay=delay
            )
            
            st.session_state.crawler = crawler
            
            # Progress-Container
            progress_container = st.container()
            status_container = st.container()
            
            with progress_container:
                progress_bar = st.progress(0)
                status_text = st.empty()
            
            # Crawling starten
            def update_progress(current, total):
                progress = current / max(total, 1)
                progress_bar.progress(min(progress, 1.0))
                status_text.text(f"Fortschritt: {current}/{total} Seiten besucht")
            
            try:
                with st.spinner("🕷️ Crawling läuft..."):
                    results = crawler.crawl(progress_callback=update_progress)
                
                # Ergebnisse anzeigen
                st.success("✅ Crawling erfolgreich abgeschlossen!")
                
                # Statistiken
                col1_stats, col2_stats, col3_stats = st.columns(3)
                
                with col1_stats:
                    st.metric("🌐 Besuchte Seiten", results['visited_pages'])
                
                with col2_stats:
                    st.metric("🔍 Gefundene PDFs", results['found_pdfs'])
                
                with col3_stats:
                    st.metric("📥 Heruntergeladene PDFs", results['downloaded_pdfs'])
                
                # Download-Buttons
                if results['pdf_files']:
                    st.markdown("### 📋 Heruntergeladene Dateien")
                    
                    # Einzelne Dateien anzeigen
                    for pdf_file in results['pdf_files']:
                        filename = os.path.basename(pdf_file)
                        file_size = os.path.getsize(pdf_file) if os.path.exists(pdf_file) else 0
                        
                        col_file, col_download = st.columns([3, 1])
                        with col_file:
                            st.write(f"📄 {filename} ({file_size:,} bytes)")
                        with col_download:
                            if os.path.exists(pdf_file):
                                with open(pdf_file, "rb") as file:
                                    st.download_button(
                                        "⬇️",
                                        file.read(),
                                        file_name=filename,
                                        mime="application/pdf",
                                        key=f"download_{filename}"
                                    )
                    
                    # ZIP-Download
                    st.markdown("---")
                    zip_data = create_zip_file(results['pdf_files'])
                    st.download_button(
                        "📦 Alle PDFs als ZIP herunterladen",
                        zip_data,
                        file_name="pdfs_crawling_results.zip",
                        mime="application/zip",
                        type="primary",
                        use_container_width=True
                    )
                
                # Status-Log in expandable section
                with st.expander("📊 Detailliertes Crawling-Log", expanded=False):
                    for msg in reversed(crawler.status_messages[-50:]):  # Letzte 50 Nachrichten
                        if msg['type'] == 'success':
                            st.success(f"[{msg['time']}] {msg['message']}")
                        elif msg['type'] == 'warning':
                            st.warning(f"[{msg['time']}] {msg['message']}")
                        elif msg['type'] == 'error':
                            st.error(f"[{msg['time']}] {msg['message']}")
                        else:
                            st.info(f"[{msg['time']}] {msg['message']}")
                
            except Exception as e:
                st.error(f"❌ Fehler beim Crawling: {str(e)}")
                st.exception(e)
    
    with col2:
        # Beispiel-URLs
        st.markdown("### 🌟 Beispiel-URLs")
        
        example_urls = [
            ("DAV Ausbildung", "https://aktuar.de/de/ueber-uns/qualifizierung/dav-ausbildung/"),
            ("Universität - Downloads", "https://www.example-uni.de/downloads/"),
            ("Behörde - Formulare", "https://www.example-gov.de/formulare/")
        ]
        
        for name, url in example_urls:
            if st.button(f"📌 {name}", key=f"example_{name}"):
                st.session_state.example_url = url
                st.rerun()
        
        if hasattr(st.session_state, 'example_url'):
            st.text_input("Beispiel-URL:", value=st.session_state.example_url, key="example_display")
        
        # Tipps
        st.markdown("""
        ### 💡 Tipps für bessere Ergebnisse
        
        🎯 **Spezifische URLs verwenden**  
        Starten Sie bei Unterseiten statt der Hauptseite
        
        ⚡ **Angemessene Tiefe wählen**  
        Tiefe 2-3 ist meist optimal
        
        🕒 **Verzögerung anpassen**  
        1-2 Sekunden sind respektvoll
        
        📊 **Log überwachen**  
        Prüfen Sie das Crawling-Log für Details
        """)

if __name__ == "__main__":
    main()
