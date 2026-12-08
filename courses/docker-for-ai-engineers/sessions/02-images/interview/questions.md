# 02 session interview practice

Attempt the prompts before opening the separate key. Use the lab observations and a changed example. These are authored questions, not employer-attributed questions. Allow 20 minutes provisionally and record actual time later.

## D-Q03: Mechanism

Objectives: D02-A.

Explain FROM, WORKDIR, COPY, RUN, ENV, EXPOSE, CMD and ENTRYPOINT using this Dockerfile. Which actions happen during build versus startup?

Retain the prediction, command/test evidence and one limitation.

Follow-up: Only a runtime environment value changes. Is rebuilding always needed?

## D-Q04: Mechanism

Objectives: D02-A.

Predict unchanged, source-only and dependency-change builds, then compare their actual log evidence. Why is pip/uv cache different from layer cache?

Retain the prediction, command/test evidence and one limitation.

Follow-up: Only the dependency lock changes while application source stays identical. What should the logs show?

## D-Q10: Debugging

Objectives: D02-B.

Health works but ask is 503. A new image tag exists and restart still reports the old version. Diagnose these separately.

Retain the prediction, command/test evidence and one limitation.

Follow-up: The new image is correct but an existing instance still reports the old version. Which identity matters?

## D-Q11: Debugging

Objectives: D02-B.

Review a startup command using app/main.py as the Uvicorn target and a build run from the app subfolder. What checks distinguish those failures?

Retain the prediction, command/test evidence and one limitation.

Follow-up: The Uvicorn target is correct but COPY cannot find the lockfile. Which boundary failed?

## D-Q17: Tradeoff

Objectives: D02-A/B.

Choose a non-root writable-output policy and explain how build-ignore rules, Git-ignore rules and image history affect a fictional secret.

Retain the prediction, command/test evidence and one limitation.

Follow-up: The fictional secret is removed in a later layer. Is prior exposure gone?

## D-Q22: Coding

Objectives: D02-A/B.

Repair the selected launch_spec and Dockerfile, then demonstrate a second container on a different host port without granting root permissions.

Retain the prediction, command/test evidence and one limitation.

Follow-up: The same image starts a second API. Which values may differ without granting root?
