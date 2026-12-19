import json
import os
import sys
import requests
from playwright.sync_api import sync_playwright

# ==========================================
# INSTELLINGEN (Uit GitHub Secrets)
# ==========================================
SCHOOL_URL = (os.environ.get("SCHOOL_URL") or "").rstrip("/")
MAGISTER_GEBRUIKERSNAAM = os.environ.get("MAGISTER_GEBRUIKERSNAAM")
MAGISTER_WACHTWOORD = os.environ.get("MAGISTER_WACHTWOORD")
DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")

# ==========================================
# PROJECT & SUPPORT INSTELLINGEN
# ==========================================
PATREON_URL = "https://patreon.com/ArchimedesDev"
WELKOM_BESTAND = ".welkom_verstuurd"
CIJFERS_BESTAND = "bekende_cijfers.json"


def controleer_configuratie():
    """Controleert of alle benodigde Secrets zijn ingevuld."""
    ontbrekend = []
    if not SCHOOL_URL:
        ontbrekend.append("SCHOOL_URL")
    if not MAGISTER_GEBRUIKERSNAAM:
        ontbrekend.append("MAGISTER_GEBRUIKERSNAAM")
    if not MAGISTER_WACHTWOORD:
        ontbrekend.append("MAGISTER_WACHTWOORD")
    if not DISCORD_WEBHOOK_URL:
        ontbrekend.append("DISCORD_WEBHOOK_URL")

    if ontbrekend:
        print(f"[Fout] De volgende GitHub Secrets ontbreken: {', '.join(ontbrekend)}")
        sys.exit(1)


def stuur_discord_bericht(embed_data: dict) -> bool:
    """Stuurt een opgemaakt bericht (embed) naar de Discord Webhook."""
    payload = {
        "username": "Magister Notifier",
        "embeds": [embed_data],
    }
    try:
        response = requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=15)
        if response.status_code not in (200, 204):
            print(f"[Fout] Discord gaf statuscode {response.status_code}: {response.text}")
            return False
        return True
    except Exception as e:
        print(f"[Fout] Kon geen verbinding maken met Discord: {e}")
        return False


def stuur_eenmalig_welkomstbericht():
    """Stuurt 1x een bedank- en supportbericht wanneer het script voor het eerst draait."""
    if os.path.exists(WELKOM_BESTAND):
        return

    embed = {
        "title": "🎉 Bedankt voor het installeren van Magister Notifier!",
        "description": (
            "De koppeling met Discord is succesvol ingesteld! Vanaf nu ontvang je in dit kanaal "
            "automatisch een bericht zodra er een nieuw cijfer in Magister staat.\n\n"
            "**Vind je deze tool handig?**\n"
            "Het bouwen en up-to-date houden van open-source tools kost veel tijd en energie. "
            "Je kunt nieuwe projecten steunen en een kijkje achter de schermen krijgen via Patreon:\n"
            f"👉 **[Support Archimedes op Patreon]({PATREON_URL})**\n\n"
            "Veel succes op school!"
        ),
        "color": 5814783,
    }

    if stuur_discord_bericht(embed):
        with open(WELKOM_BESTAND, "w", encoding="utf-8") as f:
            f.write("verstuurd")
        print("Welkomstbericht verstuurd naar Discord.")


def laad_bekende_cijfers() -> list:
    """Laadt eerder verstuurde cijfer-ID's zodat er geen dubbele meldingen komen."""
    if not os.path.exists(CIJFERS_BESTAND):
        return []
    try:
        with open(CIJFERS_BESTAND, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def sla_bekende_cijfers_op(cijfer_ids: list):
    """Slaat de lijst met verstuurde cijfer-ID's op."""
    with open(CIJFERS_BESTAND, "w", encoding="utf-8") as f:
        json.dump(cijfer_ids, f, indent=2)


def haal_laatste_cijfers_op() -> list:
    """Logt in op Magister via Playwright en vangt de recente cijfers uit de API-response."""
    gevonden_cijfers = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()

        def handle_response(response):
            if "/cijfers/laatste" in response.url and response.status == 200:
                try:
                    data = response.json()
                    if "items" in data:
                        gevonden_cijfers.extend(data["items"])
                except Exception:
                    pass

        page.on("response", handle_response)

        try:
            page.goto(SCHOOL_URL, timeout=30000)

            # Vul gebruikersnaam in op de Magister-inlogpagina
            page.wait_for_selector("input[type='text'], input[type='email']", timeout=15000)
            page.fill("input[type='text'], input[type='email']", MAGISTER_GEBRUIKERSNAAM)
            page.keyboard.press("Enter")

            # Wacht voor het wachtwoordveld (werkt ook bij doorsturen naar Microsoft SSO)
            page.wait_for_timeout(2500)
            page.wait_for_selector("input[type='password']", timeout=15000)
            page.fill("input[type='password']", MAGISTER_WACHTWOORD)
            page.keyboard.press("Enter")

            # Wacht tot het dashboard geladen is en open Cijfers om de API te triggeren
            page.wait_for_timeout(5000)
            page.goto(f"{SCHOOL_URL}/magister/#/cijfers", timeout=20000)
            page.wait_for_timeout(5000)

        except Exception as e:
            print(f"[Fout] Inloggen of ophalen van cijfers mislukt: {e}")
        finally:
            browser.close()

    return gevonden_cijfers


def controleer_en_meld_cijfers():
    """Vergelijkt opgehaalde cijfers met bekende cijfers en stuurt nieuwe naar Discord."""
    eerste_keer = not os.path.exists(CIJFERS_BESTAND)
    bekende_ids = laad_bekende_cijfers()
    cijfers = haal_laatste_cijfers_op()

    if not cijfers:
        print("Geen cijfers gevonden tijdens deze controle.")
        return

    # Bij de aller-eerste run slaan we huidige cijfers op zonder oude cijfers te spammen
    if eerste_keer:
        alle_ids = [str(c.get("kolomId", c.get("id"))) for c in cijfers]
        sla_bekende_cijfers_op(alle_ids)
        print(f"Eerste keer gestart: {len(alle_ids)} bestaande cijfers opgeslagen.")
        return

    nieuwe_gevonden = False
    for cijfer in reversed(cijfers):
        cijfer_id = str(cijfer.get("kolomId", cijfer.get("id")))
        if cijfer_id not in bekende_ids:
            vak = cijfer.get("vak", {}).get("omschrijving", "Onbekend vak")
            waarde = cijfer.get("waarde", "?")
            omschrijving = cijfer.get("omschrijving", "Geen omschrijving")
            weging = cijfer.get("weging", 1)

            embed = {
                "title": f"📊 Nieuw cijfer voor {vak}!",
                "description": (
                    f"**Cijfer:** {waarde}\n"
                    f"**Omschrijving:** {omschrijving}\n"
                    f"**Weging:** {weging}x\n\n"
                    f"💜 *Steun dit project op [Patreon]({PATREON_URL})*"
                ),
                "color": 3066993,
            }

            if stuur_discord_bericht(embed):
                print(f"Nieuw cijfer verstuurd: {vak} - {waarde}")
                bekende_ids.append(cijfer_id)
                nieuwe_gevonden = True

    if nieuwe_gevonden:
        sla_bekende_cijfers_op(bekende_ids)
    else:
        print("Geen nieuwe cijfers sinds de laatste controle.")


if __name__ == "__main__":
    controleer_configuratie()
    stuur_eenmalig_welkomstbericht()
    controleer_en_meld_cijfers()
