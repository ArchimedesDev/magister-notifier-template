# 📊 Magister Discord Notifier

Ontvang automatisch een melding in Discord zodra er een nieuw cijfer in Magister staat!  
Dit script draait **100% gratis** in de cloud via GitHub Actions—je computer hoeft dus niet aan te blijven staan en je inloggegevens blijven volledig privé binnen je eigen GitHub-account.

💜 **Vind je dit project handig?** [Steun mij op Patreon](https://patreon.com/ArchimedesDev) om nieuwe open-source tools mogelijk te maken!

---

## 🚀 Installatie in 4 stappen

### Stap 1: Maak een eigen kopie (Fork)
1. Klik rechtsboven op deze pagina op **Fork** > **Create fork**.
2. *(Aanrader voor privacy)* Ga in jouw nieuwe fork naar **Settings** > **General**, scroll helemaal naar beneden naar *Danger Zone* en zet de repository op **Private**.

### Stap 2: Maak een Discord Webhook aan
1. Open Discord en ga naar het tekstkanaal waarin je de cijfers wilt ontvangen.
2. Klik op het tandwiel naast het kanaal (**Kanaal bewerken**) > **Integraties** > **Webhooks**.
3. Klik op **Nieuwe webhook**, geef hem een naam (bijv. *Magister*) en klik op **Webhook-URL kopiëren**.

### Stap 3: Vul je gegevens in bij GitHub Secrets
Ga in jouw GitHub-repository naar **Settings** > **Secrets and variables** > **Actions** en klik op **New repository secret**. Maak de volgende **4 secrets** aan (let op de exacte hoofdletters):

| Naam van Secret | Wat vul je in? | Voorbeeld |
| :--- | :--- | :--- |
| `SCHOOL_URL` | De Magister-link van jouw school | `https://magister.net` |
| `MAGISTER_GEBRUIKERSNAAM` | Je Magister-gebruikersnaam (of school-e-mail) | `123456` of `naam@school.nl` |
| `MAGISTER_WACHTWOORD` | Je Magister-wachtwoord | `jouwwachtwoord` |
| `DISCORD_WEBHOOK_URL` | De gekopieerde Discord Webhook-URL | `https://discord.com...` |

### Stap 4: Zet GitHub Actions aan en test!
1. Ga naar het tabblad **Actions** bovenaan je repository.
2. Klik op de groene knop **"I understand my workflows, go ahead and enable them"** (GitHub zet automatische scripts op een fork standaard eerst uit).
3. Geef het script schrijfrechten om je cijfers te onthouden: ga naar **Settings** > **Actions** > **General**, scroll helemaal naar beneden naar *Workflow permissions*, kies **Read and write permissions** en klik op **Save**.
4. Ga terug naar **Actions**, klik links op **Magister Cijfer Check** > rechts op **Run workflow** > **Run workflow** om direct te testen.

Binnen een minuut ontvang je een **welkomstbericht** in Discord! Vanaf dat moment controleert het script automatisch **elke 15 minuten** op nieuwe cijfers.

---

## ❓ Veelgestelde vragen

* **Waarom krijg ik bij de eerste keer geen oude cijfers in Discord?**  
  Bij de allereerste keer opstarten slaat het script al je huidige cijfers op in `bekende_cijfers.json` zodat je Discord-kanaal niet wordt volgespamd met oude cijfers. Vanaf dat moment krijg je alleen een melding bij écht nieuwe cijfers.
* **Werkt dit ook als mijn school inlogt via Microsoft?**  
  Ja, het script gebruikt een echte browser op de achtergrond (Playwright), waardoor zowel standaard Magister-accounts als Microsoft-schoolaccounts worden ondersteund. *(Let op: als je school verplichte 2FA/Authenticator-goedkeuring bij elke login vereist, kan het automatisch inloggen worden geblokkeerd).*

---

## 💜 Support
Heb je iets aan deze tool? Overweeg dan een kijkje te nemen op mijn Patreon:  
👉 **[https://patreon.com](https://patreon.com)**
