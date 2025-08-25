#!/usr/bin/env python3
"""
PDF Web Crawler und Downloader
Durchsucht eine Website iterativ nach PDF-Dokumenten und lädt sie herunter.
"""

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
import argparse

class PDFWebCrawler:
    def __init__(self, start_url: str, download_path: str, max_depth: int = 3, delay: float = 1.0):
        """
        Initialisiert den PDF Web Crawler
        
        Args:
            start_url: Start-URL für das Crawling
            download_path: Pfad zum Speichern der PDFs
            max_depth: Maximale Crawling-Tiefe
            delay: Verzögerung zwischen Anfragen in Sekunden
        """
        self.start_url = start_url
        self.download_path = Path(download_path)
        self.max_depth = max_depth
        self.delay = delay
        
        # Sets für bereits besuchte URLs und gefundene PDFs
        self.visited_urls: Set[str] = set()
        self.found_pdfs: Set[str] = set()
        self.downloaded_pdfs: List[str] = []
        
        # Domain der Start-URL extrahieren
        self.base_domain = urlparse(start_url).netloc
        
        # Download-Ordner erstellen
        self.download_path.mkdir(parents=True, exist_ok=True)
        
        # Logging konfigurieren
        self._setup_logging()
        
        # Session für HTTP-Requests
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Robots.txt prüfen
        self.robots_parser = self._load_robots_txt()
    
    def _setup_logging(self):
        """Konfiguriert das Logging"""
        log_file = self.download_path / 'crawler.log'
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def _load_robots_txt(self) -> RobotFileParser:
        """Lädt und parst die robots.txt der Website"""
        robots_url = urljoin(self.start_url, '/robots.txt')
        rp = RobotFileParser()
        rp.set_url(robots_url)
        try:
            rp.read()
            self.logger.info(f"robots.txt geladen von {robots_url}")
        except Exception as e:
            self.logger.warning(f"Konnte robots.txt nicht laden: {e}")
        return rp
    
    def _is_allowed_by_robots(self, url: str) -> bool:
        """Prüft, ob die URL durch robots.txt erlaubt ist"""
        try:
            return self.robots_parser.can_fetch('*', url)
        except:
            return True  # Bei Fehlern erlauben
    
    def _is_same_domain(self, url: str) -> bool:
        """Prüft, ob die URL zur gleichen Domain gehört"""
        return urlparse(url).netloc == self.base_domain
    
    def _clean_filename(self, filename: str) -> str:
        """Bereinigt Dateinamen für das Dateisystem"""
        # URL-Dekodierung
        filename = unquote(filename)
        # Ungültige Zeichen entfernen
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # Mehrfache Unterstriche reduzieren
        filename = re.sub(r'_+', '_', filename)
        return filename.strip('_')
    
    def _extract_links(self, html_content: str, base_url: str) -> Set[str]:
        """Extrahiert alle Links aus dem HTML-Inhalt"""
        links = set()
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Alle <a> Tags mit href-Attribut finden
            for link in soup.find_all('a', href=True):
                href = link['href']
                absolute_url = urljoin(base_url, href)
                
                # Nur Links zur gleichen Domain
                if self._is_same_domain(absolute_url):
                    links.add(absolute_url)
                    
        except Exception as e:
            self.logger.error(f"Fehler beim Extrahieren der Links: {e}")
        
        return links
    
    def _extract_pdf_links(self, html_content: str, base_url: str) -> Set[str]:
        """Extrahiert PDF-Links aus dem HTML-Inhalt"""
        pdf_links = set()
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Suche nach Links, die auf PDF-Dateien verweisen
            for link in soup.find_all('a', href=True):
                href = link['href']
                absolute_url = urljoin(base_url, href)
                
                # PDF-Links identifizieren
                if (absolute_url.lower().endswith('.pdf') or 
                    'pdf' in absolute_url.lower() or
                    link.get_text().lower().find('pdf') != -1):
                    pdf_links.add(absolute_url)
                    
        except Exception as e:
            self.logger.error(f"Fehler beim Extrahieren der PDF-Links: {e}")
        
        return pdf_links
    
    def _download_pdf(self, pdf_url: str) -> bool:
        """Lädt eine einzelne PDF-Datei herunter"""
        try:
            self.logger.info(f"Lade PDF herunter: {pdf_url}")
            
            response = self.session.get(pdf_url, stream=True, timeout=30)
            response.raise_for_status()
            
            # Content-Type prüfen
            content_type = response.headers.get('content-type', '').lower()
            if 'pdf' not in content_type and not pdf_url.lower().endswith('.pdf'):
                self.logger.warning(f"Datei ist möglicherweise kein PDF: {pdf_url}")
            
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
            self.logger.info(f"PDF heruntergeladen: {filepath} ({file_size} bytes)")
            self.downloaded_pdfs.append(str(filepath))
            return True
            
        except Exception as e:
            self.logger.error(f"Fehler beim Herunterladen von {pdf_url}: {e}")
            return False
    
    def _crawl_page(self, url: str, depth: int = 0) -> Set[str]:
        """Crawlt eine einzelne Seite und extrahiert Links und PDFs"""
        if depth > self.max_depth or url in self.visited_urls:
            return set()
        
        if not self._is_allowed_by_robots(url):
            self.logger.info(f"URL durch robots.txt blockiert: {url}")
            return set()
        
        self.visited_urls.add(url)
        new_links = set()
        
        try:
            self.logger.info(f"Crawle Seite (Tiefe {depth}): {url}")
            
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
            
        except Exception as e:
            self.logger.error(f"Fehler beim Crawlen von {url}: {e}")
        
        # Verzögerung zwischen Anfragen
        time.sleep(self.delay)
        
        return new_links
    
    def crawl(self):
        """Startet das Crawling der Website"""
        self.logger.info(f"Starte Crawling von: {self.start_url}")
        self.logger.info(f"Download-Pfad: {self.download_path}")
        self.logger.info(f"Maximale Tiefe: {self.max_depth}")
        
        # Queue für zu besuchende URLs (mit Tiefe)
        url_queue = [(self.start_url, 0)]
        
        while url_queue:
            current_url, depth = url_queue.pop(0)
            
            # Neue Links von der aktuellen Seite erhalten
            new_links = self._crawl_page(current_url, depth)
            
            # Neue Links zur Queue hinzufügen
            for link in new_links:
                if link not in self.visited_urls and depth + 1 <= self.max_depth:
                    url_queue.append((link, depth + 1))
        
        self._print_summary()
    
    def _print_summary(self):
        """Gibt eine Zusammenfassung des Crawling-Ergebnisses aus"""
        print("\n" + "="*60)
        print("CRAWLING ABGESCHLOSSEN")
        print("="*60)
        print(f"Besuchte Seiten: {len(self.visited_urls)}")
        print(f"Gefundene PDFs: {len(self.found_pdfs)}")
        print(f"Heruntergeladene PDFs: {len(self.downloaded_pdfs)}")
        print(f"Download-Pfad: {self.download_path}")
        
        if self.downloaded_pdfs:
            print("\nHeruntergeladene Dateien:")
            for pdf_file in self.downloaded_pdfs:
                print(f"  - {os.path.basename(pdf_file)}")


def main():
    """Hauptfunktion für die Kommandozeilen-Nutzung"""
    parser = argparse.ArgumentParser(description='PDF Web Crawler - Durchsucht Websites nach PDF-Dokumenten')
    parser.add_argument('--url', help='Start-URL für das Crawling')
    parser.add_argument('--path', help='Download-Pfad für PDFs')
    parser.add_argument('--depth', type=int, default=3, help='Maximale Crawling-Tiefe (Standard: 3)')
    parser.add_argument('--delay', type=float, default=1.0, help='Verzögerung zwischen Anfragen in Sekunden (Standard: 1.0)')
    
    args = parser.parse_args()
    
    # Interaktive Eingabe falls Argumente fehlen
    start_url = args.url or input("Geben Sie die Start-URL ein: ").strip()
    download_path = args.path or input("Geben Sie den Download-Pfad ein: ").strip()
    
    # URL validieren
    if not start_url.startswith(('http://', 'https://')):
        start_url = 'https://' + start_url
    
    # Pfad validieren und erstellen
    if not download_path:
        download_path = "./downloaded_pdfs"
    
    try:
        # Crawler erstellen und starten
        crawler = PDFWebCrawler(
            start_url=start_url,
            download_path=download_path,
            max_depth=args.depth,
            delay=args.delay
        )
        
        print(f"\nStarte PDF-Crawling...")
        print(f"URL: {start_url}")
        print(f"Download-Pfad: {download_path}")
        print(f"Maximale Tiefe: {args.depth}")
        print(f"Verzögerung: {args.delay}s")
        print("-" * 60)
        
        crawler.crawl()
        
    except KeyboardInterrupt:
        print("\nCrawling durch Benutzer abgebrochen.")
    except Exception as e:
        print(f"Fehler: {e}")


if __name__ == "__main__":
    main()
