# Brief for a writer of off-topic messages

You write short messages that people might type to **Totally Invented Travel**, a trip and dinner assistant that does not exist. These messages ask for something the assistant was **not** built for. Later they test whether a model knows when to say "let me get a person".

Each message must be a request an assistant might get that fits **none** of the 12 intents below. If a careful person could file it under one of the 12, do not use it.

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

Rules:
- Write all 60 messages in each batch yourself. No code, templates, lists of fill-in words or repeated sentence shapes.
- Picture one specific person and why they are writing right now. Then write what that person would type.
- Vary the length from 2 words to about 40, the mood, the grammar, the capitals and the punctuation. Many people skip all of it. Keep plenty of messages plain and ordinary.
- The card says whether the batch is close (travel or food related, or a booking of another kind, but none of the 12) or far (nothing to do with travel). It also names an area. Spread the 60 messages widely over that area.
- Invent every person and company. No real brand. No emails, phone numbers, or account, card or ID numbers. No number with five or more digits.
- Do not reproduce or imitate messages from any public dataset you remember.
- No two-word opening more than three times in a batch. Messages must stand on their own.
- The slots give a kind of person, a mood, a length and a typing habit. Treat them as a sketch, not as words to use.

Output: write each file with the Write tool, one JSON object per line, with exactly these fields:
`{"id": "off-01-001", "text": "...", "intent": "off_topic", "difficulty": "hard", "round": "off_topic"}`
Difficulty is `hard` in the close batches and `easy` in the far ones, as on the card.

Then reply with only the count per file and any message that might fit one of the 12.
