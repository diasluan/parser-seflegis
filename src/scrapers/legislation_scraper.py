"""
Scraper para coletar URLs de legislação do site da SEFAZ-RJ.
"""

import re
import os
import time
import requests
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

try:
    import fitz  # PyMuPDF for PDF text extraction
except ImportError:
    fitz = None

try:
    from docx import Document
except ImportError:
    Document = None

from src.config.settings import SELENIUM_HEADLESS, SELENIUM_WAIT_TIME, BASE_LEGISLATION_URL


class LegislationScraper:
    """Scraper para coletar URLs e conteúdo de legislação."""
    
    def __init__(self):
        """Inicializa o scraper."""
        self.base_url = BASE_LEGISLATION_URL
        self.driver = None
    
    def _get_driver(self):
        """Cria e retorna um driver Selenium."""
        if self.driver is None:
            options = Options()
            if SELENIUM_HEADLESS:
                options.add_argument('--headless')
            options.add_argument('--disable-gpu')
            options.add_argument('--no-sandbox')
            self.driver = webdriver.Chrome(options=options)
        return self.driver
    
    def _close_driver(self):
        """Fecha o driver Selenium."""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def get_category_links(self, base_url: str = None) -> list:
        """
        Coleta links de categorias de legislação.
        
        Args:
            base_url: URL base (padrão: página estadual)
            
        Returns:
            list: Lista de URLs de categorias
        """
        if base_url is None:
            base_url = f"{self.base_url}/inicio/estadual/"
        
        driver = self._get_driver()
        driver.get(base_url)
        time.sleep(SELENIUM_WAIT_TIME)
        
        category_links = []
        try:
            menu_section = driver.find_element(By.TAG_NAME, "main")
            links = menu_section.find_elements(By.TAG_NAME, "a")
            
            for link in links:
                try:
                    href = link.get_attribute('href')
                    if not href:
                        continue
                    
                    # Skip external links
                    if any(domain in href for domain in [
                        "alerj.rj.gov.br", "planalto.gov.br", 
                        "senado.leg.br", "confaz"
                    ]):
                        continue
                    
                    # Skip index pages
                    if 'inicio/estadual' in href or '/letra-' in href:
                        if "regulamento-do-icms" in href or "decreto-lei" in href:
                            pass  # Allow specific categories
                        else:
                            continue
                    
                    category_links.append(href)
                except Exception:
                    pass
        except Exception as e:
            print(f"Erro ao coletar links de categorias: {e}")
        
        # Remove duplicates
        return list(dict.fromkeys(category_links))
    
    def get_law_links_from_category(self, category_url: str) -> list:
        """
        Coleta links de leis de uma página de categoria.
        
        Args:
            category_url: URL da página de categoria
            
        Returns:
            list: Lista de URLs de leis
        """
        driver = self._get_driver()
        driver.get(category_url)
        time.sleep(SELENIUM_WAIT_TIME)
        
        law_links = []
        try:
            anchors = driver.find_elements(By.TAG_NAME, "a")
            for a in anchors:
                try:
                    href = a.get_attribute('href')
                    if not href:
                        continue
                    
                    # Filter to law content links
                    if "legislacao.fazenda.rj.gov.br" in href:
                        # Skip external links
                        if any(ext in href for ext in [
                            "alerj.rj.gov.br", "planalto.gov.br", 
                            "senado.", "confaz"
                        ]):
                            continue
                        
                        # Skip main section pages
                        if href.endswith("/estadual/") or href.endswith("/federal/"):
                            continue
                        
                        # Skip index pages
                        if '/letra-' in href and not re.search(
                            r'/decreto-lei|/regulamento-do-icms', href
                        ):
                            continue
                        
                        # Skip intra-page anchor links
                        if '#' in href:
                            base = href.split('#')[0]
                            if base == category_url.rstrip('/'):
                                continue
                        
                        law_links.append(href)
                except Exception:
                    pass
        except Exception as e:
            print(f"Erro ao coletar links de leis: {e}")
        
        return law_links
    
    def get_all_law_links(self) -> list:
        """
        Coleta todos os links de leis de todas as categorias.
        
        Returns:
            list: Lista de todas as URLs de leis
        """
        category_links = self.get_category_links()
        all_law_links = []
        
        for cat_url in category_links:
            law_links = self.get_law_links_from_category(cat_url)
            all_law_links.extend(law_links)
        
        # Remove duplicates
        return list(dict.fromkeys(all_law_links))
    
    def extract_text_from_url(self, url: str) -> str:
        """
        Extrai texto de uma URL (suporta HTML, PDF, DOC, DOCX).
        
        Args:
            url: URL do documento
            
        Returns:
            str: Texto extraído
        """
        if url.lower().endswith('.pdf'):
            return self._extract_from_pdf(url)
        elif url.lower().endswith('.doc') or url.lower().endswith('.docx'):
            return self._extract_from_doc(url)
        else:
            return self._extract_from_html(url)
    
    def _extract_from_pdf(self, url: str) -> str:
        """Extrai texto de um PDF."""
        if fitz is None:
            raise ImportError("PyMuPDF (fitz) não está instalado")
        
        try:
            res = requests.get(url, timeout=30)
            res.raise_for_status()
            
            temp_pdf = Path("temp.pdf")
            with open(temp_pdf, "wb") as f:
                f.write(res.content)
            
            doc = fitz.open(temp_pdf)
            full_text = ""
            for page in doc:
                full_text += page.get_text()
            doc.close()
            
            temp_pdf.unlink()  # Remove temp file
            return full_text
        except Exception as e:
            print(f"Erro ao extrair texto do PDF {url}: {e}")
            return ""
    
    def _extract_from_doc(self, url: str) -> str:
        """Extrai texto de um documento Word."""
        if Document is None:
            raise ImportError("python-docx não está instalado")
        
        try:
            res = requests.get(url, timeout=30)
            res.raise_for_status()
            
            ext = ".docx" if url.lower().endswith('.docx') else ".doc"
            temp_doc = Path(f"temp_doc_file{ext}")
            
            with open(temp_doc, "wb") as f:
                f.write(res.content)
            
            document = Document(temp_doc)
            full_text = "\n".join(
                paragraph.text for paragraph in document.paragraphs
            )
            
            temp_doc.unlink()  # Remove temp file
            return full_text
        except Exception as e:
            print(f"Erro ao extrair texto do documento {url}: {e}")
            return ""
    
    def _extract_from_html(self, url: str) -> str:
        """Extrai texto de uma página HTML."""
        driver = self._get_driver()
        driver.get(url)
        time.sleep(SELENIUM_WAIT_TIME)
        
        try:
            page_text = driver.find_element(By.TAG_NAME, "body").text
            return page_text
        except Exception as e:
            print(f"Erro ao extrair texto do HTML {url}: {e}")
            return ""
    
    def get_hrefs(self, url: str) -> list:
        """
        Coleta todos os links (hrefs) de uma página.
        
        Args:
            url: URL da página
            
        Returns:
            list: Lista de URLs encontradas
        """
        driver = self._get_driver()
        driver.get(url)
        time.sleep(SELENIUM_WAIT_TIME)
        
        href_array = []
        try:
            anchors = driver.find_elements(By.TAG_NAME, 'a')
            for anchor in anchors:
                href = anchor.get_attribute('href')
                if href:
                    href_array.append(href)
        except Exception as e:
            print(f"Erro ao coletar links de {url}: {e}")
        
        return list(set(href_array))
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - fecha o driver."""
        self._close_driver()

