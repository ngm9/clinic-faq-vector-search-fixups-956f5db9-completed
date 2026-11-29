## Task Overview

A small medical clinic keeps its internal rules and common questions in a set of local documents. A helper program breaks those documents into shorter passages, turns each passage into a list of numbers that captures its wording (an embedding), and keeps them in a Qdrant vector collection that runs locally inside the helper, with no server to start. When a staff member asks a question, the helper finds the stored passages closest to it and shows a short block of text with a label for each source, so staff can see exactly which document and section an answer came from.

The helper has been in use for a few weeks, and the teams that rely on it have reported behaviour that does not fit. Their reports are listed under Objectives. Look into each one and make the outcome right. The helper must stay fully local: do not add any language model, model API or network call.

## Objectives

- The front desk compared a few returned passages with the original policy and noticed that each one was missing a letter at the very end.
- A nurse read two neighbouring passages from the same document and found that they never shared any text where they met, so a rule split between them read as two unrelated fragments.
- After the helper had been used for a while, the practice manager noticed answers listing the same passage two or three times.
- The records team asked for three passages limited to their own department and got back fewer, sometimes none, even though their documents cover the question.
- The scheduling team noticed that a short policy line answering a question exactly was ranked below long passages that only happened to repeat the same words.
- The practice manager reviewed an answer and could not tell which document or section any of the text came from.

## Helpful Tips

- Run the helper on a few questions and read what it returns before you change anything.
- Reproduce what each team saw before deciding what to change.
- Think about what a staff member needs to trust an answer, not just whether the code runs without errors.
- Whatever you change should still be checkable by hand afterwards.

## How to Verify

- Every returned passage should match its source document exactly, with nothing missing at either end.
- Neighbouring passages from the same document should share some text where they meet.
- Rebuilding the index, or asking many questions in a row, should never change how many passages are stored.
- A question limited to one department should return as many passages as were asked for, all from that department, when that department has enough of them.
- A passage that closely matches a question should rank above longer passages that only repeat its words.
- Every passage in the assembled answer should show which document and section it came from.
- The tests that ship with the repository exercise these behaviours.
