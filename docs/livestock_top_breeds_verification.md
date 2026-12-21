# Checking the most "exceptional" livestock breeds

*Checked 19 Dec 2026 against `tables/livestock_breeds_vs_wild_trend.csv`, built from the 19 Dec 2026 FAO DAD-IS export.*

The export ranks each livestock breed by its **ratio**: the breed's young mass rate divided by the wild-mammal trend at its adult mass. Here the trend is the phylogenetic RMA fit on the Upham tree, exponent 0.846. These notes check the **ten highest-ranked breeds of each species** (40 breeds) against sources outside DAD-IS, then look for the same problems across all 348 exported breeds.

## Summary

- **Most of the top ratios come from one implausible DAD-IS value.** With outside values substituted, most fall to about 1–1.5×.
- **None of the 348 exported breeds has a reported litters/yr.** Every one is derived from the parturition interval. Among the top 40, the interval is often at or below the biological minimum, i.e. gestation plus the shortest possible time to rebreeding.
- **Pigs are above the trend, but not by 4–6×.**
  - Korean commercial lines (Yorkshire, Landrace, Duroc) list sows at 105 kg, which is market weight.
  - Commercial breeds elsewhere list 170–265 kg and still come out at 1.6–3.0×.
  - About 2–3× looks robust for pigs; no single pig breed stands out.
- **Breeds that hold up after checking:**
  - INRA 401 sheep (a deliberately prolific line);
  - Berari, Katjang and West African Dwarf goats;
  - Nelore, Motu, Binjharpuri and Pustertaler cattle, all near 1×.
- **Values look copied from one per-country template:**
  - Mongolia: every cattle breed has a 295–305 d calving interval.
  - Korea: every commercial pig line has 140 d.
  - Brazil: 9 pig breeds share 150 d and 16 sheep breeds share 240 or 250 d.
  - Several Brazilian and Korean entries are also exact duplicate pairs.

## Method and caveats

- Outside values come from web searches done on 19 Dec 2026, mostly from search-result summaries rather than full papers.
- They describe particular herds, stations and years, not necessarily the population DAD-IS reports for that country.
- "Ratio with outside values" recomputes the ratio with only the listed inputs replaced:

  young mass rate = neonate mass × litter size × 365.25 / interval

  It is a sanity check, not a replacement value.
- **Source links:** each link is the best match among the search results. For a few (the Merino schedules, Jamnapari, the Nelore ranges), an individual figure may come from a neighbouring result on the same topic. Open the source before quoting a number.
- **Not independent:** some DAD-IS entries were themselves filled in from national breed bureaus (e.g. Motu matches India's NBAGR profile exactly). Agreement with that same source confirms the transcription, not the biology.

## Pigs

Gestation is about 114 d. Gestation plus 21 d lactation plus about 5 d to oestrus gives a minimum interval of about 140 d, i.e. at most 2.6 litters/yr. Commercial farms reach 2.2–2.4 [2, 3]. Piglets average about 1.4 kg at birth [35].

| Rank | Breed (country) | Ratio | What DAD-IS says vs. outside sources | Ratio with outside values |
|---:|---|---:|---|---|
| 1–2 | KAYA-Yorkshire, Kaya-Landrace (Korea) | 6.3 | <ul><li>Mass: DAD-IS lists 115 kg (male) and 105 kg (female). Korean parity-1 sows weigh 190–240 kg at day 109 of gestation [1].</li><li>Interval: 140 d is the theoretical minimum.</li><li>Litter: 15 total born vs. about 10–12 in Korean studies [4, 5].</li><li>The two breeds are an exact duplicate pair.</li></ul> | <ul><li>3.8 with a 200 kg sow</li><li>2.8 with a 200 kg sow, 12 born and a 155 d interval</li></ul> |
| 3 | Jeju Gilgal Black Pig (Korea) | 4.7 | Korean native black pigs are described as having small litters and small bodies [6, 7]. DAD-IS gives 10.7 per litter and 147 d, values typical of commercial breeds. | not checked |
| 4 | Moura (Brazil) | 4.6 | <ul><li>Litter: 7 is consistent with Embrapa's 6.7 weaned and about 8.8 born alive [8, 9].</li><li>Mass: Moura sows are lighter than commercial genotypes [8], but no absolute weight was found.</li><li>Interval: 150 d is the Brazilian pig template value.</li></ul> | litter OK |
| 5 | KAYA-Duroc (Korea) | 4.2 | Same mass and interval as the KAYA pair. Litter 10. | same issues |
| 6 | NHSO-Yorkshire (Korea) | 3.6 | <ul><li>Same 105 kg sow mass and 140 d interval as the KAYA lines.</li><li>Litter: 16 born.</li><li>Piglets: 0.65 kg, less than half the usual 1.4 kg or so [35]. The errors partly cancel.</li></ul> | <ul><li>2.2 with a 200 kg sow</li><li>3.3 with a 200 kg sow, 1.45 kg piglets, 12 born and 155 d</li></ul> |
| 7–8 | Jadoni, Jadoni White (Korea) | 3.5 | <ul><li>Duroc-derived lines, 160 kg sows.</li><li>Interval: 152 d, near the minimum.</li><li>An exact duplicate pair.</li></ul> | 3.2 with a 200 kg sow |
| 9 | Cerdo Criollo Chimborazo (Ecuador) | 3.4 | <ul><li>Litter: 6 matches backyard criollo pigs in Loja (6–7 per litter).</li><li>Interval: 149 d is implausible for that system. Loja sows are reported to return to heat about 6 months after weaning [36].</li></ul> | 1.7 with an illustrative 300 d |
| 10 | Sorocaba (Brazil) | 3.2 | No breed-specific data found. The 150 d interval is the Brazilian template value. | not checked |

## Sheep

Gestation is about 147 d.

| Rank | Breed (country) | Ratio | What DAD-IS says vs. outside sources | Ratio with outside values |
|---:|---|---:|---|---|
| 1 | Dorper (Brazil) | 2.6 | DAD-IS lists 240 d, 2.0 per litter and 4.75 kg lambs. An East African study reports 398 d, 1.06 per litter and 3.3 kg [10, 11]. Dorpers can be lambed on an accelerated schedule, but twins as the average is doubtful. | 0.57 |
| 2 | INRA 401 (France) | 2.5 | **Holds up.** Litter size is about 2 [12, 13]. Ewes weigh about 61 kg at lambing, vs. DAD-IS's 70 kg female and 77.5 kg sex mean. The 260 d interval is unverified. | 3.1 with a 61 kg ewe |
| 3 | Crioula (Brazil) | 2.1 | No breed-specific data found. The 240 d interval is the Brazilian template value. | not checked |
| 4 | Criollo (Bolivia) | 2.1 | Ewe weight of about 26 kg and litter size of 1.0–1.2 match [14]. The 240 d interval is unverified. | not checked |
| 5 | Sjeviot (Norway) | 2.0 | Ewe weight is plausible: NordGen gives 75–85 kg [15]. Other Cheviot types average about 1.55 lambs, not 2.0. The 5 kg birth weight is high for twins. | 1.6 with 1.55 per litter |
| 6 | Horro (Ethiopia) | 2.0 | **Mostly holds.** Litter size of 1.35 matches Bako's 1.34, ewe weight of 38 kg is plausible (>33 kg), and 2.9 kg lambs is plausible [37, 38]. The 234 d interval is unverified, and DAD-IS's own range is 150–450 d. | — |
| 7 | Merina (Spain) | 1.9 | **The 195 d interval is faster than any Merino schedule found.** The intensive STAR system targets 5 lambings in 3 years (219 d), and accelerated schedules 3 in 2 years (243 d) [39, 40]. Extensive flocks often lamb once a year. | 1.5 at 243 d; 1.0 at 365 d |
| 8 | Rabo Largo (Brazil) | 1.9 | No breed-specific data found. The 250 d interval is the Brazilian template value. | not checked |
| 9 | Ideal (Polwarth) (Brazil) | 1.8 | No breed data found. A litter size of 2.0 is unverified and seems high for a wool breed (my judgement, not a sourced figure). | not checked |
| 10 | Churra (Spain) | 1.8 | Litter size: 1.48 vs. 1.23 from 23,271 Churra lambings [41]. | 1.5 |

## Goats

Gestation is about 150 d.

| Rank | Breed (country) | Ratio | What DAD-IS says vs. outside sources | Ratio with outside values |
|---:|---|---:|---|---|
| 1 | Dhofari (Oman) | 2.4 | The only study found compares it with other Omani breeds, without absolute figures [16]. | not checked |
| 2 | Katjang (Malaysia) | 2.4 | **Mostly holds.** Local Malayan goats have a 259 d kidding interval [17], and birth weight of about 1.3 kg matches [18]. | 2.2 |
| 3 | West African Dwarf (Ghana) | 2.1 | **Mostly holds.** Ghanaian flocks average 284 d, 1.8–2.1 per litter, 1.2–1.6 kg kids and about 20 kg does [19, 20, 21]. | 1.7 |
| 4 | Berari (India) | 2.0 | **Holds up.** A field study gives a 241 d kidding interval and 59% twinning [22]. | — |
| 5 | Malya (Tanzania) | 1.8 | Doe weight (32–34 kg) and birth weight (2.4 kg) match. Malya studies report 1.2–1.4 per litter, and Tanzanian goats typically kid every 12 months [23, 24]. | 0.98 with 1.3 per litter and 365 d |
| 6 | Newala (Tanzania) | 1.7 | No Newala data found. A litter size of 2.2 is high for Small East African goats, which typically kid every 12 months [23, 42]. | 1.2 at 365 d |
| 7 | Papua New Guinea Goat | 1.7 | No PNG data found. | not checked |
| 8 | Ujiji (Tanzania) | 1.7 | Ujiji goats are noted for high twinning [42], which supports the 2.1 litter size. Interval as for Newala. | 1.1 at 365 d |
| 9 | Bhuj (Brazil) | 1.7 | No litter-size data found [43]. The 2.0 litter is unverified. | not checked |
| 10 | Jamnapari (Malaysia) | 1.6 | DAD-IS lists 230 d, 1.25 per litter and 4.5/3.5 kg kids. Indian data give 389 d, 1.21 per litter and about 2.8–3.0 kg kids [44]. | 0.68 |

## Cattle

Gestation is about 283–286 d [29]. Herd calving intervals are typically 365–435 d [30, 31, 45].

| Rank | Breed (country) | Ratio | What DAD-IS says vs. outside sources | Ratio with outside values |
|---:|---|---:|---|---|
| 1 | Jersey (Korea) | 1.7 | **1.5 calves per calving is impossible.** Dairy cattle twin in 2–6% of calvings [25, 26]. | 1.1 with 1 calf |
| 2 | Azawak (Niger) | 1.3 | Toukounous station records give a 424 d calving interval, not 330 d [27, 28]. | 0.99 |
| 3 | Hereford (Mongolia) | 1.2 | A 300 d interval is only about 15 d longer than gestation. Hereford herds average 368–394 d [30, 31]. | 0.94–1.02 |
| 4 | Binjharpuri (India) | 1.2 | **Roughly holds.** DAD-IS's 255 kg male weight matches a 2025 field study [32]. The calving interval of 410 d matches the 412–422 d found [32, 33]. A lower-weight table in the same search result (167 kg female, 13.8 kg calf) is probably Binjharpuri's. A second table there (172/137 kg, 422 d) is Motu's, not Binjharpuri's. | 1.1 with the lower weights |
| 5 | Kazakh white head (Mongolia) | 1.1 | Same 300 d Mongolian interval. Cow weight of 550 kg matches [34]. | 0.91 at 365 d |
| 6 | Nelore (Malaysia) | 1.1 | **Holds.** 420 d and a 400 kg cow are within the Nelore ranges of 359–460 d and 400–460 kg [46]. | — |
| 7 | Pustertaler Sprinzen (Austria) | 1.1 | **Holds.** The 700/1000 kg weights are above the breed's 500–650/800–900 kg [47], and correcting them slightly *raises* the ratio. | 1.2 |
| 8 | Motu (India) | 1.0 | **Holds**, but not independently. DAD-IS matches the NBAGR 2009 profile exactly: 172/137 kg, 12.2/11.5 kg calves, 422 d [48]. | — |
| 9 | Saavedreño (Bolivia) | 1.0 | Birth weight of 30.4 kg matches CIAT's 31 kg [49]. The 405 d interval is unverified. | — |
| 10 | Black and White (Holstein) (Mongolia) | 1.0 | Same 300 d Mongolian interval. Holstein herds average about 390–435 d [45]. | 0.76 at 400 d |

## Patterns across all 348 exported breeds

- **Parturition interval near the minimum.**
  - Pigs: 9 of 50 breeds have intervals less than 31 d longer than gestation (4 of them in the pig top 10).
  - Cattle: 3 of 106 have intervals less than 45 d longer than gestation, all in the top 10 (the three Mongolian breeds).
  - Sheep and goats: only 1 breed each is less than 60 d over gestation, so for them the problem is intervals that are short but not impossible, and those can't be caught by a floor.
- **Shared per-country values.** Within one species and country, several breeds often have exactly the same interval:
  - Türkiye sheep: 28 breeds at 365 d;
  - Brazil: 17 cattle breeds at 395 d, 9 pig breeds at 150 d, and 8 sheep breeds each at 240 and 250 d;
  - Mongolia: 3 cattle breeds at 300 d;
  - Korea: 4 pig breeds at 140 d.

  Values like 365 d may just be honest rounding. Values at the biological minimum (Mongolia, Korea) are not.
- **Pig sow mass.**
  - The median listed female pig mass is 110 kg.
  - Of the 16 commercial-breed pig entries (Yorkshire/Large White, Landrace, Duroc, Hampshire, Berkshire), 5 list sows under 150 kg: four Korean commercial lines at 105 kg and one Korean black pig at 110 kg.
  - The rest list 170–265 kg.
- **Litter mass relative to the mother.**
  - Most extreme: the KAYA pair at 17.5% of female mass.
  - Livestock 95th percentiles: 8–14%.
  - Wild mammals over 20 kg: median 6%, 95th percentile 13.5%.
  - This catches some of the same breeds but does not separate errors cleanly: INRA 401 and Katjang are also high and appear genuine.
- **Cattle litter size above 1.1.** Only Korean Jersey.

## Restricting to wealthy countries (sensitivity check)

Restricting to countries with strong national recording removes most of the suspect entries, but also most of the data. To be exported, a breed needs female weight, birth weight, litter size and parturition interval all filled in. Coverage among cattle, pig, sheep and goat breeds:

| Country | Breeds in DAD-IS | With a parturition interval | With all four fields |
|---|---:|---:|---:|
| United States | 158 | 0 | 0 |
| United Kingdom | 277 | 0 | 0 |
| Germany | 193 | 5 | 0 |
| France | 214 | 34 | 4 |
| Spain | 153 | 72 | 17 |
| Austria | 93 | 26 | 16 |
| Norway | 50 | 13 | 5 |
| Netherlands | 177 | 4 | 1 |

Australia, Belgium, Canada, Denmark, Finland, Ireland, Italy, New Zealand, Sweden and Switzerland contribute no breeds with all four fields either.

The remaining subset is 43 of 348 breeds: 7 cattle, 6 pigs, 22 sheep and 8 goats, all from Austria, France, the Netherlands, Norway and Spain.

| Species | Breeds in subset | Median ratio, subset | Range | Median ratio, all 348 |
|---|---:|---:|---|---:|
| Pigs | 6 | 1.9 | 1.5–2.8 | 2.05 |
| Cattle | 7 | 0.86 | 0.70–1.1 | 0.80 |
| Sheep | 22 | 1.45 | 0.42–2.5 | 1.1 |
| Goats | 8 | 0.81 | 0.61–1.4 | 1.0 |

- **Template values are gone.** Korea, Mongolia and Brazil are not in the subset.
- **Remaining suspect entries:** Merina (Spain; a 195 d interval), Churra (Spain; 1.48 per litter) and Sjeviot (Norway; 2.0 per litter and 5 kg lambs).
- **The pig values are plausible.** Sows weigh 118–283 kg and intervals are 165–210 d. One breed is Austrian Landrace; the other five are Spanish native breeds. Pigs still come out at about 2× the wild trend, which independently supports the main result.
- **Drawbacks:**
  - Too few pig and cattle breeds to fit a trend.
  - Almost all come from two countries.
  - The subset is mostly native and heritage breeds; only one commercial breed survives per species (Austrian Landrace; Fleckvieh cattle).
  - Country is not a quality guarantee, since Merina and Churra come from Spain.

Use: a sensitivity check, not the main dataset.

## Possible filters (not implemented; decision pending)

Effect of filters 1–4 together: they flag 18 of 348 breeds. Species median ratios barely move:

| Species | Median ratio, all breeds | Median ratio, filters 1–4 |
|---|---:|---:|
| Cattle | 0.80 | 0.80 |
| Goats | 1.0 | 1.0 |
| Sheep | 1.1 | 1.1 |
| Pigs | 2.05 | 1.9 |

So the filters matter for claims about individual breeds, not for species-level results.

1. **Minimum parturition interval:** gestation plus a minimum time to rebreeding (31 d for pigs, 45 d for cattle, sheep and goats). Catches 12 breeds: 9 pigs and the 3 Mongolian cattle breeds. It cannot catch values that are short but possible (Dorper 240 d, Merina 195 d).
2. **Cattle litter size cap** at about 1.1 (drop, or clamp to 1). Catches 1 breed: the Korean Jersey.
3. **Exact duplicates within a species:** keep one of each pair. Removes 6 breeds (see the TODO in `preprocess_fao`).
4. **Commercial pig lines listed at market weight:** breed or transboundary name Yorkshire, Large White, Landrace, Duroc, Pietrain or Hampshire, with sow mass under 150 kg. Catches the 4 Korean lines. A plain mass cutoff would remove genuinely small native pigs.
5. **Country template values** (flag only): an interval shared by 3 or more breeds of one species in one country. This also catches honest rounding, e.g. 28 Turkish sheep breeds at 365 d.
6. **Litter mass over about 14% of female mass** (flag only): about the 95th percentile for wild mammals over 20 kg. This also flags genuinely prolific breeds (INRA 401, Katjang).
7. **Prefer reported litters/yr:** not possible, since none of the 348 breeds has one.

Suggested: implement 1–4 as logged config filters, and add 5–6 as a `qc_flags` column in the livestock export.

## Follow-up: Jeju Gilgal Black Pig and Moura (2026-12-19)

These were the two top pig breeds after the configured filters, at about 6.2–6.3× the phylo RMA trend on female mass. In both, the DAD-IS female weight is about half the sow's real weight. Nothing has been changed yet.

**Jeju Gilgal Black Pig (Korea; Jeju native × Berkshire).** DAD-IS gives females 104 kg, litter 10.7 at 1.3 kg, and a 147 d interval.
- The female weight is a slaughter weight. The record's own carcass (80 kg at 74% dressing) works out to 108 kg live. The Jeju livestock institute says native pigs are slaughtered at about 100 kg (9 months).
- No measured Gilgal sow weight has been found. The native parent's mature weight is 70–80 kg (institute page), so the cross's sows are probably heavier than 104 kg.
- The 147 d interval is near the pig minimum of about 140 d. For the native breed, the institute gives 1.9 farrowings/yr (40 d lactation) against 2.1–2.4 for improved pigs. Its other table's "128 d breeding interval" can't be right, since gestation plus lactation already comes to 153 d.

**Moura (Brazil).** DAD-IS gives females 89 kg, litter 7 at 1.75 kg, and a 150 d interval (flagged `template_interval`).
- Embrapa's trial measured first-litter Moura sows at **187.8 ± 6.5 kg at farrowing** and 175.6 kg at weaning, with 8.58 born, a 114 d gestation and about 25 d lactation (Comunicado Técnico 589, 2022, Table 5). Embrapa's 2025 breed guide says gilts should be mated only above 115 kg, after 240 d.
- The record contradicts itself: its 65 kg carcass at 49% dressing implies 133 kg live.
- A 150 d interval fits Embrapa's intensive herd, not the backyard, uncontrolled-mating system the record describes.

**Ratios with literature values** (rate = birth weight × litter × litters/yr; ratio against the phylo RMA trend):

| Scenario | Rate (kg/yr) | Ratio |
|---|---:|---:|
| Jeju, DAD-IS as is | 34.6 | 6.3 |
| Jeju, sow 150 kg (guess) | 34.6 | 4.7 |
| Jeju, sow 180 kg (guess), 2.2 litters/yr | 30.6 | 3.7 |
| Moura, DAD-IS as is | 29.8 | 6.2 |
| Moura, 188 kg and 8.58 born, 150 d | 36.6 | 4.2 |
| Moura, same with 1.4 kg birth weight | 29.2 | 3.4 |

**Candidate flag (not implemented):** female weight ≤ 1.1 × carcass weight ÷ dressing %, meaning the female weight is probably a slaughter weight. This can only be tested for the 185 of 328 breeds that have both fields.
- It flags 64 of them: 17 pigs, 19 cattle, 14 goats and 14 sheep.
- Among pigs it catches Jeju, Moura, Criollo Chimborazo (the top 3), and Sorocaba, Piau and Monteiro.
- For ruminants it should be a flag only: a mature cow can legitimately weigh about the same as a slaughtered steer.

## Follow-up: small-ruminant litter sizes (2026-12-21)

The genus litter-size talk figure showed one sheep breed with a litter of 8 and goat breeds reaching triplets. Here are the highest litter sizes in the derived FAO data. Out of 2,632 sheep records, 90 have a litter of 2 or more and 12 have 2.5 or more. Out of 1,377 goat records, 55 have 2 or more and 3 have 2.5 or more.

| Species | Breed (country) | Litter size | Assessment (from memory, not yet checked against sources) |
|---|---|---|---|
| Sheep | Dzhaidara (Tajikistan) | 8.75 | Almost certainly an entry error. It is a fat-tailed Central Asian breed, and such breeds mostly have single lambs. The value may be a misplaced decimal or a lambing percentage. |
| Sheep | Kymi (Greece) | 3.5 | Suspicious. Kymi is a dairy breed with moderate prolificacy. |
| Sheep | Booroola Leicester, Booroola Merino, Romanov, Finnsheep (Suomenlammas, Kainuunharmas), Arcotts | 2.5–3.1 | Plausible. These are prolific breeds or carry the FecB allele. |
| Goat | Nigerian Dwarf (USA) | 3.0 | High but possible. The breed is known for triplets; published means are nearer 2–2.5. |
| Goat | Shami (Syria), Mzabite (Algeria) | 2.5 | High-ish but plausible. |

No current filter or flag catches these records, because there is no litter-size cap for any species. Options:

1. Flag small-ruminant litters above about 4. This is a judgment threshold, roughly the most prolific breeds' mean. It would catch only Dzhaidara.
2. Drop Dzhaidara and note why.
3. Verify Dzhaidara, Kymi and Nigerian Dwarf against sources first.

The user chose to leave it for now. Nothing is implemented.

## Follow-up: rabbits (2026-12-21)

Rabbits were added to the pipeline as a fifth livestock species. Eleven DAD-IS breeds have every input. Nine are French, and seven of those are commercial or research lines (HYCOLE, HYPHARM, INRA), listed at 11–18× the wild trend.

**Kit weights.** Two French breeds list kits far too heavy: Russe at 209 g from a 2.6 kg doe, and Feu at 192.5 g from a 2.7 kg doe, 7–8% of the doe's mass. No wild leporid in Ernest 2003 exceeds 6.2% (*Romerolagus diazi*). The wild rabbit is at 2.5%, and the commercial lines at 1.6–1.9%. Typical rabbit kits weigh about 50–70 g; the heaviest reported in the literature I found is about 92 g, in a crossbred. No breed-specific data were found for Russe or Feu. A rabbit cap of 0.065 on kit weight relative to the doe (config `max_neonate_to_adult_ratio_by_species`; judgment) now removes these two kit weights.

**The 42-day interval is a schedule, not an outcome.** Twelve French lines list exactly 42 d, the standard French rhythm. National farm recording (ITAVI, RENACEB) shows what farms achieve:

| | RENACEB 2015 (Hurand 2016) | RENACEB 2024 (ITAVI, Jan 2026) |
|---|---|---|
| Coverage | 769 farms, about 500,000 does | 356 farms, 246,307 does (76% of French slaughter) |
| Breeding schedule | 42 d single batch: 94% of farms | 42 d: 91% of does; 49 d: 9% |
| Kindlings per insemination | 82.6% | 84.9% |
| Total born per litter | (10.69 in 2014) | 10.6 |
| Born alive per litter | 10.08 | 9.9 |
| Rabbits produced per litter | 7.86 | 8.0 |
| Rabbits produced per doe per year | 53.4 | 54.6 |
| Litters per doe per year (produced per doe ÷ produced per litter) | 6.8 | 6.8 |

The 42-day schedule implies 8.7 litters a year. Farms achieve about 6.8, so the DAD-IS commercial lines overstate young per year by about 1.3× (for example, INRA 1777: 10.4 × 8.7 = 90 kits a year, against 9.9 × 6.8 = 68 nationally).

**Vetted record added: `fr_renaceb` (French commercial does).** It combines three sources:

| Trait | Value | Source |
|---|---|---|
| Born alive per litter | 9.9 | RENACEB 2024, p. 4 |
| Litters per doe per year | 6.8 (54.6 produced per doe per year ÷ 8.0 produced per litter) | RENACEB 2024, p. 4 |
| Kit birth mass | 58 g (SD 13 g; 29,207 kits, 3,237 litters; weighed within 24 h) | Garreau et al. 2008, Section 2.1 |
| Doe mass | 3,952 g (at 3rd kindling, conventional ad libitum rearing) | Rommers 2003, Ch. 5 Table 4 |

That gives 67.6 young/yr and 3,919 g/yr. The wild trend at 3,952 g predicts 426 g/yr, so the record sits at **9.2×** the trend. The FAO DAD-IS rabbit breeds have a geometric mean of 6.9× and a range of 1.3–18×. The vetted doe stands at the top of the FAO spread, above both pig records (4.6–5.0×).

Caveats:
- **The doe weight is from a Dutch New Zealand White strain, not French hybrids.** Rommers gives 4.5–5 kg for mature medium-sized hybrids (Ch. 3). A 4.5 kg doe would lower the fold to about 8.3×.
- **The kit birth mass is from a French maternal line, not the national herd.** Garreau et al. weighed AGP22 does (Grimaud Frères), a line selected for litter size, on an experimental farm.
- **Litters per year are inferred, not reported.** Both counts in 54.6 / 8.0 are of rabbits sold, so losses before sale cancel. The result is kindlings per average doe present, which includes empty and replacement does. That is why it falls below the 8.7 a strict 42-day rhythm implies.

Sources:
- J. Hurand (2016). L'élevage de lapins de chair en France: résultats technico-économiques 2015. *TeMA* n°40 (ITAVI). https://www.l214.com/wp-content/uploads/2022/02/performanceslapins2015_hurand_tema40-1.pdf
- ITAVI (January 2026). Gestion technico-économique, programme RENACEB: synthèse complète 2024, filière lapins de chair en France (collection Références). Provided by the user.
- H. Garreau, G. Bolet, C. Larzul, C. Robert-Granié, G. Saleil, M. SanCristobal, L. Bodin (2008). Results of four generations of a canalising selection for rabbit birth weight. *Livest. Sci.* 119:55–62. doi:10.1016/j.livsci.2008.02.009. Provided by the user.
- J.M. Rommers (2003). Strategies for rearing of rabbit does. PhD thesis, Wageningen University. Provided by the user.
- M. Theau-Clément, F. Lebas, C. Boiti, G. Brecchia, P. Mercier (2008). *World Rabbit Sci.* 16:65–72 (35-day rhythm, insemination 4 d after kindling; source of the 4-day rebreeding minimum).

## Sources

1. [Korean sow body weight by parity (AJAS 2016)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4852242)
2. [Farrowing cycle and theoretical maximum](https://pmc.ncbi.nlm.nih.gov/articles/PMC4382856)
3. [Penn State: swine reproductive herd management](https://extension.psu.edu/swine-reproductive-herd-management)
4. [Korean Duroc/Landrace/Yorkshire reproduction](https://pmc.ncbi.nlm.nih.gov/articles/PMC8147943)
5. [Landrace sow litter sizes (Korea)](https://koreascience.kr/article/JAKO200310103430474.pdf)
6. [Jeju black pig parity study](https://mslib.jejunu.ac.kr/handle/2020.oak/21790)
7. [Korean native black pig review](https://pmc.ncbi.nlm.nih.gov/articles/PMC7322648)
8. [Embrapa: Moura sows](https://www.alice.cnptia.embrapa.br/alice/bitstream/doc/1153955/1/final6087.pdf)
9. [UNESP: Moura sows, semi-intensive system](https://repositorio.unesp.br/handle/11449/144523)
10. [Dorper reproduction, East Africa](https://pmc.ncbi.nlm.nih.gov/articles/PMC10559322)
11. [FAO Dorper profile](https://fao.org/docrep/pdf/009/t0376e/t0376e16.pdf)
12. [INRA 401 line (EAAP 2011)](https://docs.eaap.org/2011/S32_Francois.pdf)
13. [INRA 401 performance (INRA Prod. Anim.)](https://productions-animales.org/article/download/4300/12825/31089)
14. [Criollo sheep](https://en.wikipedia.org/wiki/Criollo_sheep)
15. [NordGen: Norwegian Cheviot](https://www.nordgen.org/our-work/farm-animals/nordic-native-breeds/norwegian-cheviot/)
16. [Comparative performance of Omani goats and sheep](https://resolve.cambridge.org/core/journals/journal-of-agricultural-science/article/comparative-performance-of-omani-goats-and-sheep/B04A28D3AD7CECD11509F2EDE47E93AA)
17. [Goats in Malaya (Kassel University Press)](https://www.uni-kassel.de/upress/online/frei/978-3-89958-074-7.volltext.frei.pdf)
18. [Boer and Katjang goats (UMS)](https://eprints.ums.edu.my/id/eprint/24532/1/Productive%20and%20reproductive%20performance%20of%20boer%20and%20katjang%20goat%20at%20FSA%20farm.pdf)
19. [West African Dwarf goats, Ghana (GJAS)](https://ajol.info/index.php/gjas/article/view/179638/168996)
20. [West African Dwarf goats (LRRD)](https://lrrd.org/lrrd26/1/haga26013.htm)
21. [FAO: West African Dwarf goats](https://www.fao.org/4/x5555e/x5555e07.htm)
22. [Berari goats (Indian Journal of Small Ruminants)](https://indianjournals.com/article/ijsr-20-1-002)
23. [Malya goats (Trop. Anim. Health Prod. 2022)](https://link.springer.com/article/10.1007/s11250-022-03074-1)
24. [FAO: Malya goats](https://www.fao.org/4/x5520b/x5520b19.htm)
25. [Twinning in cattle](https://pubmed.ncbi.nlm.nih.gov/2384380/)
26. [Twinning in dairy cattle review](https://pmc.ncbi.nlm.nih.gov/articles/PMC8002547)
27. [Azawak at Toukounous (CIRAD)](https://revues.cirad.fr/index.php/REMVT/article/view/9564)
28. [Azawak (Trop. Anim. Health Prod.)](https://link.springer.com/content/pdf/10.1007/s11250-015-0871-y.pdf)
29. [Hereford gestation length](https://hereford.org/static/files/0114_GestationLength.pdf)
30. [New Zealand beef herd intercalving intervals](https://www.cambridge.org/core/journals/animal-science/article/calving-dates-and-subsequent-intercalving-intervals-in-new-zealand-beef-herds/AB0F6FA74E979E1DAF78BFE96A89D0E7)
31. [Hereford dams: calving date and production traits](https://cambridge.org/core/journals/animal-science/article/factors-affecting-calving-date-and-its-relationship-with-production-traits-of-hereford-dams/D5B64169B939479C931C699E03D8FF6B)
32. [Binjharpuri cattle in its native tract (JLB)](https://epubs.icar.org.in/index.php/JLB/article/view/157667)
33. [Binjharpuri production performance (IJAnS)](https://epubs.icar.org.in/index.php/IJAnS/article/view/128486)
34. [Kazakh Whiteheaded](https://en.wikipedia.org/wiki/Kazakh_Whiteheaded)
35. [Teagasc: piglet birth weight](https://teagasc.ie/news--events/daily/are-we-looking-beyond-the-number-of-piglets-born-alive/)
36. [Backyard criollo pigs, Loja (UNL thesis)](https://dspace.unl.edu.ec/jspui/bitstream/123456789/26120/1/Sandy%20Geomara%20Valarezo%20Feijoo.pdf)
37. [Horro sheep: litter size and reproductive performance](https://agris.fao.org/search/en/records/64746b5679cbb2c2c1afa526)
38. [Horro ewe productivity vs. body weight](https://agris.fao.org/search/ru/records/6472253177fd37171a72ad8f)
39. [Accelerated lambing in extensive Merino flocks (CIHEAM)](https://ressources.ciheam.org/ressources/om/pdf/a27/96605593.pdf)
40. [STAR accelerated lambing on dehesa Merino farms](https://dialnet.unirioja.es/descarga/articulo/3862238.pdf)
41. Churra and Lacaune prolificacy: [Abecia & Palacios](https://agris.fao.org/search/en/records/675996a8c7a957febdfd7649); see also [SJAR](https://sjar.revistas.csic.es/index.php/sjar/article/view/2030)
42. [Tanzanian indigenous goats](https://pmc.ncbi.nlm.nih.gov/articles/PMC8770372)
43. [Productivity of Bhuj goats (Embrapa)](https://apct.sede.embrapa.br/pab/article/view/16298)
44. [Jamunapari goats, India](https://indianjournals.com/article/ijsr-9-2-007)
45. Holstein calving intervals: [Michigan State thesis, 395 d](https://d.lib.msu.edu/etd/7844/FULL_TEXT/view); [Iranian herds, 389–435 d](https://link.springer.com/content/pdf/10.1007/s11250-009-9313-z.pdf)
46. [Nelore cow reproductive performance](https://www.scielo.br/j/rbz/a/9hwHMbJctNpgjpQBT5tZ84G/?lang=pt)
47. [Pustertaler Sprinzen](https://en.wikipedia.org/wiki/Pustertaler_Sprinzen)
48. [NBAGR Motu breed profile (IJAnS)](https://epubs.icar.org.in/index.php/IJAnS/article/download/1527/466/3062)
49. [Saavedreño herd at CIAT (Engormix)](https://www.engormix.com/ganaderia/razas-carniceras-bovinos/seleccion-vientres-bovinos-elite_a42881/)
50. [Jeju livestock institute: Jeju black pig](https://www.jeju.go.kr/livestock/content/blackpig.htm)
51. [Embrapa Comunicado Técnico 589 (2022): national pig breeds, Table 5 Moura sows](https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1142667/1/COT589-corrigido-1.pdf)
52. [Embrapa (2025): Raça de suínos Moura, informações e recomendações](https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1182201/1/final10511-RACA-DE-SUINOS-MOURA.pdf)
