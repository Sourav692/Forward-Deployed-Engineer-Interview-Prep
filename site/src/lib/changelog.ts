/**
 * What changed on the site, newest first (audit check PR-06), rendered by /changelog.
 * Add one entry when a release ships; the dates are the day the work merged.
 */

export type ChangelogEntry = {
  /** `YYYY-MM-DD`. */
  date: string
  title: string
  summary: string
}

export const CHANGELOG: ChangelogEntry[] = [
  {
    date: '2026-12-24',
    title: 'One design on every page',
    summary:
      'Every page, the header, the footer and the diagrams now share one look: warm paper, ink and a single green. A lesson opens with its title and what you will learn, and its source, author and date moved to the end. Text runs 68 to 75 characters a line. Every row in a list is one large link, wide tables and diagrams fit a phone screen, and a lab opens when you ask for it. The home page has a still illustration in place of the 3D scene, and the footer groups its links. Search results and shared links now show each page\'s own title and description, with an image for its section.',
  },
  {
    date: '2026-11-29',
    title: 'Every AI Engineering track has an exercise page',
    summary:
      'All fourteen AI Engineering tracks now have an exercise page, laid out in the same ten parts as the first one. Each exercise draws on several of the track\'s modules: comparing two models on one question, three prompt patterns, a graph with an approval step, a reranker and checked citations, a workflow against an agent, a developer and a tester agent, a relevance grader with a fallback, memory across threads, a supervisor and two workers, a retriever behind an MCP server, a summary tree, a LoRA adapter against RAG, and an architecture decision. Every worked solution runs on small local models with no API keys, and its numbers come from a real run, including the runs where the small model got things wrong.',
  },
  {
    date: '2026-11-28',
    title: 'Exercise pages for AI Engineering tracks',
    summary:
      'A track exercise can now have its own page, linked from the exercise line on the track page. The first is RAG Foundations: Ingestion & Indexing, where you build a TF-IDF baseline over the Larkspur handbook, record recall at k and compare two ways of chunking it, question by question. The page gives the brief, the steps, a table to fill in, what done looks like, common mistakes and a worked solution notebook that runs offline. The other AI Engineering tracks follow.',
  },
  {
    date: '2026-11-27',
    title: 'Track and module cards, flatter AI Engineering track pages',
    summary:
      'The AI Engineering group page shows its fourteen tracks as cards in three columns. Each AI Engineering track page lists its modules directly, without a section heading that repeated the track title, and its sidebar drops the same label. In a module\'s lesson list, titles that repeated the module name now read "Overview" or "Interview questions"; the lesson page, search and progress keep the full title. Every track page now lists its modules as cards, with the module\'s objective, status and progress; modules still to come use a dashed card.',
  },
  {
    date: '2026-11-18',
    title: 'Audit fixes: one lesson opening, cleaner references and counts',
    summary:
      'Every lesson now opens its goals the same way, under "What you\'ll learn". Forward Deployed lessons name their sources by title instead of repository file paths. The home page says how many Learn modules are planned and marked Coming soon, so its module count matches the path pages. Track cards say "1 module" when there is one, module cards no longer repeat their lesson count, and the casebook no longer offers a reading-time filter that was removed with study times. A few American spellings became British.',
  },
  {
    date: '2026-11-18',
    title: 'Forward Deployed Engineering grows to seven tracks',
    summary:
      'The Forward Deployed Engineering group now runs from T19 to T25: The FDE Role and Leading in the Field, Discovery, Scoping and Delivery, Building Inside the Customer\'s Estate, Enterprise Integration, Deploying and Operating in the Customer\'s Estate, End-to-End Engagements and The Take-Home. New lessons cover stakeholder communication, staff-level leadership, working in customer code and data, choosing the AI approach, connecting enterprise systems, partner APIs and webhooks, deployment models, security reviews, releases and recovery, running a system after go-live and debugging in the customer\'s environment. End-to-End Engagements has 15 simulations and short case drills, and The Take-Home covers take-home assignments. The older delivery lessons were rewritten in the same format. AI Engineering Foundations gained distributed systems, API and SQL lessons, and the FDE learning path now requires all seven tracks. Links and saved progress are unchanged.',
  },
  {
    date: '2026-11-16',
    title: 'The 33 designs become casebooks',
    summary:
      'Every design under /design was rewritten as a five-part casebook: case brief, design walkthrough, technical deep dives, practice and quick review. Old case addresses and saved progress still work.',
  },
  {
    date: '2026-11-12',
    title: 'More Production AI Engineering lessons',
    summary:
      'Production AI Engineering gained lessons on security, governance and data lifecycle, reliability evidence and readiness reviews, SLIs and SLOs, model gateways and providers, and where an AI system keeps its state, plus new sections in existing lessons.',
  },
  {
    date: '2026-11-08',
    title: 'Production AI Engineering becomes its own Learn group',
    summary:
      'Production AI moved out of the AI Engineering group into a new topic group, Production AI Engineering, right after AI Engineering on the Learn page. The track is now called Production AI Engineering. It keeps its code, T16, and all 12 of its modules, with their lessons and order unchanged. It also lists 18 planned modules in seven new sections, from evaluation foundations to a capstone. They are a scaffold, to be filled in later: each is marked Coming soon, shows only its title and scope, has no lessons, and adds nothing to track hours, path hours or progress. Links and saved progress are unchanged.',
  },
  {
    date: '2026-11-08',
    title: 'AI Engineering follows the course\'s new part order',
    summary:
      'The RAG & Agents Engineering course regrouped its parts, and the AI Engineering group follows it. The group now lists the course\'s 14 tracks, T2 to T15, then Production AI. Three tracks are new. Advanced Agents takes the planning and approval modules and adds one on coding, computer use and deep agents. Multi-Agent Systems takes the multi-agent modules. Fine-Tuning & Model Adaptation takes the fine-tuning module, which used to sit in AI Engineering Foundations. Ingestion and indexing merged into RAG Foundations, and the complete RAG application modules merged into Retrieval Quality, so those two tracks were retired. The last course track, Architecture Decisions, now covers architecture decisions and the capstone. Retrieval Quality is now T6, Agent Foundations T7, Agentic RAG T9, The Memory Layer T10 and Architecture Decisions T15, and module codes changed with the new order. Later tracks moved up one code: Production AI is now T16, AI System Design T17, Staff AI System Design T18, Forward Deployed Engineering T19, Communication and Behavioural T20, and Capstone and Portfolio T21. Old links, lab and figure URLs redirect to the new pages, and saved progress is unchanged.',
  },
  {
    date: '2026-11-04',
    title: 'Staff AI System Design: a new course in Learn',
    summary:
      'The AI System Design group has a second track, T17 Staff AI System Design: Building an Enterprise AI Platform. It walks through building one enterprise AI platform in 13 stage modules, then a module of 13 architecture decision records, one per stage. Lessons carry browser labs you run on the page and Python labs you run locally from the course code on GitHub. The AI System Design round lists the course\'s staff-level questions, and the architect learning path recommends the course. Later tracks moved up one: Forward Deployed Engineering is now T18, Communication and Behavioural T19, Capstone and Portfolio T20. Links and saved progress are unchanged.',
  },
  {
    date: '2026-11-03',
    title: 'What\'s Inside on the homepage',
    summary:
      'The homepage\'s readiness list and its list of areas became one What\'s Inside block. It shows Learn, the casebook, practice and the interview area, each with its headline count, what it is for and how it is organised, then the eight Learn topic groups, with the groups still to come marked Coming soon.',
  },
  {
    date: '2026-11-02',
    title: 'Audit fixes: cleaner course pages, honest times, hidden answers',
    summary:
      'Fixes from the 2 November site audit. Behavioural answers keep their own wording, so no more "a approved and controlled". Course pages lose the last course lesson numbers, including the ones inside diagrams, and show notebook titles instead of file names. Credits lists the RAG & Agents Engineering course. Worksheets show the time they take to work, and paused pages show no time. Every lesson\'s Check Yourself answers stay hidden until you open them. Diagrams use British spelling, the AI System Design breadcrumb no longer repeats, and the orientation module is now "How the site works".',
  },
  {
    date: '2026-11-02',
    title: 'Story tags written for readers',
    summary:
      'The behavioural worksheets, answer keys and story bank tagged each sample story GROUNDED, PARTLY GROUNDED or NEEDS YOUR INPUT, notes on how much of each story came from the author\'s own material. They now read Example story, Add your own detail and Your story, and the story bank says what you need to add. The stories are unchanged.',
  },
  {
    date: '2026-11-02',
    title: 'No vendor platform named, and softer interview claims',
    summary:
      'The site no longer names Databricks or its products. Course lessons that mentioned them are reworded in vendor-neutral terms, three notebook-only course lessons that only run on that platform are off the site, and the hybrid-and-rerank lesson has a new title and URL (the old one redirects and keeps your progress). The behavioural answer keys tell the same stories in vendor-neutral terms. Course interview-question pages no longer claim to be in the style of named employers\' interviews.',
  },
  {
    date: '2026-11-02',
    title: 'Course module times include the notebook work',
    summary:
      'Module times are reading plus practice. Modules from the RAG & Agents Engineering course counted only a short lab allowance as practice and left their notebook work out, so they looked far smaller than modules that count their worksheets and builds. Their practice time now includes the notebook work, about two to six hours a module, and the AI Engineering group reads about 238 hours instead of 78. No lessons changed.',
  },
  {
    date: '2026-11-01',
    title: 'Track and module codes follow the Learn order',
    summary:
      'Learn tracks are now numbered T0 to T19 in the order the topic groups list them, so the AI Engineering group reads T2 to T15 and Production AI is T15. Modules inside each track are numbered in reading order. Earlier entries on this page use the old codes. Links and saved progress are unchanged.',
  },
  {
    date: '2026-11-01',
    title: 'AI Engineering: the RAG & Agents Engineering course',
    summary:
      'The AI Engineering group grew from three tracks to fourteen, about 78 hours, with the author\'s open-source RAG & Agents Engineering course. New tracks run from Python and provider APIs through prompt and context engineering, LangChain and LangGraph, ingestion, retrieval quality, agentic and self-correcting RAG, memory and multi-agent systems, MCP and A2A, GraphRAG and a capstone. RAG Foundations and Agent Foundations for RAG were rebuilt from the course\'s opening modules. Lessons carry interactive labs, animated diagrams, Check yourself questions and common mistakes, and link to the runnable notebooks in the course repository. The About page credits the course.',
  },
  {
    date: '2026-10-31',
    title: 'Classic designs agree with their cases, and audit fixes',
    summary:
      'The seven classic AI design lessons in Learn now give the same answers as their full cases in the casebook: the same caps, gates, cache rules and failure handling. A site audit then found small loose ends from this month\'s changes, now fixed. Casebook cards show the same reading time and level as the case page, worksheet and case twins are labelled the same way, previous and next skip modules that are not ready yet, and /interview links every mock interview.',
  },
  {
    date: '2026-10-31',
    title: 'Interview by round',
    summary:
      'The interview area now follows the rounds of a real loop, from the recruiter screen to the demo or take-home. Each round says what the interviewer tests and lists what to study in Learn, what to practise and the mock interview to run. The five topic hubs became rounds, and their old links redirect.',
  },
  {
    date: '2026-10-30',
    title: 'Learn by topic, on a wider page',
    summary:
      'Learn is now organised into eight topic groups, from Start here to Career, each with its own page of tracks, hours and progress. Groups still being written show as Coming soon cards with their planned topics. Every page now uses one wide layout with an Inter body and a reading column of up to 60rem, so lessons, cases and worksheets read the same way.',
  },
  {
    date: '2026-10-28',
    title: 'A new look, and cases as chapters',
    summary:
      'The home page, casebook, practice and interview areas share one editorial design. Each case now opens on an introduction and reads one part at a time, with a sidebar of its documents and parts, previous and next buttons, and a mark for each part you finish. The final-week review is grouped into six days.',
  },
  {
    date: '2026-10-12',
    title: 'Release B: level calibration, client simulations and rights',
    summary:
      'Every one of the 33 system designs now ends with a level calibration: what a Senior, a Staff and a Principal answer covers for that problem. Mock interviews gain five client simulations, each with a customer, an opening brief and hidden constraints to uncover, and one take-home brief with a scoring guide. The 12 system-design worksheets and six design pages that were derived from a book and a course have been rewritten in our own words, and the credits page now shows the rights status of every credited lesson.',
  },
  {
    date: '2026-10-12',
    title: 'Release B: one home and one name for every page',
    summary:
      'The 33 system designs now live under /design, and the worksheets and story bank under /practice. The final-week review is part of the site instead of separate HTML copies, and every old address redirects once to the new one. Pages use the same name in the menu, on the hub, in the breadcrumb and on the card, with no internal codes in titles. Designs and worksheets on the same problem link to each other, and /design and /practice can be filtered by theme, level and reading time. Every page shows one reading time, and module, track and path times are the sum of their parts. Diagrams fit their column and arrive as part of the page, long pages are split into parts of at most 2,500 words, and the text follows British spelling.',
  },
  {
    date: '2026-10-11',
    title: 'Release A: trust and first impression',
    summary:
      'A shorter header with Settings, Glossary and Library in the footer, and no Coming soon or On hold cards on the hubs. /start is now the one place to begin, with an "Interview this week?" shortcut, and paths no longer mark empty modules as required. Every lesson, design and worksheet shows its author, when it last changed and a Report an issue link; there are new About and Changelog pages. Repository paths, broken links and build footers are gone, unknown pages return a proper 404, every page has a share image, and long case pages load much faster.',
  },
  {
    date: '2026-10-10',
    title: 'Module checkpoints',
    summary:
      'Modules can end with a short checkpoint quiz. A pass counts towards interview readiness, and a fail puts the module in your revision queue. The retrieval module (hybrid search, reranking and query transformation) is the first to have one.',
  },
  {
    date: '2026-10-10',
    title: 'Evidence for high mock scores',
    summary:
      'A mock interview dimension scored 4 or 5 now needs a line of evidence from your answer, so the scorecard rewards what you said rather than how the round felt.',
  },
  {
    date: '2026-10-10',
    title: 'Progress dashboard',
    summary:
      'The progress page shows what to do next, a revision queue, progress per track, an interview readiness score built from the inputs you have measured, and your recent activity and bookmarks. Everything stays in this browser.',
  },
  {
    date: '2026-10-10',
    title: 'Interview topic hubs',
    summary:
      'Five hubs group the practice by what the interviewer tests: technical foundations, AI and machine learning, AI systems design, forward deployed engineering, and behavioural and communication. Each lists its question lessons, timed rounds and the modules behind them.',
  },
  {
    date: '2026-10-10',
    title: 'Settings: export, import and reset',
    summary:
      'Export your progress to a file, import it in another browser, or reset it. Imports are checked before anything is replaced.',
  },
  {
    date: '2026-10-10',
    title: 'Mock interview timer and scorer',
    summary:
      'The scenario mock lessons have a round timer and a scorer for the interviewer rubric, so a practice round runs to time and ends with a score you can track.',
  },
  {
    date: '2026-10-07',
    title: 'Interview area and a new behavioural round',
    summary:
      'Interview practice, mock interviews and the final-week review moved to their own area at /interview. The behavioural material became one round with FDE competency worksheets and answer keys. The home page gained a practice preview and a scroll-through journey from discovery to architecture.',
  },
  {
    date: '2026-10-05',
    title: 'Lessons consolidated',
    summary:
      'The concept tutorials were rewritten into consolidated lessons: one sequence per module, one fixed lesson shape, and old lesson URLs redirected to their replacements.',
  },
  {
    date: '2026-10-05',
    title: 'Launch',
    summary:
      'The first production release: the Learn curriculum with progress saved in your browser, a path picker on /start, the casebook of worked designs, practice worksheets with model answers, search, and the final-week review.',
  },
]
