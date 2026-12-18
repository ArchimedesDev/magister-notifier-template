# 📊 Magister Discord Notifier

Ontvang automatisch elke 15 minuten een melding op Discord (en je telefoon) zodra er een **nieuw cijfer**, **roosterwijziging** of **lesuitval** in Magister staat. Draait 100% gratis in de cloud via GitHub Actions—je computer hoeft dus niet aan te blijven staan.

> **⚠️ Belangrijk:** Deze bot werkt alleen met een Magister-account dat een **gewoon wachtwoord** gebruikt (zoals een ouderaccount). Inloggen via Google of Microsoft (SSO) wordt niet ondersteund.

---

## 🚀 Installeren in 4 stappen

### Stap 1: Maak je eigen kopie (Template)
1. Klik rechtsboven op deze pagina op de groene knop **Use this template** > **Create a new repository**.
2. Geef je project een naam (bijv. `mijn-magister-bot`).
3. Zet de repository verplicht op **Private** (heel belangrijk zodat niemand jouw opgeslagen cijfers en rooster kan zien!).
4. Klik op **Create repository**.

### Stap 2: Maak een Discord Webhook aan
1. Open Discord en maak een eigen server aan (klik links op het **+-icoon**).
2. Klik naast je tekstkanaal (bijv. `#algemeen`) op het **tandwiel-icoon** (*Kanaal bewerken*).
3. Ga naar **Integraties** > **Webhooks** > **Nieuwe webhook**.
4. Klik op **Webhook-URL kopiëren**.
5. Zet in de Discord-app op je telefoon de meldingen voor deze server op **Alle berichten**.

### Stap 3: Vul je geheime gegevens in op GitHub
1. Ga in jouw nieuwe repository op GitHub naar **Settings** > links in het menu **Secrets and variables** > **Actions**.
2. Klik op **New repository secret** en voeg deze 4 gegevens één voor één toe:
   * `MAGISTER_SCHOOL`: de naam van jouw school uit de Magister-URL (bijv. `jouwschool` uit `jouwschool.magister.net`)
   * `MAGISTER_USER`: je Magister-gebruikersnaam
   * `MAGISTER_PASS`: je Magister-wachtwoord
   * `DISCORD_WEBHOOK`: de gekopieerde Discord Webhook-URL uit Stap 2

### Stap 4: Start de bot!
1. Ga in jouw project bovenaan naar het tabblad **Actions**.
2. Klik links op **Magister Check** en rechts op **Run workflow** > **Run workflow**.
3. Zodra het bolletje een **groen vinkje** wordt, zijn je huidige cijfers opgeslagen als startpunt. Vanaf nu controleert de bot elke 15 minuten automatisch of er iets nieuws is!
