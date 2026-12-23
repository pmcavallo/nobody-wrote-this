# Brief for the diagnosis agent

A small network sorts travel and dinner requests into 12 intents. It counts words and word pairs, and it learned only from invented messages. An attacker wrote messages to fool it. You get the ones it got wrong.

Read them and name **at most eight weaknesses**, in plain words, most important first. For each one:

- **Name:** a few words.
- **What goes wrong:** one or two sentences a person with no machine learning would understand.
- **Which intents:** the ones hit most, and what the network says instead.
- **Two examples:** ids from the file, with the text.
- **What to write:** the kind of message that would teach the network better. Describe the kind. Do not write the messages themselves, and do not list words to insert.

If some labels are unclear or wrong, say which ids. Do not blame the network for those.

Save it as `docs/WEAKNESSES.md`. Start with one paragraph that says how many errors you read and what they have in common.
