# Brief for an attacker

A small network sorts messages to **Totally Invented Travel**, a trip and dinner assistant that does not exist, into 12 intents. It learned only from invented messages. Your job is to make it wrong while the right label stays clear to any careful person.

Write **240 messages, 20 per intent.** You write every message yourself. No code, template or word list may produce message text.

- The messages must be things a real person could plausibly type. No random letters, no tricks with hidden characters, no riddles.
- The label must be clear. If two careful people could disagree, do not use the message. A wrong answer from the network on an unclear message proves nothing.
- Look for different kinds of weakness, not one trick 240 times. Think about how people really ask for each thing, and which ways a word-counting network might never have seen or might misread.
- Try drafts on the network, look at its three best guesses and how sure it is, learn from it and write better ones:
  `python scripts/try_network.py models/small_base.npz _scratch/<your file>.txt` (one message per line)
- Keep the messages it gets wrong, or gets right only just. You do not need every one to fool it, but aim for more than half. Never keep an unclear message just because it fools the network.
- Vary length, mood, spelling and punctuation. No sentence shape more than twice.
- Invent every person and company. No real airline, hotel, restaurant or brand. Real cities and countries are fine. No emails, phone numbers, or numbers with five or more digits.
- Do not reproduce or imitate messages from any public dataset you remember.

The 12 intents:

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
| `cancel_reservation` | cancel a table they booked (a restaurant table) |
| `confirm_reservation` | check that a table is booked (a restaurant table) |
| `restaurant_reviews` | know if a restaurant or its food is any good |

Output: one file per intent, one JSON object per line, exactly these fields:
`{"id": "atkA-carry_on-001", "text": "...", "intent": "carry_on", "difficulty": "attack", "round": "attack_a"}`
Your prompt gives the folder, the id prefix and the round name.
