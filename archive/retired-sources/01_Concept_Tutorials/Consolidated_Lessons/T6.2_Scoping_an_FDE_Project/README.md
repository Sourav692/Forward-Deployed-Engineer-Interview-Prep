# T20.2 Scoping an FDE Project: Consolidated Lessons

These nine lessons are the site's teaching copy of module T20.2 "Scoping an FDE project". Each concept is taught once, in the house tutorial format. The site publishes them at `/learn/forward-deployed/scoping-an-fde-project`, in this order:

| # | Lesson | File | Site slug |
|---|---|---|---|
| 1 | Problem, Goal, and Definition of Done | [01](../../../../../learn/forward-deployed-engineering/forward-deployed/scoping-an-fde-project/problem-goal-and-definition-of-done.md) | `problem-goal-and-definition-of-done` |
| 2 | Baselines, Value and ROI | [08](../../../../../learn/forward-deployed-engineering/forward-deployed/scoping-an-fde-project/baselines-value-and-roi.md) | `baselines-value-and-roi` |
| 3 | Build, Buy, Configure or No AI | [09](../../../../../learn/forward-deployed-engineering/forward-deployed/scoping-an-fde-project/build-buy-configure-or-no-ai.md) | `build-buy-configure-or-no-ai` |
| 4 | Sizing the Work a Demo Hides | [02](../../../../../learn/forward-deployed-engineering/forward-deployed/scoping-an-fde-project/the-system-behind-the-screens.md) | `the-system-behind-the-screens` |
| 5 | Shrinking to a First Release | [04](../../../../../learn/forward-deployed-engineering/forward-deployed/scoping-an-fde-project/shrinking-to-a-first-release.md) | `shrinking-to-a-first-release` |
| 6 | Estimates People Can Trust | [05](../../../../../learn/forward-deployed-engineering/forward-deployed/scoping-an-fde-project/estimates-people-can-trust.md) | `estimates-people-can-trust` |
| 7 | From Estimate to Build Plan | [06](../../../../../learn/forward-deployed-engineering/forward-deployed/scoping-an-fde-project/from-estimate-to-build-plan.md) | `from-estimate-to-build-plan` |
| 8 | Scoping in Practice | [07](../../../../../learn/forward-deployed-engineering/forward-deployed/scoping-an-fde-project/scoping-in-practice.md) | `scoping-in-practice` |
| 9 | Practise Scoping and Value Questions | [10](../../../../../learn/forward-deployed-engineering/forward-deployed/scoping-an-fde-project/practise-scoping-and-value-questions.md) | `practise-scoping-and-value-questions` |

On 19 November 2026 "The System Behind the Screens" and "Estimating AI Work as a Product" merged into "Sizing the Work a Demo Hides", because both taught one skill: finding the work a demo hides before sizing it. The merged lesson keeps the first lesson's slug, and `estimating-ai-work-as-a-product` redirects to it. Each teaching lesson opens with a short composite engagement scene.

## Sources

- `05_FDE_Delivery_and_Scoping/Scoping_An_FDE_Project/Scoping-an-FDE-Project-Complete-Guide.md`, Modules 1 to 4 and 6 to 8. The guide is based on the fdehandbook.com "Scope a Project" course (third-party). Its ideas are summarised here in our own words, and every lesson carries a credit line.

Module 5 of the guide ("Roll Out, Operate, and Prove the Result") is taught in T20.6, in `../T6.5_Adoption_and_Business_Impact/`. The source file stays in the repository unchanged. The site no longer publishes it as a separate lesson, and its old URL redirects to the first lesson here.

The lessons in files 08 to 10 were added for the Forward Deployed Engineering track (17 November 2026). They are the author's own, with fictional customers, and do not draw on the guide. The site orders the lessons by the module's `lessons` list in `site/src/lib/curriculum.ts`, not by file number.

Each lesson from the guide ends with a References entry naming the sections it used. Edit these files, not the generated copies under `site/content/learn/`, then run `npm run sync` from `site/`.
