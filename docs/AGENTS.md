# Who did what

Every agent in this project is the same large language model, Claude, running as Claude Code. What changes from one agent to the next is the job, the instructions and what it was told to open. Paulo Cavallo, PhD directed the project. The idea and the limits were his. He worked out the design with Claude and approved it. Claude wrote the messages, the code and the documents. One lead agent ran the night: it built the project, launched the others and checked their work.

```mermaid
flowchart TD
    P[Paulo: idea, limits, direction] <--> G[Design: worked out by Paulo with Claude]
    G -->|approved by Paulo| L[Lead agent: code, checks, training, documents]
    L -->|batch cards| W[Writers: 60 messages per batch]
    W --> C{Checks after every round}
    C -->|fail: rewrite| W
    C -->|pass| T[Two models, trained on invented messages]
    T --> R[(600 real messages, sealed: overall scores only)]
    T -->|small network only| A[Attackers: messages meant to fool it]
    A -->|first set| D[Diagnosis agent: names the weak spots]
    A -->|second set, sealed| X[Final attack test]
    D --> W2[Repair writers] --> C
    R --> LB[Labelers: a large model reads the messages, no training]
    R --> V[Independent reviewers: fresh each time]
    X --> V
    V -->|findings| L
    L --> P
```

| Agent | Job | Was given | Was told never to open |
|---|---|---|---|
| Lead | Code, checks, training, documents | Everything except the text of real messages and of the sealed attack set | The text of real messages. Real scores by intent and lists of errors, until all writing was finished |
| Writers | 60 messages per batch, one by one | The writer brief, their cards, a list of overused openings and places | Real data, results, sealed files, the list of removed messages |
| Attackers | 240 messages each to fool the small network | The attack brief and the network to try messages on | The same, plus each other's messages |
| Diagnosis | Name at most eight weaknesses | The errors of the first attack set | The same, plus the second attack set |
| Repair writers | Messages aimed at those weaknesses | The weakness list and their cards | The same, plus both attack sets |
| Label checker | Read all 240 sealed attack messages and say whether each label is right | The sealed set | Everything else. It reported counts and ids, no text |
| Labelers | Label the 600 real messages without training (Experiment 8) | The messages with random ids and the list of topics | The right answers |
| Reviewers | Find what is wrong | The whole folder and one page of instructions | Earlier reviews, before forming their own view |

## What the reviewers changed

- **The most striking early result was wrong.** The first drafts said a handover threshold chosen on invented data swings wildly between training runs. A reviewer showed that our own rounding caused it.
- **Then the corrected handover story was too simple, three times.** One reviewer showed that the headline failure was mostly the same coarse steps. The next showed that the finer rule had passed on real messages in an earlier version, and that our short texts left it out. The third showed that a rule set on certain messages always "passes" on them. On fresh invented messages it missed its goal about half the time.
- **The headline hid the sizes.** Invented data caught up with real data only with more messages. A reviewer asked for the comparison at equal size.
- **A tie that needed a second look.** Scripted messages did as well as written ones on real requests. One reviewer tried other messages, and the script fell far behind. Another pointed out that this test favors our own writers.
- **A sealed set that was not sealed.** Before any attack message existed, a reviewer noticed that our own check script would have printed them.

No reviewer had read the earlier reviews. A labeler also caught a mistake: the message numbers in Experiment 8 hinted at the answers, so the labeling was done again. Every finding and what happened to it is in the [review log](reviews/REVIEW-LOG.md).

## Limits of this setup

- **The separation was by instruction, not by locks.** All agents worked in the same folder. Nothing technical stopped a writer from opening a real message. Each one reported what it opened, and the reviewers looked for signs of leaks.
- **The tool shows the project rules file to every agent.** It contains rough planning numbers, such as what a network trained on real messages scores. It contains no real message.
- **The messages are not published.** The agents worked in a private version of this project that holds them. A reader here sees the reviewers' reports, but cannot read the messages and judge them.
- **Same model, same blind spots.** The reviewers can miss what the writers and the lead miss.
- **At most three writers worked at a time,** and a fresh writer started each group of batches.
