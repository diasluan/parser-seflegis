from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time, re, os, requests
# If PDF parsing is needed:
# pip install PyMuPDF
import fitz  # PyMuPDF for PDF text extraction

def scrape_rj_legislation():
    # Set up headless Chrome WebDriver
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    driver = webdriver.Chrome(options=options)
    base_url = "https://legislacao.fazenda.rj.gov.br/inicio/estadual/"
    driver.get(base_url)
    time.sleep(2)  # wait for page to load if necessary

    # Find all category links under "Estadual"
    category_links = []
    # Locate the "Estadual" menu section and then all <a> inside it
    menu_section = driver.find_element(By.TAG_NAME, "main")
    links = menu_section.find_elements(By.TAG_NAME, "a")
    for link in links:
        try:
            href = link.get_attribute('href')
            text = link.text.strip()
            if not href:
                continue
            # Skip external links (e.g., Alerj, Planalto) or index pages
            if any(domain in href for domain in ["alerj.rj.gov.br", "planalto.gov.br", "senado.leg.br", "confaz"]):
                continue  # skip external references
            # Skip the "Constituição" link (external) and any index links
            if 'inicio/estadual' in href or '/letra-' in href:
                # If it's a main index page or letter index (except when it's actually a category like Decreto-Lei)
                # Decreto-Lei uses /letra-d/decreto-lei/ as its page, so allow that specific case:
                if "regulamento-do-icms" in href or "decreto-lei" in href:
                    # These are actual category pages despite 'letra-' in URL
                    pass
                else:
                    continue
            category_links.append(href)
        except:
            print('')
    
    # Remove duplicates and ensure we have all unique category URLs
    category_links = list(dict.fromkeys(category_links))
    
    law_page_links = []  # will collect all individual law links
    for cat_url in category_links:
        try:
            driver.get(cat_url)
            time.sleep(2)
            # On each category page, find all anchor links
            anchors = driver.find_elements(By.TAG_NAME, "a")
            for a in anchors:
                try:
                    href = a.get_attribute('href')
                    if not href:
                        continue
                    # Filter to law content links (internal and not category indexes)
                    if "legislacao.fazenda.rj.gov.br" in href:
                        if any(ext in href for ext in ["alerj.rj.gov.br", "planalto.gov.br", "senado.", "confaz"]):
                            continue  # skip external
                        if href.endswith("/estadual/") or href.endswith("/federal/"):
                            continue  # skip main section pages
                        if '/letra-' in href and not re.search(r'/decreto-lei|/regulamento-do-icms', href):
                            continue  # skip index pages (except allowed categories)
                        # Skip intra-page anchor links (same page references)
                        if '#' in href:
                            base = href.split('#')[0]
                            if base == cat_url.rstrip('/'):
                                continue
                        # Now we have a link likely to a law page or document
                        law_page_links.append(href)
                except:
                    print('')
        except:
            print('')
    
    # Deduplicate law links
    law_page_links = list(dict.fromkeys(law_page_links))
    
    saved_files = []
    for url in law_page_links:
        try:
            if url.lower().endswith('.pdf'):
                # Download PDF and extract text
                res = requests.get(url, timeout=30)
                res.raise_for_status()
                pdf_data = res.content
                with open("temp.pdf", "wb") as f:
                    f.write(pdf_data)
                doc = fitz.open("temp.pdf")
                full_text = ""
                for page in doc:
                    full_text += page.get_text()
                doc.close()
            elif url.lower().endswith('.doc') or url.lower().endswith('.docx'):
                # Download the document file
                res = requests.get(url, timeout=30)
                res.raise_for_status()
                doc_path = "temp_doc_file" + (".docx" if url.lower().endswith('.docx') else ".doc")
                with open(doc_path, "wb") as f:
                    f.write(res.content)
                try:
                    # Use python-docx for .docx, or antiword for .doc (if available)
                    from docx import Document
                    document = Document(doc_path)
                    full_text = "\n".join(paragraph.text for paragraph in document.paragraphs)
                except Exception:
                    full_text = ""
                # (Note: Additional handling might be needed for .doc)
            else:
                # Navigate via Selenium for HTML content
                driver.get(url)
                time.sleep(2)
                page_text = driver.find_element(By.TAG_NAME, "body").text
                full_text = page_text
            # Remove footer and header boilerplate from text
            # Cut off at the footer address if present
            foot_idx = full_text.find("Av. Presidente Vargas")
            if foot_idx != -1:
                full_text = full_text[:foot_idx].strip()
            # Remove any leading menu text (everything before the law title)
            # We attempt to identify the main title and start from there
            title_match = re.search(r'^(?:LEI|DECRETO|PORTARIA|RESOLUÇÃO|INSTRUÇÃO NORMATIVA|PARECER NORMATIVO|CONVÊNIO|TERMO DE COMPROMISSO)\b.*\n', full_text, flags=re.IGNORECASE)
            if title_match:
                start_idx = title_match.start()
                full_text = full_text[start_idx:]
            
            # Determine a filename from the law title
            lines = full_text.splitlines()
            title_line = lines[0] if lines else "document"
            title_line = title_line.strip()
            # Create filename components
            # Remove any trailing punctuation in title line
            title_line = title_line.replace("“", "\"").replace("”", "\"")
            type_part = title_line.split("Nº")[0].strip() if "Nº" in title_line else title_line.split()[0]
            type_part = re.sub(r'[\s\-]+', '_', type_part)  # spaces/hyphens to underscore
            # Extract number and year
            number_part = ""
            year_part = ""
            if "Nº" in title_line:
                after_no = title_line.split("Nº", 1)[1].strip()
                # If there's a "DE " (date) after the number
                if re.search(r'\bDE\b', after_no):
                    number_part = after_no.split(" DE ", 1)[0].strip().rstrip(',')
                    year_match = re.search(r'\b20\d{2}\b', after_no)
                    if year_match:
                        year_part = year_match.group(0)
                else:
                    # No " de ", maybe number/year format or just number
                    # Stop at first space or punctuation after number section
                    m = re.match(r'([\d\./-]+)', after_no)
                    if m:
                        number_part = m.group(1).strip().rstrip(',')
                    # If number_part contains slash with year
                    if "/" in number_part:
                        # e.g. "383/2024"
                        parts = number_part.split("/")
                        # take everything before slash as number, after slash as year
                        if len(parts) == 2 and re.fullmatch(r'20\d{2}', parts[1]):
                            number_part = parts[0]
                            year_part = parts[1]
            # Clean number_part for filename (remove dots)
            number_part = number_part.replace('.', '').replace('/', '-')
            # Construct filename
            if year_part:
                # Avoid double including year if number_part already has it via dash
                if re.search(r'-20\d{2}$', number_part):
                    filename = f"{type_part}_{number_part}.txt"
                else:
                    filename = f"{type_part}_{number_part}_{year_part}.txt"
            else:
                filename = f"{type_part}_{number_part}.txt" if number_part else f"{type_part}.txt"
            # Save the text to file
            with open(filename, "w", encoding="utf-8") as f:
                f.write(full_text.strip() + "\n")
            saved_files.append(os.path.abspath(filename))
        except Exception as e:
            print(f"Error processing {url}: {e}")
    driver.quit()
    return saved_files
