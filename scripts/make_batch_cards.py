"""Make the batch cards that tell a writer what kind of people to imagine.

A card sets the intent, the difficulty counts and, for each of the 60 places, a kind of
person, a mood, a length and a typing habit. It never contains message text.
Run with a fixed seed, before any real-test score exists. After the first review, rounds 2 to 12
were made again with more kinds of people and one place in three with no person at all.
"""
import random
import sys

from common import CARDS, INTENTS, save_json

SEED = 20261222
PEOPLE = """tired parent of small kids|retiree planning a big trip|college student on a tight budget|nurse coming off a night shift|
someone late for a gate|person who hates typing|first-time flyer|frequent business traveler|person dictating by voice|
non-native English speaker|teenager using a parent's account|grandparent new to apps|musician on tour|wedding guest|
couple on an anniversary|person planning for a group of friends|worried relative at home|contractor between job sites|
teacher on school break|person with a food allergy|wheelchair user|dog owner|new parent with a baby|scientist going to a conference|
person mid-argument with a partner|solo hiker|food lover|person who is lost right now|assistant booking for a boss|
photographer with heavy gear|sports fan following a team|person moving to a new city|truck driver on a day off|
someone multitasking at work|person on a train with bad signal|newly single person treating themselves|amateur chef|
person whose plans just fell apart|host with visitors coming|person who over-explains|person who only uses fragments|
polite older gentleman or lady|sarcastic person|exchange student|farmer who rarely travels|film crew member|
someone checking for a friend|volunteer on an aid trip|gym coach with a team|person celebrating a birthday|
insomniac at 3 am|person with a very early start|someone back from a long trip|person who changed their mind|
small-business owner|person afraid of flying|backpacker|cruise passenger on shore|language learner|person with a strict diet""".replace("\n", "").split("|")
MOODS = "calm|rushed|annoyed|cheerful|anxious|bored|excited|confused|exhausted|skeptical|grateful|blunt|chatty|embarrassed|hopeful|worn down".split("|")
HABITS = ("normal typing|normal typing|normal typing|all lower case|no punctuation|lower case and no punctuation|short forms like u or pls|"
          "a small typo|full careful sentences|ends with several question marks or dots|a shout in capitals somewhere|two short sentences|"
          "starts in the middle of a thought|gives an order|asks a question|only describes the problem").split("|")
LENGTHS = {
    "easy": ["2 to 4 words"] * 3 + ["5 to 8 words"] * 9 + ["9 to 14 words"] * 9 + ["15 to 25 words"] * 4 + ["26 to 40 words"],
    "hard": ["5 to 8 words"] * 4 + ["9 to 14 words"] * 6 + ["15 to 25 words"] * 5 + ["26 to 40 words"] * 2,
    "edge": ["2 to 4 words"] * 4 + ["5 to 8 words"] * 2 + ["9 to 14 words"] + ["26 to 40 words"] * 2,
}
REGIONS = ("North America|South America|Western Europe|Eastern Europe|East Asia|South Asia|Southeast Asia|the Middle East|North Africa|"
           "East or West Africa|Australia and the Pacific|the Caribbean and Central America|the Nordic countries|small towns, not big cities").split("|")
OFF_TOPIC = [
    ("close", "travel questions that fit none of the 12: visas and passports, currency, time zones, plug types"),
    ("close", "getting around without a flight or a rental car: trains, buses, ferries, taxis, directions, traffic"),
    ("close", "weather, packing for the weather, translating phrases, tipping customs"),
    ("close", "food at home: recipes, cooking times, substitutions, groceries, nutrition"),
    ("close", "bookings that are not a flight, hotel, car or table: concert tickets, a haircut, a dentist, a museum pass"),
    ("close", "airline miles, loyalty points, travel insurance, trip costs already paid, splitting a bill"),
    ("far", "home devices, alarms, timers, reminders, shopping lists, playing music"),
    ("far", "work and school: emails, meetings, homework, spreadsheets, resumes"),
    ("far", "health, fitness, sleep, pets, gardening"),
    ("far", "money and errands: bills, taxes, parcels, repairs, insurance on a home or phone"),
    ("far", "facts, history, sports, science, films, books, word meanings"),
    ("far", "small talk, jokes, feelings, questions about the assistant itself, odd or half-finished requests"),
]


MORE_PEOPLE = """accountant at year end|barista between orders|beekeeper|bus driver|carpenter|choir member|city clerk|coach of a chess club|dentist|
diver|electrician|event planner|fisher|florist|geologist|hairdresser|history teacher|home cook for ten|janitor on nights|journalist on deadline|judge at a dog show|
kite surfer|landlord|lawyer in a hurry|librarian|mail carrier|marathon runner|mechanic|midwife|miner on leave|new homeowner|nun on pilgrimage|orchestra player|painter|
person who just quit a job|pharmacist|plumber|poet|potter|priest|programmer at midnight|quilter|railway worker|receptionist|referee|sailor|security guard|
sheep farmer|skier|stand-up comic|surgeon|swimming teacher|tailor|tax adviser|tour guide off duty|translator|twin planning a joint party|vet|waiter on a day off|
widower traveling alone|window cleaner|yoga teacher|young couple with no plan""".replace("\n", "").split("|")


def slots(rng, plan, wide=True):
    people = rng.sample(PEOPLE, len(PEOPLE))
    if wide:
        people = ["no particular person, an ordinary request"] * 20 + rng.sample(PEOPLE + MORE_PEOPLE, 40)
        rng.shuffle(people)
    difficulty = [d for d, n in plan.items() for _ in range(n)]
    rng.shuffle(difficulty)
    out = []
    for i, d in enumerate(difficulty):
        out.append({"n": i + 1, "difficulty": d, "person": people[i % len(people)], "mood": rng.choice(MOODS),
                    "length": rng.choice(LENGTHS[d]), "typing": rng.choice(HABITS)})
    return out


def main():
    rng = random.Random(SEED + 1)
    plan = {"easy": 36, "hard": 18, "edge": 6}
    for r in range(1, 13):
        for intent, meaning in INTENTS.items():
            card = {"round": r, "intent": intent, "meaning": "The person wants to " + meaning,
                    "output": f"data/invented/round_{r:02d}/{intent}.jsonl", "id_pattern": f"r{r:02d}-{intent}-001 to 060",
                    "difficulty_counts": plan, "places_lean_toward": rng.sample(REGIONS, 3), "slots": slots(rng, plan, wide=r > 1)}
            if r == 1:
                continue  # round 1 was already written from the first version of the cards
            save_json(CARDS / f"round_{r:02d}" / f"{intent}.json", card)
    for b, (distance, area) in enumerate(OFF_TOPIC, 1):
        plan_b = {"easy": 0, "hard": 60, "edge": 0} if distance == "close" else {"easy": 60, "hard": 0, "edge": 0}
        card = {"round": "off_topic", "intent": "off_topic", "distance": distance, "area": area,
                "meaning": "A request an assistant might get that fits NONE of the 12 intents",
                "output": f"data/invented/off_topic/off_topic_{b:02d}.jsonl", "id_pattern": f"off-{b:02d}-001 to 060",
                "difficulty_counts": {k: v for k, v in plan_b.items() if v}, "slots": slots(rng, plan_b)}
        save_json(CARDS / "off_topic" / f"off_topic_{b:02d}.json", card)
    print("cards written:", len(list(CARDS.rglob("*.json"))))


def repair_cards(weaknesses):
    """Cards for the 1,440 repair messages: 10 batches of 12 per intent, each aimed at one numbered weakness."""
    rng = random.Random(SEED + 6)
    for intent, meaning in INTENTS.items():
        order = [1 + i % weaknesses for i in range(120)]
        rng.shuffle(order)
        aims = [{"n": i + 1, "weakness": w, "length": rng.choice(LENGTHS["hard"] + LENGTHS["easy"]), "typing": rng.choice(HABITS)}
                for i, w in enumerate(order)]
        save_json(CARDS / "repair" / f"{intent}.json", {
            "round": "repair", "intent": intent, "meaning": "The person wants to " + meaning,
            "output": f"data/invented/repair/{intent}.jsonl", "id_pattern": f"rep-{intent}-001 to 120",
            "difficulty": "repair", "weaknesses_are_numbered_in": "docs/WEAKNESSES.md", "slots": aims})
    print("repair cards written for", weaknesses, "weaknesses")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        repair_cards(int(sys.argv[1]))  # after the diagnosis: the number of weaknesses it named
    else:
        main()
