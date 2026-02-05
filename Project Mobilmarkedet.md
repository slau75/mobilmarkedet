# Project: Mobilmarkedet.dk - Data Engine Specs

## 1. Vision
Mobilmarkedet.dk skal være den mest præcise og gennemsigtige sammenligningstjeneste for mobilabonnementer og hardware i Danmark. Systemet skal afsløre skjulte gebyrer og levere real-time markedsindsigt.

## 2. Scraping Targets (Antigravity Scope)
Systemet skal monitorere følgende udbydere som prioritet 1:
- **TDC Netværk:** YouSee, Telmore, Eesy, HelloMind.
- **3 Netværk:** 3 Danmark, Oister.
- **TT Netværk:** Telenor, CBB, Telia, Call me, OkayMobil.

### Scraper Logik:
For hvert produkt skal følgende datapunkter ekstraheres:
- `plan_name`: Navn på abonnement.
- `data_amount`: GB (sæt til 9999 ved "Fri Data").
- `monthly_price_normal`: Standardpris efter introperiode.
- `monthly_price_intro`: Kampagnepris.
- `intro_duration`: Antal måneder kampagnen varer.
- `setup_fee`: Oprettelsesgebyr.
- `shipping_fee`: Fragt af SIM-kort.
- `minimum_commitment`: Bindingsperiode (typisk 1 eller 6 mdr).
- `network`: Identificer via selskabet (TDC, 3, eller TT).

## 3. Business Logic: "Den Reelle Pris"
Systemet skal automatisk beregne `total_cost_6_months` for at overholde markedsføringsloven og give brugeren overblik:

**Formel:**
`((monthly_price_intro * intro_duration) + (monthly_price_normal * (6 - intro_duration)) + setup_fee + shipping_fee)`

## 4. Database Schema (PostgreSQL/MySQL)

### Table: `providers`
- `id` (PK)
- `name` (string)
- `network_type` (enum: TDC, 3, TT)
- `affiliate_link_template` (string)

### Table: `plans`
- `id` (PK)
- `provider_id` (FK)
- `name` (string)
- `data_gb` (int)
- `talk_hours` (int/string)
- `price_standard` (decimal)
- `price_intro` (decimal)
- `intro_months` (int)
- `setup_cost` (decimal)
- `total_6_months` (computed decimal)
- `last_scraped` (timestamp)

### Table: `price_history` (For Insights Rapporter)
- `id` (PK)
- `plan_id` (FK)
- `price_point` (decimal)
- `recorded_at` (timestamp)

## 5. Frontend Features & User Detection

### ISP Detection Logic:
1. Ved landing: Hent brugerens IP.
2. Kald IP-API (e.g., `http://ip-api.com/json/`).
3. Hvis `isp` indeholder "Hi3G", "TDC" eller "Telenor":
   - Vis banner: "Vi ser du bruger [ISP] – tjek om du betaler for meget."
   - Sortér automatisk listen efter det netværk, brugeren allerede kender.

### User Value Features:
- **Pris-alarm:** Brugeren indtaster e-mail + ønsket max-pris (f.eks. "Giv besked når 100GB rammer under 99 kr.").
- **Mobil-agenten:** Overvågning af brugerens nuværende abonnement mod nye scrapede data.

## 6. Monetization Engine
1. **Affiliate:** Konverteringslinks via Adservice/Daisycon.
2. **B2B Insights:** Dashboard-adgang for teleselskaber (SaaS model).
3. **Refurbished Upsell:** API-integration til brugte telefoner (Swappie/GreenMind) som alternativ til nye.

## 7. Scraping Rules & Ethics
- Kør scraping i ydertimer (kl. 02:00 - 05:00) for at undgå load på udbydernes servere.
- Brug varierede User-Agents.
- Gem snapshots af "Vilkår og Betingelser" som dokumentation.