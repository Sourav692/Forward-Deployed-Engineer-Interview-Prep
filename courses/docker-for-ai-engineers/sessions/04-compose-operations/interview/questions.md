# 04 session interview practice

Attempt the prompts before opening the separate key. Use the lab observations and a changed example. These are authored questions, not employer-attributed questions. Allow 20 minutes provisionally and record actual time later.

## D-Q07: Mechanism

Objectives: D04-A.

Explain services, DNS, env_file, interpolation, volumes and the health condition along one API-to-database request.

Retain the prediction, command/test evidence and one limitation.

Follow-up: POSTGRES_USER is supplied by env_file. Why does the shell health probe use doubled dollars?

## D-Q08: Mechanism

Objectives: D04-B.

Trace the two-second slow request through a stop signal, database commit, connection cleanup and process exit. Which budgets bound the demonstration?

Retain the prediction, command/test evidence and one limitation.

Follow-up: The request lasts longer than the server grace. What result may you promise?

## D-Q13: Debugging

Objectives: D04-A.

Diagnose old day3-postgres DNS, an absent external volume, a /missing healthcheck and changed init credentials. Name a repair and evidence for each.

Retain the prediction, command/test evidence and one limitation.

Follow-up: The initialised cluster rejects a changed password variable. Can volume deletion be the default repair?

## D-Q14: Debugging

Objectives: D04-B.

A process exits 137 while API health stays up but readiness fails after Redis stops. What evidence establishes each diagnosis?

Retain the prediction, command/test evidence and one limitation.

Follow-up: A manual SIGKILL produces 137 with OOMKilled false. What can you infer?

## D-Q20: Tradeoff

Objectives: D04-A/B.

A teammate proposes restart: unless-stopped and scale api=2 as complete recovery and scaling. What remains?

Retain the prediction, command/test evidence and one limitation.

Follow-up: A proxy removes the fixed host-port conflict. What scaling work remains?

## D-Q24: Coding

Objectives: D04-A/B.

Repair the selected Compose override and delay bounds, then predict what happens if a slow request exceeds the six-second server grace. Provide a regression plan.

Retain the prediction, command/test evidence and one limitation.

Follow-up: The proposed delay is true rather than 1.0. Should validation accept it?
