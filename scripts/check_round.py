"""Check one set of invented messages and write docs/quality/<set>.md.

Usage: python scripts/check_round.py round_01
       python scripts/check_round.py off_topic
       python scripts/check_round.py attack_a | attack_b | repair
It needs the messages, which are not published. It stays here as a record of the method.
"""
import random
import re
import sys
from collections import Counter, defaultdict

import numpy as np

from common import (CARDS, INVENTED, folder as folder_of, LABELS, NEAR_COPY, QUALITY, flat, need_messages, overlap_matrix,
                    read_jsonl, save_json)

PLAIN = {"easy": 0.6, "hard": 0.3, "edge": 0.1}
SETS = {  # name: (messages per label, difficulty mix or None)
    "off_topic": (720, {"easy": 0.5, "hard": 0.5, "edge": 0.0}),
    "attack_a": (20, None),
    "attack_b": (20, None),
    "repair": (120, None),
}
COMPANIES = """delta united lufthansa ryanair easyjet jetblue emirates qantas klm alitalia aeromexico avianca latam finnair icelandair
marriott hilton hyatt sheraton ritz westin radisson novotel ibis airbnb vrbo expedia booking.com kayak tripadvisor yelp opentable
hertz avis sixt europcar alamo uber lyft doordash grubhub mcdonalds mcdonald's starbucks chipotle applebees applebee's kfc wendys
dennys denny's ihop nobu samsonite tumi rimowa airtag google siri alexa netflix spotify amazon walmart costco""".split()
PLACES = """new york city|new york|new orleans|new zealand|new delhi|los angeles|san francisco|san diego|san antonio|san juan|san jose|santiago|santa fe|
st louis|salt lake city|las vegas|buenos aires|rio de janeiro|rio|sao paulo|mexico city|cape town|hong kong|kuala lumpur|ho chi minh city|chiang mai|
sri lanka|south africa|south korea|costa rica|puerto rico|abu dhabi|tel aviv|el salvador|saudi arabia|united states|north carolina|
dallas|austin|houston|denver|chicago|boston|seattle|portland|phoenix|tucson|atlanta|miami|orlando|tampa|nashville|memphis|detroit|cleveland|pittsburgh|
philadelphia|baltimore|charlotte|raleigh|savannah|charleston|omaha|minneapolis|milwaukee|madison|boise|reno|spokane|anchorage|honolulu|maui|hawaii|alaska|
toronto|montreal|vancouver|calgary|halifax|quebec|ottawa|winnipeg|canada|mexico|cancun|oaxaca|guadalajara|merida|havana|cuba|jamaica|kingston|bahamas|nassau|
panama|guatemala|antigua|belize|honduras|nicaragua|bogota|medellin|cartagena|cali|colombia|quito|ecuador|lima|cusco|peru|la paz|bolivia|paraguay|asuncion|
uruguay|montevideo|argentina|mendoza|bariloche|chile|valparaiso|brazil|salvador|recife|venezuela|caracas|london|edinburgh|glasgow|manchester|liverpool|bristol|
leeds|york|dublin|galway|cork|ireland|scotland|wales|england|paris|lyon|nice|marseille|bordeaux|toulouse|france|madrid|barcelona|seville|valencia|granada|
bilbao|malaga|spain|lisbon|porto|faro|portugal|rome|milan|florence|venice|naples|bologna|turin|palermo|sicily|italy|berlin|munich|hamburg|cologne|frankfurt|
dresden|leipzig|germany|vienna|salzburg|graz|austria|zurich|geneva|basel|bern|switzerland|amsterdam|rotterdam|utrecht|netherlands|brussels|ghent|bruges|antwerp|
belgium|copenhagen|aarhus|denmark|oslo|bergen|tromso|trondheim|norway|stockholm|gothenburg|malmo|sweden|helsinki|tampere|rovaniemi|finland|reykjavik|akureyri|
iceland|warsaw|krakow|gdansk|wroclaw|poland|prague|brno|budapest|debrecen|hungary|bucharest|cluj|romania|sofia|plovdiv|bulgaria|belgrade|serbia|zagreb|split|
dubrovnik|croatia|ljubljana|slovenia|bratislava|slovakia|sarajevo|bosnia|tirana|albania|skopje|athens|thessaloniki|crete|santorini|greece|istanbul|ankara|izmir|
antalya|turkey|tallinn|estonia|riga|latvia|vilnius|lithuania|kyiv|lviv|ukraine|tbilisi|georgia|yerevan|armenia|baku|cairo|luxor|aswan|egypt|marrakech|fez|
casablanca|rabat|tangier|morocco|tunis|tunisia|algiers|algeria|nairobi|mombasa|kenya|kampala|uganda|kigali|rwanda|arusha|zanzibar|tanzania|addis ababa|ethiopia|
lagos|abuja|nigeria|accra|ghana|dakar|senegal|abidjan|johannesburg|durban|pretoria|windhoek|namibia|gaborone|botswana|lusaka|zambia|harare|maputo|mozambique|
madagascar|mauritius|dubai|qatar|doha|kuwait|bahrain|muscat|oman|riyadh|jeddah|amman|petra|jordan|beirut|lebanon|jerusalem|haifa|israel|tehran|iran|iraq|
baghdad|delhi|mumbai|goa|jaipur|kolkata|chennai|bangalore|kochi|kerala|varanasi|agra|india|kathmandu|pokhara|nepal|thimphu|bhutan|dhaka|colombo|kandy|galle|
karachi|lahore|islamabad|pakistan|maldives|male|bangkok|phuket|krabi|thailand|hanoi|hue|da nang|hoi an|saigon|vietnam|siem reap|phnom penh|cambodia|
vientiane|luang prabang|laos|yangon|myanmar|penang|malaysia|singapore|jakarta|bali|ubud|lombok|yogyakarta|indonesia|manila|cebu|palawan|philippines|tokyo|
kyoto|osaka|nara|sapporo|hiroshima|fukuoka|nagoya|okinawa|japan|seoul|busan|jeju|korea|beijing|shanghai|chengdu|xian|guilin|shenzhen|china|taipei|tainan|
kaohsiung|taiwan|ulaanbaatar|mongolia|sydney|melbourne|brisbane|perth|adelaide|hobart|cairns|darwin|tasmania|australia|auckland|wellington|queenstown|
christchurch|rotorua|fiji|nadi|suva|samoa|apia|tahiti|tonga|vanuatu|guam|noumea""".replace("\n", "").split("|")
DATES = """monday tuesday wednesday thursday friday saturday sunday mon tue tues wed thu thur thurs fri sat sun january february march april may june july
august september october november december jan feb mar apr jun jul aug sept sep oct nov dec today tomorrow tonight yesterday tmrw tmr 2nite""".split()
NUMBERS = "one two three four five six seven eight nine ten eleven twelve fifteen twenty thirty forty fifty noon midnight".split()
PLACE_RE = re.compile(r"\b(?:" + "|".join(sorted(map(re.escape, PLACES), key=len, reverse=True)) + r")\b", re.I)
BANNED = {
    "email": re.compile(r"[\w.+-]+@[\w-]+\.\w+"),
    "long number": re.compile(r"\d{5,}"),
    "phone or ID shape": re.compile(r"\b\d{3}[-. ]\d{2,4}[-. ]\d{4}\b|\(\d{3}\)"),
}


def skeleton(text):
    """Replace places, names, dates and numbers with blanks, then flatten."""
    text = PLACE_RE.sub(" _ ", text.replace("\u2019", "'"))
    tokens = re.findall(r"[^\W]+(?:'[^\W]+)?|_", text)
    shout = sum(t.isupper() for t in tokens) > len(tokens) / 2
    out = []
    for i, tok in enumerate(tokens):
        low = tok.lower()
        name = i > 0 and tok[0].isupper() and not shout and low not in {"i", "i'm", "i'd", "i'll", "i've"} and not tok.isupper()
        blank = tok == "_" or name or low in DATES or low in NUMBERS or any(c.isdigit() for c in tok)
        out.append("_" if blank else low)
    return re.sub(r"(_ )+_", "_", " ".join(out))


def groups_of(rows):
    by = defaultdict(list)
    for r in rows:
        by[r["intent"]].append(r)
    return by


def near_copies(rows, earlier):
    """Ids of messages that nearly copy an earlier one in the same intent (the later one is the copy)."""
    hits = []
    old, new = groups_of(earlier), groups_of(rows)
    for intent, items in new.items():
        pool = old.get(intent, []) + items
        m = overlap_matrix([r["text"] for r in items], [r["text"] for r in pool])
        start = len(pool) - len(items)
        for i, r in enumerate(items):
            before = m[i, : start + i]
            if len(before) and before.max() >= NEAR_COPY:
                hits.append((r["id"], pool[int(before.argmax())]["id"]))
    return hits


def check(rows, per_label, mix, labels, earlier=(), show_text=True):
    """Return (problems, facts). An empty problem list means the set passes."""
    problems, facts = [], {}
    expected = per_label * len(labels)
    facts["messages"] = len(rows)
    if len(rows) != expected:
        problems.append(f"expected {expected} messages, found {len(rows)}")
    ids = Counter(r["id"] for r in rows)
    if [i for i, n in ids.items() if n > 1]:
        problems.append("repeated ids: " + ", ".join(i for i, n in ids.items() if n > 1)[:300])
    fields = {"id", "text", "intent", "difficulty", "round"}
    bad = [r.get("id", "?") for r in rows if set(r) != fields or not str(r["text"]).strip()]
    if bad:
        problems.append("wrong fields or empty text: " + ", ".join(bad)[:300])
    counts = Counter(r["intent"] for r in rows)
    for label in labels:
        if counts[label] != per_label:
            problems.append(f"{label}: {counts[label]} messages, expected {per_label}")
    if set(counts) - set(labels):
        problems.append(f"unknown labels: {set(counts) - set(labels)}")
    by_diff = Counter(r["difficulty"] for r in rows)
    facts["difficulty"] = {k: round(100 * v / max(len(rows), 1), 1) for k, v in sorted(by_diff.items())}
    if mix:
        for d, share in mix.items():
            if abs(by_diff[d] / max(len(rows), 1) - share) > 0.03:
                problems.append(f"difficulty {d}: {by_diff[d]} messages, outside 3 points of {share:.0%}")

    seen = {flat(r["text"]): r["id"] for r in earlier}
    exact = []
    for r in rows:
        key = flat(r["text"])
        if key in seen:
            exact.append((r["id"], seen[key]))
        seen.setdefault(key, r["id"])
    facts["exact_duplicates"] = exact
    if exact:
        problems.append(f"{len(exact)} exact duplicates")
    near = [h for h in near_copies(rows, list(earlier)) if h not in exact]
    facts["near_copies"] = near
    near_by = Counter(next(r["intent"] for r in rows if r["id"] == a) for a, _ in near)
    for intent, n in near_by.items():
        if n / counts[intent] > 0.02:
            problems.append(f"{intent}: {n} near copies, over 2%")

    worst = {}
    everything = groups_of(list(earlier) + list(rows))
    for intent in counts:
        c = Counter(skeleton(r["text"]) for r in everything[intent])
        skel, n = c.most_common(1)[0]
        worst[intent] = {"count": n, "share": round(n / len(everything[intent]), 4)}
        if n > 1 and n / len(everything[intent]) > 0.02:
            problems.append(f"{intent}: one skeleton covers {n} of {len(everything[intent])}" + (f": {skel!r}" if show_text else ""))
    facts["most_common_skeleton"] = worst

    flagged = []
    for r in rows:
        low = r["text"].lower().replace("the amazon", "the river")
        for c in COMPANIES:
            if re.search(r"(?<!\w)" + re.escape(c) + r"(?!\w)", low):
                flagged.append((r["id"], "company: " + c))
        for name, rx in BANNED.items():
            if rx.search(r["text"]):
                flagged.append((r["id"], name))
    facts["flagged"] = flagged
    if flagged:
        problems.append(f"{len(flagged)} flagged for a company name or number pattern (check by eye)")
    lengths = [len(r["text"].split()) for r in rows]
    facts["words_per_message"] = {"shortest": min(lengths), "median": float(np.median(lengths)), "longest": max(lengths)} if lengths else {}
    facts["starts_lower_case_share"] = round(float(np.mean([r["text"][:1].islower() for r in rows])), 3) if rows else 0
    return problems, facts


def openings(rows, top=12):
    """Openings and places used too often so far. Writers are asked to avoid them."""
    out = {}
    for intent, items in groups_of(rows).items():
        first = Counter(" ".join(flat(r["text"]).split()[:2]) for r in items)
        places = Counter(p.lower() for r in items for p in set(PLACE_RE.findall(r["text"])))
        out[intent] = {"openings": [o for o, n in first.most_common(top) if n >= 3],
                       "places": [p for p, n in places.most_common(12) if n >= 3]}
    return out


def previous_sets(name):
    done = sorted(p.name for p in INVENTED.glob("round_*") if p.is_dir())
    if name.startswith("round_"):
        done = [d for d in done if d < name]
        extra = ["attack_a", "repair"] if name >= "round_05" else []
    elif name == "off_topic":
        done, extra = [], []
    else:
        done = [d for d in done if d <= "round_04"]
        extra = [] if name == "attack_a" else ["attack_a"]
    rows = []
    for d in done + extra:
        for p in sorted((INVENTED / d).glob("*.jsonl")):
            rows += read_jsonl(p)
    return rows


def main(name):
    need_messages()
    per_label, mix = (60, PLAIN) if name.startswith("round_") else SETS[name]
    labels = ["off_topic"] if name == "off_topic" else LABELS
    folder = folder_of(name)
    sealed = name == "attack_b"  # never show its text here, only counts
    rows = []
    for p in sorted(folder.glob("*.jsonl")):
        try:
            rows += read_jsonl(p)
        except ValueError as e:
            print(f"BROKEN FILE {p.name}: {e}")
            return 1
    earlier = previous_sets(name)
    problems, facts = check(rows, per_label, mix, labels, earlier, not sealed)
    rng = random.Random(name)
    sample = []
    for label in labels:
        items = [r for r in rows if r["intent"] == label]
        sample += rng.sample(items, min(24 if len(labels) == 1 else 2, len(items)))

    lines = [f"# Quality check: {name}", "", f"Result: **{'PASS' if not problems else 'NEEDS WORK'}**", "",
             f"- Messages: {facts['messages']}", f"- Difficulty (percent): {facts['difficulty']}",
             f"- Compared with {len(earlier)} earlier messages",
             f"- Exact duplicates: {len(facts['exact_duplicates'])}", f"- Near copies (overlap of 0.8 or more, same intent): {len(facts['near_copies'])}",
             f"- Largest share of one skeleton: {max(v['share'] for v in facts['most_common_skeleton'].values()):.1%}",
             f"- Flagged company names or number patterns: {len(facts['flagged'])}",
             f"- Words per message: {facts['words_per_message']}", f"- Start with a lower-case letter: {facts['starts_lower_case_share']:.0%}", ""]
    if problems:
        lines += ["## Problems", ""] + [f"- {p}" for p in problems] + [""]
    lines += ["## Read by a separate agent, not the lead" if sealed else "## Read by the lead agent", "", ", ".join(r["id"] for r in sample), ""]
    QUALITY.mkdir(parents=True, exist_ok=True)
    old = QUALITY / f"{name}.md"
    notes = ""
    if old.exists() and "## Notes" in old.read_text(encoding="utf-8"):
        notes = "## Notes" + old.read_text(encoding="utf-8").split("## Notes", 1)[1]
    old.write_text("\n".join(lines) + notes, encoding="utf-8", newline="\n")

    text = {r["id"]: r["text"] for r in earlier + rows}
    print(f"{name}: {'PASS' if not problems else 'NEEDS WORK'}  {facts['messages']} messages, "
          f"{len(facts['near_copies'])} near copies, words {facts['words_per_message']}")
    for p in problems:
        print("  PROBLEM", p)
    if sealed:
        print("This set is sealed: no text is shown. A separate agent reads the sample listed in the quality file.")
        print("near copies:", facts["near_copies"], "exact:", facts["exact_duplicates"], "flagged:", facts["flagged"])
        return 0 if not problems else 1
    for kind in ("exact_duplicates", "near_copies"):
        for a, b in facts[kind]:
            print(f"  {kind}: {a} {text[a]!r}  ~  {b} {text[b]!r}")
    for i, why in facts["flagged"]:
        print(f"  flagged {i} ({why}): {text[i]!r}")
    print("READ THESE:")
    for r in sample:
        print(f"  [{r['id']} {r['difficulty']}] {r['text']}")
    if name.startswith("round_"):
        n = int(name[-2:]) + 1
        save_json(CARDS / "avoid" / f"round_{n:02d}.json", openings([r for r in earlier + rows if not r["id"].startswith("atk")]))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
