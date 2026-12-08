# 01 session interview practice

Attempt the prompts before opening the separate key. Use the lab observations and a changed example. These are authored questions, not employer-attributed questions. Allow 20 minutes provisionally and record actual time later.

## D-Q01: Mechanism

Objectives: D01-A.

Trace image, container, engine and registry through one Python command that exits normally. Why does Desktop report Linux?

Retain the prediction, command/test evidence and one limitation.

Follow-up: The process uses --rm and exits normally. Which evidence survives?

## D-Q02: Mechanism

Objectives: D01-A/B.

Trace a host request published as 9000:8000 and a mounted knowledge file. Name which side owns each port and file.

Retain the prediction, command/test evidence and one limitation.

Follow-up: The host mapping becomes 9010:8000. Which server address changes?

## D-Q09: Debugging

Objectives: D01-A/B.

A command vanished from docker ps, its name cannot be reused, and the next service cannot publish port 9000. Identify three different pieces of evidence before changing anything.

Retain the prediction, command/test evidence and one limitation.

Follow-up: A stopped container name is released, but port publication still fails. What next?

## D-Q15: Tradeoff

Objectives: D01-B.

Choose between a read-only development bind mount and packaging code into an image. What would each imply about host edits and reproducibility?

Retain the prediction, command/test evidence and one limitation.

Follow-up: A source file changes but an imported module still behaves as before. Why?

## D-Q16: Tradeoff

Objectives: D01-A/B.

A teammate proposes exposing the standard-library teaching server publicly because its JSON tests pass. What decisions remain?

Retain the prediction, command/test evidence and one limitation.

Follow-up: A TLS proxy is added. Which missing checks still remain?

## D-Q21: Coding

Objectives: D01-B.

Extend parse_question with a 512-character question limit while preserving the 4096-byte request limit. Test a multibyte question and a valid oversized JSON object.

Retain the prediction, command/test evidence and one limitation.

Follow-up: A 512-character emoji question fits the byte cap but a 513-character question also fits it. What changes?
