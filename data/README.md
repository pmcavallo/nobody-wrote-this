# About the invented messages

**The messages are not here.** We do not publish them, because we cannot control how they would be used.

They are short requests to a travel company that does not exist. Claude, a large language model made by Anthropic, wrote 11,280 of them one by one, under the direction of Paulo Cavallo, PhD. A script made 2,880 more from sentence patterns, for one experiment. All of them are synthetic.

| Topic | The person wants to | Written one by one | Made by a script |
|---|---|---|---|
| `book_flight` | buy or find a flight | 880 | 240 |
| `flight_status` | know if a flight is on time, boarding or landing | 880 | 240 |
| `lost_luggage` | report or find a missing bag | 880 | 240 |
| `carry_on` | know the rules for bags in the cabin | 880 | 240 |
| `car_rental` | rent a car | 880 | 240 |
| `book_hotel` | find or book a place to stay | 880 | 240 |
| `travel_suggestion` | get ideas for what to do or see somewhere | 880 | 240 |
| `travel_alert` | know about safety warnings for a place | 880 | 240 |
| `restaurant_reservation` | book a table | 880 | 240 |
| `cancel_reservation` | cancel a table they booked | 880 | 240 |
| `confirm_reservation` | check that a table is booked | 880 | 240 |
| `restaurant_reviews` | know if a restaurant or its food is any good | 880 | 240 |
| `off_topic` | something else entirely | 720 | 0 |
| **Total** | | **11,280** | **2,880** |

Three examples:

- "Gate 9 dumplings. Tasty or a mistake?" (`restaurant_reviews`)
- "hybird or electric, either is fine, to rent in Vancouver for a week" (`car_rental`)
- "Do I have to pay the whole airfair now to hold a seat to Asuncion?" (`book_flight`)

A few more are quoted in the documents, the notebook and the results, to explain something. The MIT license covers only the code, not the messages quoted anywhere in this project.

Also left out: the script that made the 2,880, the cards that told the writers what to imagine, the list of labels we changed on purpose and the list of messages we removed.

The small networks in `models/` and in the demo contain a list of common words and word pairs from the messages, but no message.

What this folder does hold: the answers of every trained model on the test messages (`sealed/preds`), and the labels a large model gave to the real test messages. Neither contains any text. `scripts/check_scores.py` uses the first to count the main scores again.

How the messages were made and checked is in the [data card](../docs/DATA-CARD.md).
