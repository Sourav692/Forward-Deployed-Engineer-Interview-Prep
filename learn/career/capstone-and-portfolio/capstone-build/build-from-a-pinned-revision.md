# Build From a Pinned Revision

*Tracking the latest code keeps a capstone current, but a moving base makes every link and claim unverifiable, so build from one recorded revision and move it on purpose.*

◷ 3 min

A link to a branch is a promise that the code behind it will not change; branches break that promise. Build from the verified revision recorded below, and use the mapping table to translate any older path a lesson cites.

> **What you'll learn**
>
> - Name the verified revision and why work starts from it.
> - Translate a legacy path into its current home.
> - Update the pinned revision deliberately when the code is revalidated.

---

## Start From the Verified Revision

The companion repository is pinned to one verified revision: [`db71e98600bf98c145b6172968da489e05220352`](https://github.com/Sourav692/ai-engineering-demystified-14-projects/tree/db71e98600bf98c145b6172968da489e05220352), verified on 3 October 2026. Every project path in [Choose a Capstone Project](choose-a-capstone-project.md) is relative to it.

A claim can only be checked against code that holds still. When a lesson says a function and a test exist, they exist at this revision. Fork or check out the capstone at this revision, then record any later move.

## Translate Legacy Paths

The projects were split out of a former monorepo on 29 September 2026. That monorepo is now private, so you cannot open its `05_Projects/` and `06_Interview_Prep/` paths. Some lessons still cite them to record where their material came from.

| Path you see | What it is | What to do |
|---|---|---|
| `projects/03_enterprise_realtime_capstones/01_enterprise_rag_platform/` | A current path in the companion repository | Open it at `db71e98` and build from it |
| `05_Projects/Enterprise_RAG_Platform/` | The same project's old path in the private monorepo | Find its current path in [Choose a Capstone Project](choose-a-capstone-project.md) |

Build only from the first kind of path.

## Move the Pin Deliberately

The FDE repository must not copy the companion projects into its own tree. When the companion code is revalidated, update the verified revision and the current links together, on purpose.

> **Warning: never build on a legacy path.** An old copy of that code is no longer maintained, and an interviewer cannot open the link to check your work.

## Worked Example: Following an Old Path

A candidate finds a lesson that cites `06_Interview_Prep/Handbook/01_LLM_Systems_Foundations/project/` and looks for it in the companion repository. The path is not there.

The legacy path covered tool-calling foundations and robust agents. The current home is `projects/01_foundational_projects/01_agent_tool_calling_foundations/` at the verified revision. They build from that path and cite it in their write-up.

---

## Key Takeaways

- Build from the verified revision `db71e98`, verified on 3 October 2026, because claims are only checkable against code that holds still.
- Legacy `05_Projects/` and `06_Interview_Prep/` paths belong to a private monorepo. Translate them to a current path before you build.
- Do not copy the projects into this repository; move the pin and the links together when the code is revalidated.

## Check Yourself

1. **Why build from a pinned revision rather than `main`?**
   A claim that a function and test exist is only verifiable against code that does not move.

2. **A lesson cites `05_Projects/AI_Powered_Customer_Support/`. Where do you build from?**
   `projects/02_retrieval_agent_projects/05_ai_powered_customer_support/` at the verified revision. The legacy path points to a private repository.

3. **What changes when the companion code is revalidated, and what stays?**
   The verified revision and the current links are updated together. The rule stays the same: build from one recorded revision.

## References

**Sources:** `archive/retired-sources/00_Start_Here/COMPANION_COURSE.md`: the introduction, "Current canonical project mappings" and "Frozen source provenance". `archive/retired-sources/01_Concept_Tutorials/FDE_Handbook/00_Orientation/01_How_To_Use_This_Handbook.md`: "Grounded in implementations".
