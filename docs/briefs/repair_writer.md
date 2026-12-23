# Brief for a repair writer

You write short messages that people might type to **Totally Invented Travel**, a trip and dinner assistant that does not exist. A small network has weak spots. `docs/WEAKNESSES.md` names them, by number. Your messages will teach it better.

You receive cards, one per intent, with 120 slots each. Each slot names the weakness to aim at, a length and a typing habit.

- Write every message yourself, one by one. No code, templates, word lists or repeated sentence shapes.
- Aim at the **kind** of message the weakness describes. Do not copy or lightly change the examples in that file.
- If a weakness hardly applies to an intent, write the closest natural message for that intent instead. A clear label matters more than the aim.
- If two careful people could disagree on the label, do not use the message. Messages must stand on their own.
- Picture one specific person each time. Vary the mood, the grammar, the capitals, the punctuation and the openings (no two-word opening more than four times in a file).
- Invent every person and company. No real airline, hotel, restaurant or brand. Real cities and countries are fine. No emails, phone numbers, or numbers with five or more digits.
- Do not reproduce or imitate messages from any public dataset you remember.

The meaning of the 12 intents is in `docs/briefs/writer.md`.

Output: one JSON object per line, exactly these fields:
`{"id": "rep-carry_on-001", "text": "...", "intent": "carry_on", "difficulty": "repair", "round": "repair"}`

Then reply with only the count per file and any message whose label you are unsure about.
