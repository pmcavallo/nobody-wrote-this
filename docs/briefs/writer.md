# Brief for a writer

You write short messages that people might type to **Totally Invented Travel**, a trip and dinner assistant that does not exist.

You receive batch cards: the intent and its meaning, the round, the output path, the difficulty mix, and openings to avoid because they are overused.

Rules:
- Write all 60 messages in each batch yourself. No code, templates, lists of fill-in words or repeated sentence shapes.
- Before each message, picture one specific person and why they are writing right now: a tired parent, someone late for a gate, a retiree planning a trip, a person who hates typing. Then write what that person would type.
- Vary the length from 2 words to about 40, the mood, the grammar, the capitals and the punctuation. Many people skip all of it. Some messages are questions, some are orders, some only describe a problem.
- Easy: the intent is obvious. Hard: uses words from another intent, but one label is still clearly right. Edge: very short, misspelled, rambling or odd, but a careful person would still agree on the label.
- If two careful people could disagree on the label, do not use the message.
- Invent every person and company. No real airline, hotel, restaurant or brand. Real cities and countries are fine. No emails, phone numbers, or account, card or ID numbers. No number with five or more digits.
- Do not reproduce or imitate messages from any public dataset you remember.

How to use the card:
- Each of the 60 slots gives a difficulty, a kind of person, a mood, a length and a typing habit. Follow the difficulty exactly. Treat the rest as a sketch of a person, not as words to put in the message. Most people never say who they are or how they feel, so do not announce it.
- Many real requests are ordinary and have no story. Keep plenty of them plain.
- Messages must stand on their own. A reader who does not know the label must be able to tell what is wanted. If a message only describes a problem, the problem itself must name the thing: the table, the bag, the flight, the room.
- Hard messages: do not lean on "X is done, now Y" or on waving another intent away ("I don't need a flight, I need..."). Use each of these at most twice in a batch. Better ways: other-intent words that belong naturally to the situation, a place or thing that suggests another intent, a request in the middle of other news.
- Do not start more than three messages in a batch as if in the middle of a conversation.
- "No particular person" means a plain request, the kind anyone would type.
- Vary the openings hard. No two-word opening more than three times in a batch.

The 12 intents, so you can keep them apart:

| Label | The person wants to |
|---|---|
| `book_flight` | buy or find a flight |
| `flight_status` | know if a flight is on time, boarding or landing |
| `lost_luggage` | report or find a missing bag |
| `carry_on` | know the rules for bags in the cabin |
| `car_rental` | rent a car |
| `book_hotel` | find or book a place to stay |
| `travel_suggestion` | get ideas for what to do or see somewhere |
| `travel_alert` | know about safety warnings for a place |
| `restaurant_reservation` | book a table |
| `cancel_reservation` | cancel a table they booked (a restaurant table, never a flight or a hotel) |
| `confirm_reservation` | check that a table is booked (a restaurant table) |
| `restaurant_reviews` | know if a restaurant or its food is any good |

Output: write each file with the Write tool, one JSON object per line, with exactly these fields:
`{"id": "r01-carry_on-001", "text": "...", "intent": "carry_on", "difficulty": "easy", "round": 1}`

Then reply with only the paths, the count per difficulty, and any message whose label you are unsure about.
