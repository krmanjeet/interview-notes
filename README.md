# Interview Notes website

A static, offline website built from the notes in
`C:\Users\Administrator\Desktop\Notes\Final Notes`.

## Open it

Double-click `index.html` (it works straight from disk, no server or internet needed).

Tips:
- Press `/` to jump to search. Search matches every word in question titles, answers and topic names.
- Use the filter chips (Has code, Has table, Has diagram, Merged duplicates, Not revised).
- "Mark revised" on a question saves your progress in this browser.
- "Quiz me" shows a random question; answer it aloud, then reveal the notes.
- The ◐ button switches between light and dark mode.

## What is inside

- Questions are grouped into 23 topics. When the same question appeared in several documents,
  it is shown once with a "merged ×N" badge; answers that add something new are kept under
  "More from notes".
- Code is syntax highlighted, tables from the notes are kept as tables, and the diagrams/images
  embedded in the Word documents are shown inside the answers. The 15 hand-drawn sheets from the
  `Images` folder are on the "Visual notes" page and at the top of their topic.

Not included:
- `data_structure.pdf` is a scanned PDF with no text layer, so no questions could be read from it.
- The large merged books (`Java_Full_Stack_Interview_*`, `Java_SpringBoot_Complete_Interview_Prep_Master_Guide*`)
  repeat the individual documents, so only their chapters that do not exist as separate files were used
  (Git advanced, Java 8 & 17 bible, LeetCode patterns, Kubernetes, Framer Motion, Spring Security scenarios).
- `JAVA 8_23_Jan .pdf` is the same as the `.docx`; `Images/Circuit_Lab_Advanced.html` and
  `Some Important gitrepo.docx` are not interview notes.

## Rebuild after changing the notes

Needs Python 3 with `Pygments` and `Pillow`, and `pdftotext` (included with Git for Windows / Git Bash).

```powershell
python "F:\Startup\Projects\Notes Website\build\build.py"
```

Optionally pass another notes folder as the first argument. The script rewrites `data/` and `img/`.
Topic keywords live in `build/topics.py`; the list of source documents is at the top of `build/build.py`.

## Phone / tablet (offline, single file)

Android and iOS cannot load the `data/` and `assets/` folders from a local page, so there is a
self-contained copy: **Interview-Notes-offline.html** (everything inlined, about 12 MB).
Copy only that file to the device and open it in Chrome or Samsung Internet.
Rebuild it after `python build/build.py` with: `python build/standalone.py`.

## Scenario questions and animations

- Scenario questions and the extra explainers live in `build/scenarios.py` (sidebar: Scenario questions).
- Animations live in `assets/anim.js` (sidebar: Animations). `ANIM_RULES` in `build/build.py`
  attaches them to matching answers.
