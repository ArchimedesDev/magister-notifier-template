import os
import json
import requests
from playwright.sync_api import sync_playwright

SCHOOL = os.environ["MAGISTER_SCHOOL"].replace("https://", "").replace(".magister.net", "").strip("/")
USER = os.environ["MAGISTER_USER"]
PASS = os.environ["MAGISTER_PASS"]
WEBHOOK = os.environ["DISCORD_WEBHOOK"]
STATE_FILE = "state.json"

def stuur_discord(bericht):
    requests.post(WEBHOOK, json={"content": bericht})

if os.path.exists(STATE_FILE):
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        oude_data = json.load(f)
else:
    oude_data = {"cijfers": [], "rooster": {}}

gevangen_cijfers = []
gevangen_rooster = []

def vang_data(response):
    url = response.url
    if response.status == 200 and ("/cijfers/laatste" in url or "/afspraken" in url):
        try:
            tekst = response.text()
            data = json.loads(tekst)
            items = data.get("Items") or data.get("items") or (data if isinstance(data, list) else [])
            if "/cijfers/laatste" in url and items:
                gevangen_cijfers.extend(items)
            elif "/afspraken" in url and items:
                gevangen_rooster.extend(items)
        except Exception as e:
            print("Fout bij uitlezen JSON:", e)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(locale="nl-NL")
    page = context.new_page()
    page.on("response", vang_data)

    print("Navigeren naar Magister...")
    page.goto(f"https://{SCHOOL}.magister.net", wait_until="networkidle")

    user_input = page.locator("input[type='text'], input[name*='user' i], input[id*='user' i]").first
    user_input.wait_for(timeout=15000)
    user_input.fill(USER)
    page.keyboard.press("Enter")
    page.wait_for_timeout(2500)

    wachtwoord_knop = page.get_by_text("Inloggen met wachtwoord", exact=True).first
    if wachtwoord_knop.is_visible():
        print("Klikken op: Inloggen met wachtwoord")
        wachtwoord_knop.click()
        page.wait_for_timeout(1500)

    pass_input = page.locator("input[type='password']").first
    pass_input.wait_for(timeout=15000)
    pass_input.fill(PASS)
    page.keyboard.press("Enter")

    page.wait_for_url(f"**/{SCHOOL}.magister.net/**", timeout=20000)
    page.wait_for_timeout(4000)

    page.keyboard.press("Escape")
    page.wait_for_timeout(500)

    for menu_item in ["Cijfers", "Agenda"]:
        knop = page.get_by_text(menu_item, exact=True).first
        if knop.is_visible():
            print(f"Openen: {menu_item}")
            knop.click(force=True)
            page.wait_for_timeout(4000)

    browser.close()

# 1. Cijfers verwerken
huidige_cijfers = []
for c in gevangen_cijfers:
    vak_obj = c.get("Vak") or c.get("vak") or {}
    vak = vak_obj.get("Omschrijving") or vak_obj.get("omschrijving") or vak_obj.get("Naam") or "Onbekend vak"
    waarde = c.get("Waarde") or c.get("waarde") or "?"
    omschr = c.get("Omschrijving") or c.get("omschrijving") or ""
    sleutel = f"{vak}: {waarde} ({omschr})"
    if sleutel not in huidige_cijfers:
        huidige_cijfers.append(sleutel)
        if oude_data["cijfers"] and sleutel not in oude_data["cijfers"]:
            stuur_discord(f"📊 **Nieuw cijfer: {waarde} voor {vak}**\n*{omschr}*")

# 2. Rooster verwerken
nieuw_rooster = {}
for les in gevangen_rooster:
    les_id = str(les.get("Id") or les.get("id"))
    vak_lijst = les.get("Vakken") or les.get("vakken") or []
    vakken = ", ".join([v.get("Naam") or v.get("naam") or "" for v in vak_lijst]) or les.get("Omschrijving") or les.get("omschrijving") or "Les"
    start = (les.get("Start") or les.get("start") or "")[:16].replace("T", " ")
    status = les.get("Status") or les.get("status") or 0
    uitgevallen = les.get("Uitgevallen") or les.get("uitgevallen") or status in [4, 5]
    lok_lijst = les.get("Lokalen") or les.get("lokalen") or []
    lokalen = ", ".join([l.get("Naam") or l.get("naam") or "" for l in lok_lijst])
    status_tekst = "UITGEVALLEN" if uitgevallen else (f"Lokaal {lokalen}" if lokalen else "Gepland")
    info = f"{start} - {vakken} ({status_tekst})"
    nieuw_rooster[les_id] = info

    if les_id in oude_data["rooster"] and oude_data["rooster"][les_id] != info:
        stuur_discord(f"⚠️ **Roosterwijziging / Uitval!**\nOud: {oude_data['rooster'][les_id]}\nNieuw: {info}")

with open(STATE_FILE, "w", encoding="utf-8") as f:
    json.dump({"cijfers": huidige_cijfers, "rooster": nieuw_rooster}, f, indent=2)

print("Klaar! Cijfers gevonden:", len(huidige_cijfers), "| Lessen gevonden:", len(nieuw_rooster))
