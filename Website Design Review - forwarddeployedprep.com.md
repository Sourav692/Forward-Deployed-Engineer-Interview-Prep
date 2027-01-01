# Design review: forwarddeployedprep.com

Reviewed 23 December 2026.

## Summary

The site has strong content and a distinctive look in its main sections, but it reads as two or three different websites stitched together. Fixing that one thing would do more for "professional" than any other change. After that, the biggest gains are a tighter homepage, less clutter above the content on reading pages, and better mobile handling of tables, diagrams and worksheets.

**The five changes that matter most**

1. Use one visual style everywhere. Today the header, footer and eight utility pages look like a different product from the rest.
2. Fix the homepage: the empty grey block in the topic grid, the oversized blank areas, and the lack of any proof or product imagery.
3. Get to the content faster on lesson, casebook and worksheet pages. On a phone the first real sentence of a lesson is about two screens down.
4. Restyle diagrams and the embedded labs to match the site, and make them readable in dark mode and on phones.
5. Remove unfinished-looking material from public view: "NEEDS INPUT" text, long runs of "Coming soon", and stray "undefined" / "NaN" text.

## What was checked

- All 1,037 pages in the sitemap were downloaded and checked automatically for headings, titles, descriptions, images, links and leftover placeholder text.
- About 30 pages, covering every page type, were viewed on desktop (1440 px wide). Six were viewed on a phone-sized screen (390 px) and five in dark mode. Search and the mobile menu were opened.
- Not checked: tablet widths, real devices, loading speed, and screen-reader behaviour. Interactive features were only opened, not worked through (the diagnostic, worksheet scoring, timers).

## What already works well

- The main sections have a confident editorial identity: warm paper background, heavy condensed headlines, black rules, square buttons.
- Navigation is clear, search is fast and useful, and breadcrumbs are consistent.
- Every page has exactly one main heading, every image has alt text, and there is no sideways scrolling on mobile.
- The static isometric illustrations on the mobile homepage are attractive.

## 1. One site, three looks (highest priority)

**What I found**

| Area | Background | Accent | Headings | Buttons |
|---|---|---|---|---|
| Home, Start, Learn, Casebook, Practice, Interview | Warm paper | Black and green | Heavy condensed | Square, black |
| Header, footer, search, mobile menu | Cool blue-white | Indigo | Inter | Rounded |
| Progress, Settings, Glossary, Library, Credits, About, Changelog, 404 | Cool blue-white | Indigo | Inter | Rounded, indigo |
| Casebook "Full casebook" view | Warm paper | Indigo tabs and links | Wider display face | Square |

- On every main page a cool-white header sits on a warm page, and a strip of cool white shows between the end of the content and the footer.
- The logo is indigo; nothing else on the main pages is.
- Links come in three colours: black underlined, green underlined, and indigo.
- The casebook's two views of the same case use different tab styles and link colours.
- Dark mode has the same split: a navy-tinted header on a warm-black page.

**What to change**

- Pick the editorial style as the single system and move the header, footer, search, mobile menu and all eight utility pages onto it.
- Recolour the logo to black or the site green.
- Choose one link style (black with underline works) and keep green for status and tags only.
- Make "Interview view" and "Full casebook" share one tab style.

## 2. Homepage

**What I found**

- The "Learn by topic" grid has nine items in four columns, so three empty cells show as a solid grey block. It is visible on desktop, mobile and dark mode.
- The hero has about 160 px of empty space above and 220 px below, while the headline fills only the left third of a 1440 px screen.
- The scroll-driven 3D scene is low contrast, its labels are too small to read, and the first scene is cropped at the top.
- There is no proof anywhere: no author, no testimonial, no screenshot of a lesson or worksheet. The author's 12 years as an FDE appear only on the About page.
- The numbers confuse: "112 of 118 modules are ready, and 19 more are planned", "6 of 9 topic groups live", and "387 notebooks" next to "713 lessons".
- In dark mode the "What's Inside" band is nearly the same black as the page, so the section break disappears.
- The footer is one line of small underlined links.

**What to change**

- Fill the grid properly: three columns of three, or drop the "Coming soon" groups from it.
- Cut the hero's vertical padding roughly in half and let the headline run wider.
- Replace or simplify the 3D scene. The static illustrations used on mobile are cleaner and could serve desktop too.
- Add a short credibility strip under the hero: author name and role, one line on experience, and two or three real screenshots.
- State one clear set of numbers and use "lessons" consistently instead of mixing in "notebooks".
- Build a proper footer with grouped columns (Study, Reference, About), the logo and a contact address on the site's own domain.

## 3. Typography

**What I found**

- The condensed display face is used at every size. It works at 50 px and above; at 14–18 px it is cramped and hard to read.
- Hierarchy is inverted on casebook and review pages: section headings in the condensed face are about 15 px, smaller than the 17 px body text and the bold sub-headings beneath them.
- Main heading size varies a lot between sibling pages: about 150 px on Learn, Casebook, Practice and Interview, 76 px on the homepage, 68 px on lessons, 36 px on casebook cases (in a different, wider face).
- 107 pages have a main heading over 55 characters, the longest 106. In a heavy condensed face these run to three or four lines.
- Lesson paragraphs run about 95–100 characters per line on desktop; 65–75 is more comfortable.
- "What you'll learn" blocks are fully italic, and behavioural worksheets set whole example answers in italic (about 13% of their text).
- Casebook interview-view pages average 73 bold phrases per 1,000 words, so nothing stands out.

**What to change**

- Keep the condensed face for page titles and large section titles only. Use Inter semibold for anything under about 24 px.
- Set a fixed scale (for example 64 / 40 / 28 / 20 / 17) and apply it to every template.
- Shorten long lesson titles, moving the detail after the colon into the subtitle.
- Narrow the reading column to about 680 px.
- Use italic for single phrases only, and limit bold to one key phrase per bullet.

## 4. Layout and spacing

**What I found**

- Content is pinned to the left edge. On Start, path, module and utility pages the right 40–60% of a desktop screen is empty.
- List rows on Start, Casebook and Practice put the title at the far left and a small label at the far right, 800 px or more apart, with no arrow or hover cue that the row is a link.
- Cards on the Learn page keep an empty band at the top where the "Coming soon" label would sit, and unfinished groups are mixed in among live ones.
- Each path page is a single list of about 140 modules, 8,800 px tall on desktop and 13,500 px on mobile, including 18 "Coming soon" rows in a row.
- Top spacing varies: the breadcrumb on interview round pages sits tight under the header, unlike other pages.

**What to change**

- Centre the content, or use the empty right side deliberately (a sticky "on this page" list, progress, next step).
- Tighten list rows, add an arrow, and add a hover state.
- Remove the empty band from cards and move "Coming soon" groups to the end.
- Collapse each track on path pages so the page opens as roughly 26 rows, and hide or group unfinished modules.

## 5. Reading pages (lessons, casebook, final-week review)

**What I found**

- A lot sits between the title and the content. A lesson shows a progress strip, tag, title, source/author/date block, "Report an issue", a "What you'll learn" box and an "Interview guide" card before its first paragraph.
- A casebook case stacks six metadata fields, two cross-links, "Report an issue", a view switch, an explainer banner that repeats the switch, and a second row of tabs.
- Diagrams use pastel blue, purple, green and yellow boxes that match nothing else on the site. In dark mode they stay bright and glare against the black page.
- Embedded interactive labs use a different font and are wider than the text column; one is 2,600 px tall inside the article.
- 315 pages skip a heading level, and 560 images have no stated dimensions.

**What to change**

- Move source, date and "Report an issue" to the end of the page, and put the "Interview guide" link in the sidebar or after the introduction.
- Drop the explainer banner on casebook pages and reduce the metadata to one line.
- Redraw diagrams in the site palette (paper, ink, one green accent) with a true dark variant.
- Give the labs the site's fonts and colours, and show them collapsed with an "Open lab" button.

## 6. Worksheets and practice

**What I found**

- Answer fields are single thin lines stretched almost 1,400 px wide, for answers that need several sentences.
- On a phone, the table inputs shrink to boxes about 55 px wide, which cannot be typed into usefully.
- Two behavioural worksheets show the text "NEEDS INPUT: this one is yours to write."
- Rows on the Practice list are uneven: some carry a "Practice Worksheet" label and a second link line, others do not.

**What to change**

- Use multi-line text areas at a comfortable width (about 700 px).
- On mobile, stack each table row as a labelled card.
- Reword "NEEDS INPUT" as a designed prompt, such as a "Your story goes here" box.
- Give every list row the same structure.

## 7. Mobile

**What I found**

- Wide diagrams are squeezed to the screen width and become unreadable; the only fix offered is "Open full size".
- Lesson tables wrap to one or two words per line or need sideways scrolling.
- 12 of 37 links and buttons on the homepage are smaller than 40 px in one dimension.
- The bottom bar omits Casebook, though it is one of the five main sections.

**What to change**

- Let diagrams scroll sideways inside their frame at a readable size, or supply vertical versions.
- Turn two- and three-column tables into stacked cards on small screens.
- Raise all tap targets to at least 44 px.
- Add Casebook to the bottom bar (Progress can move into the menu).

## 8. Polish and trust

**What I found**

- "Coming soon", "On hold" or "Partly ready" appears on 46 pages.
- The word "undefined" appears in the text of 6 pages and "NaN" on 4. Some may be legitimate lesson content (the NaN pages are a NumPy/pandas module); each needs a quick look.
- Contact and "Report an issue" use a personal Gmail address, linked from every page.
- The About page has no photo, no professional profile link and no visual identity.
- Page titles have a median length of 88 characters, and 921 of 1,037 exceed 60, so they are cut off in search results and browser tabs.
- Only 257 distinct descriptions cover 1,037 pages; "Revise fast" is the description on 23.
- Only two share images exist for the whole site.

**What to change**

- Show unfinished material in one "Roadmap" place rather than throughout.
- Use an address on the site's domain, or a short feedback form.
- Add a photo, a short bio and a profile link to About, and surface the author on the homepage.
- Shorten titles to "Lesson name · Forward Deployed" and write a specific description per page type.
- Generate a share image per section, or per page with its title.

## Suggested order of work

| Step | Work | Effort |
|---|---|---|
| 1 | Fix the homepage grid gap, "NEEDS INPUT", "undefined" text, email address | Small |
| 2 | Move header, footer, search, menu and utility pages to the editorial style; one link colour; recolour logo | Medium |
| 3 | Apply one type scale; restrict the condensed face to large sizes | Medium |
| 4 | Slim the area above the content on lesson, casebook and worksheet pages | Medium |
| 5 | Homepage: spacing, proof strip, simpler journey section, proper footer | Medium |
| 6 | Mobile tables, diagrams and worksheet inputs | Medium |
| 7 | Redraw diagrams and restyle labs in the site palette, with dark variants | Large |
| 8 | Titles, descriptions and share images | Small to medium |

## Evidence

Screenshots taken during the review are in the Screenshots folder beside this document: `home-desktop` (full homepage, shows the grey grid block), `utility-pages` (Progress and Settings in the other style), `lesson-desktop`, `casebook-desktop`, `mobile-lesson-and-case`, `mobile-worksheet-and-path`, and `dark-mode-diagram`.
