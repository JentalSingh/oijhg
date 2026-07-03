import time
import logging
import random
import os
from pathlib import Path
from seleniumwire import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- CONFIGURATION ---
BASE_DIR = Path(__file__).resolve().parent
TARGET_URL = "https://mail.vicepresidencia.gob.gt/form/solicitar-informacion-publica"
PDF_NAME = "Expedia-does-Guide.pdf"
PDF_PATH = r"C:\Users\JENTAL SINGH\Downloads\fri\Expedia-does-Guide.pdf"
PROXY_FILE = BASE_DIR / "proxies.txt"

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def get_random_proxy():
    """Proxies.txt se ek random proxy select karke return karta hai."""
    if not PROXY_FILE.exists():
        logging.warning("⚠️ proxies.txt nahi mili, bina proxy ke chal rahe hain.")
        return None
    
    with PROXY_FILE.open("r") as f:
        proxies = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    
    if not proxies:
        logging.warning("⚠️ proxies.txt khali hai.")
        return None
    
    proxy_str = random.choice(proxies)
    logging.info(f"🔄 Selected Proxy: {proxy_str}")
    p = proxy_str.split(':')
    
    # Format: ip:port:user:password
    return {
        'proxy': {
            'http': f'http://{p[2]}:{p[3]}@{p[0]}:{p[1]}',
            'https': f'http://{p[2]}:{p[3]}@{p[0]}:{p[1]}',
            'no_proxy': 'localhost,127.0.0.1'
        }
    }

def main():
    if not os.path.exists(PDF_PATH):
        print(f"❌ ERROR: File nahi mili path par: {PDF_PATH}")
        return

    options = Options()
    options.add_argument("--start-maximized")
    
    # Proxy rotation apply karo
    seleniumwire_options = get_random_proxy()
    
    driver = webdriver.Chrome(options=options, seleniumwire_options=seleniumwire_options)
    
    try:
        driver.get(TARGET_URL)
        WebDriverWait(driver, 60).until(lambda d: d.execute_script("return document.readyState === 'complete'"))
        
        # 1. Element locate karo
        file_input = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, "edit-adjuntar-documento-upload"))
        )
        
        # 2. JavaScript injection (Visibility fix)
        driver.execute_script("""
            var input = document.querySelector("#edit-adjuntar-documento-upload");
            input.style.display = 'block';
            input.style.visibility = 'visible';
        """, file_input)
        
        print(f"📤 Uploading: {PDF_NAME}...")
        file_input.send_keys(PDF_PATH)
        
        print("⏳ Waiting for file processing...")
        time.sleep(20) 
        
        # 3. Dynamic link extraction
        links = driver.find_elements(By.TAG_NAME, "a")
        found = False
        for link in links:
            href = link.get_attribute("href")
            if href and "files/" in href and ".pdf" in href.lower():
                print(f"\n🎉 SUCCESS! URL: {href}")
                with open("upload_result.txt", "w") as f: f.write(href)
                found = True
                break
        
        if not found: print("\n❌ Link nahi mila.")

    finally:
        driver.quit()

if __name__ == "__main__":
    main()