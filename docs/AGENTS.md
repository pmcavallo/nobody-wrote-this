# Who did what

Every agent in this project is the same large language model, Claude, running as Claude Code. What changes from one agent to the next is the job, the instructions and what it was told to open. Paulo Cavallo, PhD set the question, the rules, the limits and the approvals. One lead agent ran the night. It wrote the code, launched the others, checked their work and wrote the documents.

```mermaid
flowchart TD
    P[Paulo: question, rules, approval] --> L[Lead agent: code, checks, training, documents]
    L -->|batch cards| W[Writers: 60 messages per batch]
    W --> C{Checks after every round}
    C -->|fail: rewrite| W
    C -->|pass| T[Two models, trained on invented messages]
    T --> R[(600 real messages, sealed: overall scores only)]
    T -->|small network only| A[Attackers: messages meant to fool it]
    A -->|first set| D[Diagnosis agent: names the weak spots]
    A -->|second set, sealed| X[Final attack test]
    D --> W2[Repair writers] --> C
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
| Reviewers | Find what is wrong | The whole folder and one page of instructions | Earlier reviews, before forming their own view |

## Limits of this setup

- **The separation was by instruction, not by locks.** All agents worked in the same folder. Nothing technical stopped a writer from opening a real message. Each one reported what it opened, and the reviewers looked for signs of leaks.
- **The tool shows the project rules file to every agent.** It contains rough planning numbers, such as what a network trained on real messages scores. It contains no real message.
- **Same model, same blind spots.** The reviewers can miss what the writers and the lead miss.
- **At most three writers worked at a time,** and a fresh writer started each group of batches.
