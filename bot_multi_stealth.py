#!/usr/bin/env python3
# bot_multi_stealth.py - BOT MULTIACCOUNT CON STEALTH
# Proxy SOLO per login e CSRF, SURF senza proxy!

import os
import asyncio
import time
import random
import re
import json
from datetime import datetime
from playwright.async_api import async_playwright

# ============================================================
# CONFIGURAZIONE - 6 ACCOUNT CON PROXY DIVERSI
# ============================================================

HEADLESS = True

ACCOUNTS = [
    {
        "email": "linorigardini@yahoo.com",
        "password": "TK65TR45sa!!",
        "proxy": "his6vgnisa5j:apchcys5dmsf51h@104.167.19.186:3129"
    },
    {
        "email": "veronikamicani@gmail.com",
        "password": "9514TAmane!!",
        "proxy": "his6vgnisa5j:apchcys5dmsf51h@216.26.238.229:3129"
    },
    {
        "email": "pierluigiminestroni@gmail.com",
        "password": "UY6591hg!!pame",
        "proxy": "his6vgnisa5j:apchcys5dmsf51h@65.111.31.9:3129"
    },
    {
        "email": "riamondoviscontipesaro@gmail.com",
        "password": "!!vanTE45$!",
        "proxy": "his6vgnisa5j:apchcys5dmsf51h@65.111.8.88:3129"
    },
    {
        "email": "verincavecchini@yahoo.com",
        "password": "LGHT54$!dava",
        "proxy": "his6vgnisa5j:apchcys5dmsf51h@209.50.165.218:3129"
    },
    {
        "email": "mirkovicini1976@gmail.com",
        "password": "HJ91daza!!",
        "proxy": "his6vgnisa5j:apchcys5dmsf51h@65.111.3.174:3129"
    }
]

# ============================================================
# STEALTH JS - NASCONDI L'AUTOMAZIONE
# ============================================================

STEALTH_JS = """
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined
});
Object.defineProperty(navigator, 'plugins', {
    get: () => [1, 2, 3, 4, 5]
});
Object.defineProperty(navigator, 'languages', {
    get: () => ['it-IT', 'it', 'en-US', 'en']
});
window.chrome = { runtime: {} };
const originalQuery = window.navigator.permissions.query;
window.navigator.permissions.query = (parameters) => (
    parameters.name === 'notifications' ?
        Promise.resolve({ state: Notification.permission }) :
        originalQuery(parameters)
);
"""

# ============================================================
# LOGGING
# ============================================================

def log(email, msg):
    prefix = email[:10] if email else "SISTEMA"
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [{prefix}...] {msg}", flush=True)

# ============================================================
# PARSE PROXY
# ============================================================

def parse_proxy(proxy_str):
    try:
        auth, host = proxy_str.split('@')
        user, password = auth.split(':')
        return {
            "server": f"http://{host}",
            "username": user,
            "password": password
        }
    except:
        return None

# ============================================================
# MOVIMENTI UMANI
# ============================================================

async def movimenti_umani(page):
    try:
        x = random.randint(100, 800)
        y = random.randint(100, 500)
        await page.mouse.move(x, y, steps=random.randint(5, 15))
        await asyncio.sleep(random.uniform(0.1, 0.5))
    except:
        pass

# ============================================================
# PULISCI URL
# ============================================================

def pulisci_url(url):
    url = re.sub(r'<[^>]+>', '', url)
    url = url.strip()
    url = re.sub(r'[<>\'"]', '', url)
    return url

def pulisci_ad_id(ad_id):
    ad_id = re.sub(r'<[^>]+>', '', ad_id)
    ad_id = re.sub(r'[<>\'"]', '', ad_id)
    match = re.search(r'(\d+)', ad_id)
    if match:
        return match.group(1)
    return ad_id

# ============================================================
# RISOLUZIONE CAPTCHA
# ============================================================

def carica_database():
    try:
        with open("hash_phash_db.json", "r") as f:
            return json.load(f)
    except:
        return {}

phash_db = carica_database()

async def risolvi_captcha(page, email):
    html = await page.content()
    if "Please Click Similar" not in html:
        return True
    
    log(email, "⚠️ CAPTCHA RILEVATO!")
    
    cids = [int(x) for x in re.findall(r'cid=(\d+)', html)]
    cids_unici = list(set(cids))
    log(email, f"   📌 CID disponibili: {cids_unici}")
    
    for stored_phash, cid in phash_db.items():
        try:
            img_element = await page.locator('img[src*="capimg.php"]').first
            img_data = await img_element.screenshot()
            from PIL import Image
            import io
            import imagehash
            img_pil = Image.open(io.BytesIO(img_data))
            phash = imagehash.phash(img_pil)
            phash_str = str(phash)
            
            diff = imagehash.hex_to_hash(phash_str) - imagehash.hex_to_hash(stored_phash)
            if diff <= 10:
                await page.goto(f"https://antautosurf.com/index.php?cid={cid}")
                await asyncio.sleep(2)
                log(email, f"   ✅ CAPTCHA RISOLTO! CID: {cid} (da database)")
                return True
        except:
            pass
    
    for cid in cids_unici:
        await page.goto(f"https://antautosurf.com/index.php?cid={cid}")
        await asyncio.sleep(2)
        html_test = await page.content()
        if "Please Click Similar" not in html_test:
            log(email, f"   ✅ CAPTCHA RISOLTO! CID: {cid}")
            return True
    
    log(email, f"   ❌ CAPTCHA NON RISOLTO!")
    return False

# ============================================================
# GESTISCI UN ACCOUNT
# ============================================================

async def gestisci_account(account_data):
    email = account_data["email"]
    password = account_data["password"]
    proxy_str = account_data["proxy"]
    
    log(email, "🚀 Avvio account...")
    
    proxy_config = parse_proxy(proxy_str)
    if not proxy_config:
        log(email, "❌ Proxy non valido!")
        return
    
    log(email, f"🌐 Proxy: {proxy_str.split('@')[1] if '@' in proxy_str else proxy_str}")
    
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    
    args = [
        '--disable-blink-features=AutomationControlled',
        '--no-sandbox',
        '--disable-dev-shm-usage',
        '--disable-web-security',
        '--disable-features=IsolateOrigins,site-per-process',
    ]
    
    # ============================================================
    # FASE 1: LOGIN CON PROXY
    # ============================================================
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=HEADLESS,
            proxy=proxy_config,
            args=args
        )
        
        context = await browser.new_context(
            user_agent=user_agent,
            viewport={'width': 1366, 'height': 768}
        )
        
        page = await context.new_page()
        
        await page.add_init_script(STEALTH_JS)
        
        try:
            # ============================================================
            # LOGIN CON PROXY
            # ============================================================
            log(email, "📧 Login (con proxy)...")
            await page.goto("https://antautosurf.com/", wait_until="domcontentloaded", timeout=60000)
            await asyncio.sleep(random.uniform(2, 3))
            
            await movimenti_umani(page)
            
            await page.fill('input[name="bitcoinwallet"]', email)
            await asyncio.sleep(random.uniform(0.5, 1.0))
            
            await page.click('input[type="submit"][value*="Enter"]')
            await asyncio.sleep(random.uniform(3, 5))
            
            html = await page.content()
            
            # REGISTRAZIONE
            if "Set Login Password" in html:
                log(email, "📝 NUOVO ACCOUNT! Registro...")
                match = re.search(r'name="confirm2" value="(\d+)"', html)
                if match:
                    confirm2 = match.group(1)
                    log(email, f"   ✅ confirm2 trovato: {confirm2}")
                    await page.fill('input[name="password"]', password)
                    await page.fill('input[name="passwordb"]', password)
                    await page.goto(f"https://antautosurf.com/index.php?password={password}&passwordb={password}&confirm2={confirm2}")
                    await page.wait_for_load_state("networkidle")
                    log(email, "   ✅ Registrazione inviata!")
                    await asyncio.sleep(2)
                    html = await page.content()
                else:
                    log(email, "   ❌ confirm2 NON TROVATO!")
                    return
            
            # LOGIN CON PASSWORD
            if "Please enter Password" in html:
                log(email, "🔑 Login con password...")
                await page.fill('input[name="password"]', password)
                await asyncio.sleep(random.uniform(0.5, 1.0))
                await page.click('input[value="Enter"]')
                await asyncio.sleep(random.uniform(3, 5))
                html = await page.content()
            
            log(email, "✅ Login completato!")
            
            # ============================================================
            # DASHBOARD CON PROXY
            # ============================================================
            log(email, "📊 Dashboard (con proxy)...")
            await page.goto(
                f"https://antautosurf.com/index.php?bitcoinwallet={email}&ref=",
                wait_until="domcontentloaded",
                timeout=60000
            )
            await asyncio.sleep(5)
            
            html = await page.content()
            
            # CAPTCHA
            if "Please Click Similar" in html:
                if not await risolvi_captcha(page, email):
                    log(email, "❌ Captcha non risolto!")
                    return
                await asyncio.sleep(2)
                html = await page.content()
            
            # BALANCE
            balance_match = re.search(r'btoday["\']?\s*[=:]\s*([\d.]+)', html)
            if balance_match:
                log(email, f"💰 Balance: {balance_match.group(1)}")
            
            # ============================================================
            # 🔥 PRENDI CSRF CON PROXY
            # ============================================================
            csrf_match = re.search(r'csrf_token=([a-f0-9]+)', html)
            if not csrf_match:
                log(email, "❌ CSRF non trovato! Riprovo...")
                await page.goto(
                    f"https://antautosurf.com/index.php?bitcoinwallet={email}&ref=",
                    wait_until="domcontentloaded",
                    timeout=60000
                )
                await asyncio.sleep(3)
                html = await page.content()
                csrf_match = re.search(r'csrf_token=([a-f0-9]+)', html)
                if not csrf_match:
                    log(email, "❌ CSRF non trovato dopo secondo tentativo!")
                    return
            
            csrf = csrf_match.group(1)
            log(email, f"🎫 CSRF preso: {csrf[:16]}...")
            
            # Salva cookie
            cookies = await context.cookies()
            cookie_dict = {}
            for cookie in cookies:
                cookie_dict[cookie['name']] = cookie['value']
            
            # ============================================================
            # 🔥 CHIUDI BROWSER CON PROXY
            # ============================================================
            await browser.close()
            log(email, "🔄 Browser con proxy chiuso")
            
        except Exception as e:
            log(email, f"❌ Errore fase proxy: {e}")
            await browser.close()
            return
    
    # ============================================================
    # FASE 2: SURF SENZA PROXY (CON IP DI RENDER)
    # ============================================================
    log(email, "🌐 Surf senza proxy (IP Render)...")
    
    async with async_playwright() as p2:
        browser_no_proxy = await p2.chromium.launch(
            headless=HEADLESS,
            args=args
        )
        
        context_no_proxy = await browser_no_proxy.new_context(
            user_agent=user_agent,
            viewport={'width': 1366, 'height': 768}
        )
        
        page_no_proxy = await context_no_proxy.new_page()
        
        await page_no_proxy.add_init_script(STEALTH_JS)
        
        # Imposta cookie
        for name, value in cookie_dict.items():
            await context_no_proxy.add_cookies([{
                'name': name,
                'value': value,
                'domain': '.antautosurf.com',
                'path': '/'
            }])
        
        try:
            # ============================================================
            # SURF SENZA PROXY
            # ============================================================
            log(email, "🚀 Avvio surf (senza proxy)...")
            
            key = ""
            time_val = 12
            ad_id = ""
            cycle = 0
            MAX_CYCLES = 10
            csrf_invalidi = 0
            MAX_CSRF_INVALIDI = 5
            
            while cycle < MAX_CYCLES:
                cycle += 1
                log(email, f"🔄 CICLO {cycle}")
                
                if ad_id:
                    ad_id_pulito = pulisci_ad_id(ad_id)
                else:
                    ad_id_pulito = ""
                
                params = {
                    "wallet": email,
                    "key": key,
                    "time": time_val,
                    "ad_id": ad_id_pulito,
                    "isitbad": 0,
                    "csrf_token": csrf
                }
                
                url = "https://antautosurf.com/surf.php?" + "&".join([f"{k}={v}" for k, v in params.items()])
                
                try:
                    await page_no_proxy.goto(url, wait_until="domcontentloaded", timeout=60000)
                except Exception as e:
                    log(email, f"⚠️ Errore goto: {e}")
                    await asyncio.sleep(5)
                    continue
                
                page_text = await page_no_proxy.content()
                
                if "Invalid CSRF token" in page_text:
                    csrf_invalidi += 1
                    log(email, f"❌ CSRF invalido! ({csrf_invalidi}/{MAX_CSRF_INVALIDI})")
                    
                    if csrf_invalidi >= MAX_CSRF_INVALIDI:
                        log(email, "🔄 Troppi CSRF invalidi!")
                        break
                    
                    # Ricarica dashboard per nuovo CSRF (con proxy!)
                    log(email, "🔄 Devo ricaricare CSRF con proxy...")
                    # Qui servirebbe riaprire browser con proxy, ma per ora saltiamo
                    break
                else:
                    csrf_invalidi = 0
                
                if "--_--" not in page_text:
                    await asyncio.sleep(5)
                    continue
                
                parts = page_text.split("--_--")
                if len(parts) < 4:
                    continue
                
                ad_url = pulisci_url(parts[0])
                time_val = int(parts[1])
                key = parts[2]
                ad_id = parts[3]
                
                if "connection.php" in ad_url:
                    log(email, "   📂 Test anti-bot...")
                    try:
                        await page_no_proxy.goto(ad_url, wait_until="domcontentloaded", timeout=30000)
                    except:
                        pass
                    for i in range(time_val, 0, -1):
                        print(f"   ⏳ {i}s", end="\r")
                        await asyncio.sleep(1)
                    print("   " * 20, end="\r")
                    continue
                
                log(email, f"   📢 Annuncio reale! Timer: {time_val}s")
                
                try:
                    new_page = await context_no_proxy.new_page()
                    await new_page.goto(ad_url, wait_until="domcontentloaded", timeout=15000)
                    await asyncio.sleep(1)
                except Exception as e:
                    log(email, f"   ⚠️ Errore apertura: {e}")
                
                for i in range(time_val, 0, -1):
                    print(f"   ⏳ {i}s", end="\r")
                    await asyncio.sleep(1)
                print("   " * 20, end="\r")
                log(email, f"   ✅ Timer completato!")
                
                try:
                    await new_page.close()
                except:
                    pass
                
                if cycle % 3 == 0:
                    # Ricarica dashboard per aggiornare CSRF (con proxy!)
                    log(email, "🔄 Devo aggiornare CSRF con proxy...")
                    # Qui servirebbe riaprire browser con proxy
                    # Per ora saltiamo
            
            log(email, f"✅ Completati {MAX_CYCLES} cicli!")
            
        except Exception as e:
            log(email, f"❌ Errore surf: {e}")
        finally:
            await browser_no_proxy.close()

# ============================================================
# MAIN
# ============================================================

async def main():
    print("="*60)
    print("🚀 BOT MULTIACCOUNT - PROXY SOLO PER LOGIN/CSRF")
    print("="*60)
    print(f"📋 Account: {len(ACCOUNTS)}")
    print(f"🔇 Headless: {HEADLESS}")
    print("="*60)
    print("🌐 Proxy usato solo per login e CSRF")
    print("🌐 Surf senza proxy (IP Render)")
    print("="*60)
    
    while True:
        for account in ACCOUNTS:
            await gestisci_account(account)
            await asyncio.sleep(5)
            print("─" * 60)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Arresto manuale...")
