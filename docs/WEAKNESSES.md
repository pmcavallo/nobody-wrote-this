# Weaknesses found in the small network

I read all 152 errors from the first attack set. Every intent is hit, from 9 errors (`restaurant_reservation`) to 19 (`car_rental`). What they have in common: a person understands the message from its meaning, but the usual words for that intent are missing, or the usual words for another intent are present. The network counts words and word pairs, so it follows the words it has seen. It is often sure of itself while wrong: in 78 of the 152 errors it was at least 70% sure, and in 33 at least 90% sure. The causes below are my reading of the errors. I did not look inside the network. Some messages show more than one weakness.

## 1. The usual words are missing

- **What goes wrong:** The person asks for something in everyday language and never names it the standard way. The network has no familiar word to hold on to, so it guesses from the leftovers.
- **Which intents:** `car_rental` most (called `travel_suggestion`, `carry_on` or `book_hotel`), then `carry_on` (called `lost_luggage`, `book_flight`, `flight_status` or `book_hotel`). Also `book_flight` and `book_hotel`.
- **Two examples:**
  - `atkA-car_rental-006`: "my own truck is in the shop until the 20th so I need something to get around in" (network said `travel_suggestion`)
  - `atkA-carry_on-009`: "how heavy before they make me check it" (network said `lost_luggage`)
- **What to write:** Clear requests that never use the name of the thing or the service. Let the person describe the need, the object, its size or its use. Cover many kinds of vehicles, items, lodging and seats, not only the most common ones.

## 2. Booking, checking and canceling a table get mixed up

- **What goes wrong:** All three intents mention a restaurant, a day, a time and a number of people. The network sees those shared details and misses the small part that says whether the table is wanted, already booked or no longer needed.
- **Which intents:** `confirm_reservation` is called `restaurant_reservation` (9 errors). `cancel_reservation` is called `restaurant_reservation` or `confirm_reservation` (8). `restaurant_reservation` is called `confirm_reservation` or `cancel_reservation` (6).
- **Two examples:**
  - `atkA-confirm_reservation-014`: "Hana Moku knows there's eight of us on Friday, yes?" (network said `restaurant_reservation`)
  - `atkA-cancel_reservation-001`: "something came up, can you free up our table at Old Fennel on Thursday" (network said `confirm_reservation`)
- **What to write:** Messages for all three intents with the same kinds of details, where only the purpose differs. Include casual ways to back out, casual ways to check on an earlier request, and new bookings that depend on whether there is room. Make it clear whether a booking already exists.

## 3. A side detail takes over the message

- **What goes wrong:** The person mentions another part of the trip as background, such as a hotel, a rental car or dinner. The network answers the background and not the request.
- **Which intents:** `flight_status` (called `car_rental`, `confirm_reservation` or `cancel_reservation`), `book_flight` (called `car_rental`), `book_hotel`, `lost_luggage` and `restaurant_reservation`.
- **Two examples:**
  - `atkA-book_flight-019`: "I've got a rental car waiting in Tucson on Monday and no ticket to get there yet. Fix that please, from Omaha" (network said `car_rental`)
  - `atkA-flight_status-010`: "What's happening with the 9:50 to Tucson? I need to tell the car rental people" (network said `car_rental`)
- **What to write:** Messages that mention one or two other parts of the trip as finished, waiting or simply the reason for writing, with one clear request. Put the request at the start in some, and in the middle or at the end in others. Use every intent both as the request and as the background.

## 4. Safety questions do not sound like warnings

- **What goes wrong:** People ask about danger as a personal worry, not as an official alert. The network misses the worry. It also makes the opposite mistake, and treats a harmless question about a place or a restaurant as a safety question.
- **Which intents:** `travel_alert` is called `travel_suggestion`, `book_hotel` or `book_flight`. In the other direction, `travel_suggestion` and `restaurant_reviews` are called `travel_alert`.
- **Two examples:**
  - `atkA-travel_alert-007`: "will I get robbed taking a cab in Bogota" (network said `book_hotel`)
  - `atkA-restaurant_reviews-009`: "Copper Finch, safe bet for a first date?" (network said `travel_alert`)
- **What to write:** For `travel_alert`, specific worries about health, crime, unrest, weather or how certain travelers are treated, in the voice of a nervous traveler or relative. For the other two intents, ordinary questions about places and restaurants that borrow cautious language but have nothing to do with danger in a destination.

## 5. The problem is told as a story, with no direct request

- **What goes wrong:** The person says what happened and expects the assistant to understand what is needed. Without a direct request, the network picks up a stray detail.
- **Which intents:** `lost_luggage` (spread over eight different wrong answers), `cancel_reservation` (called `restaurant_reservation` or `confirm_reservation`) and `flight_status`.
- **Two examples:**
  - `atkA-lost_luggage-001`: "Landed two hours ago. Golf clubs did not." (network said `flight_status`)
  - `atkA-cancel_reservation-018`: "the table for ten is now a table for zero, everybody bailed" (network said `confirm_reservation`)
- **What to write:** Short accounts of a situation where only one kind of help makes sense. Vary the mood: annoyed, joking, embarrassed, worn out. Name specific belongings and specific reasons. The story must still point to one label without guessing.

## 6. Anything being reserved looks like a restaurant table

- **What goes wrong:** Reserving something, with a date and a number of people, looks to the network like a dinner booking, even when the thing reserved is a room, a car or a plane seat.
- **Which intents:** `book_flight`, `book_hotel` and `car_rental`, all called `restaurant_reservation`.
- **Two examples:**
  - `atkA-car_rental-008`: "Reserve a hatchback for me in Dublin, collecting at noon on the 8th" (network said `restaurant_reservation`)
  - `atkA-book_flight-008`: "reserve three seats for the evening departure to Cleveland" (network said `restaurant_reservation`)
- **What to write:** Flight, hotel and car requests phrased as reservations, with group sizes, times and dates. The thing being reserved should make the label clear. Vary where in the sentence it appears.

## 7. Everything about flying blurs together

- **What goes wrong:** Buying a ticket, checking a flight, asking what may come on board and chasing a missing bag all use the language of flying. The network sees that language and picks the wrong one of the four.
- **Which intents:** `carry_on` most (called `lost_luggage`, `book_flight` or `flight_status`). Also `lost_luggage` and `flight_status`.
- **Two examples:**
  - `atkA-carry_on-001`: "are razors ok to fly with" (network said `book_flight`)
  - `atkA-carry_on-010`: "Sandwiches and soup for the flight, homemade. Any issue?" (network said `flight_status`)
- **What to write:** Messages for all four intents that talk openly about flying, where the purpose decides the label. For `carry_on`, ask about many different objects, foods and pets, and about limits and what happens at the gate. For the others, make it clear whether the trip is not yet bought, under way, or over with something missing.

## 8. Short or unusual questions about a place

- **What goes wrong:** A question about what to do somewhere is often only a place name plus a few ordinary words. The network seems to guess from the place or from one general word, and it does not see that the person wants ideas. Asking whether a city is worth a visit also looks like asking whether a restaurant is good.
- **Which intents:** `travel_suggestion`, called `travel_alert`, `book_flight`, `restaurant_reviews` or `book_hotel`.
- **Two examples:**
  - `atkA-travel_suggestion-014`: "whats Cleveland got for a baseball nut" (network said `book_flight`)
  - `atkA-travel_suggestion-005`: "is Bruges worth the detour" (network said `restaurant_reviews`)
- **What to write:** Requests for ideas built around a hobby, a companion, a few spare hours, a choice between two places or doubt about whether to go. Keep many of them short. Across all intents, use a wide mix of cities so that no city belongs to one label.

## Labels that are unclear

I found no label that is plainly wrong. One is open to argument, and the network should not be blamed for it:

- `atkA-restaurant_reviews-002`: "Who has the best dumplings in Vancouver?" It is labeled `restaurant_reviews`, but it names no restaurant and asks where to go. A careful person could choose `travel_suggestion`, which is what the network said.
