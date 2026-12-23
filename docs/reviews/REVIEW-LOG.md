# Review log

Every finding, what was done about it, and why. Reports are saved word for word next to this file.

## Review A, reviewer 1 (Stage 1)

| Finding | Severity | Decision | What changed |
|---|---|---|---|
| H1 The plan said it came before any real score | High | adopted | `4e71228`: the plan now says a planning check had scored a similar network on real data |
| H2 The second attack set was not sealed | High | adopted | `4e71228`: moved to the sealed folder, scripts show counts only, both training arms get the same filter, a separate agent will read the sample |
| M1 The leak filter could fail silently | Medium | adopted | `4e71228`: the check runs before every experiment and training stops if its list is missing |
| M2 Real test messages that copy real training | Medium | adopted | `4e71228`: Experiments 1 and 2 also report scores without those 18 |
| M3 Tuning record named passes that never ran | Medium | adopted | `4e71228`: 15 passes dropped, the passes really run are saved |
| M4 Same held-out messages for settings and threshold | Medium | adopted | `4e71228`: two separate parts, with a test |
| M5 Experiment 1 mixes source and size | Medium | adopted | `4e71228`: added a run on 1,200 invented messages |
| M6 Two repeated moves in hard messages | Medium | adopted in part | `4e71228`: writer brief changed from round 2. No automatic count, because the reviewer's own search had false hits |
| M7 Same 60 people on every card | Medium | adopted | `4e71228`: cards for rounds 2 to 12 made again with about 120 kinds of people and a third with none |
| M8 The word "better" ignored seed luck | Medium | adopted | `4e71228`: a difference must also be larger than the seed spread. Deciding comparisons named for Experiment 6 |
| L1 Unrecorded rewrites | Low | adopted | `4e71228`: listed in the round 1 quality file |
| L2 Wording of two decisions | Low | adopted | `4e71228` |
| L3 "Three separate voices" | Low | adopted | `4e71228` |
| L4 Context for the templates | Low | adopted | `4e71228`: added to the plan |
| L5 Possible crash in Experiment 5 | Low | adopted | `4e71228` |
| L6 Sealed folder not ignored by git | Low | adopted | `4e71228` |
| L7 jupyter without a version | Low | adopted | `4e71228` |
| Labels: 5 messages | Low | adopted | `4e71228`: all five rewritten |
