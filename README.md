# Interview Notes website

A static, offline website built from the notes in
`C:\Users\Administrator\Desktop\Notes\Final Notes`.

## Open it

Double-click `index.html` (it works straight from disk; only the videos need internet).

Tips:
- Press `/` to jump to search. Search matches every word in question titles, answers and topic names.
- Use the filter chips (Has code, Has table, Has diagram, Merged duplicates, Not revised).
- "Mark revised" on a question saves your progress in this browser.
- "Quiz me" shows a random question; answer it aloud, then reveal the notes.
- The ◐ button switches between light and dark mode.

The first screen is a landing page: a question to try, the ways to prepare, and every topic.
The charts and totals are under "Overview" (`#/overview`). The logo always leads back to the landing page.

## Video tutorials

- "▶ Watch" on a DSA problem opens its video on half of the screen, with one tab per teacher: Love Babbar first,
  then Apna College, then NeetCode in English. If Love Babbar has no video for it, the next teacher that has one opens.
- Drag the video by its title bar to make it a floating window, stretch it by its edges, and double-click the title bar
  to put it back on half of the screen. `Esc` closes it. It can stay open next to the board.
- "Video tutorials" in the sidebar has the official ChatGPT and Claude videos, Stephane Maarek's AWS videos, and the
  important interview videos for every main topic (Kafka, system design, Java, Spring Boot and more). The same videos
  are at the top of each topic page.
  AWS questions show "▶ Watch" when he has a free lesson on that subject.
- The video list is `assets/tutorials.js`; its first lines explain the format.
- YouTube refuses to play inside a page opened from disk, so there the video is loaded through
  `player.html` on https://krmanjeet.github.io/interview-notes/. Keep that file on the published site.

## DSA problems

Filter by Easy, Medium, Hard and Popular. The easy and medium problems of the NeetCode 150 list are all included;
Popular means the problem is on the Blind 75 list. The problems added to complete the list are in `build/more_dsa.py`.

## Board

A whiteboard sits in the bottom half of the screen (press `B` to hide or show it).
On the landing page it stays closed until you open it.
- Drag its top edge to stretch it; double-click the edge for full or half screen.
- Write with a pen, finger or mouse, or press `T` and click to type. The page has no end: scroll it with the
  mouse wheel or two fingers, and pinch or Ctrl + wheel to zoom.
- After the first pen contact, fingers and palm only scroll. The ☝️ button turns finger drawing back on.
- "Write notes" on a question opens a separate board for that question. The list on the left of the toolbar switches boards.
- White, black or green board; grid, lines or plain; pages; undo; image export; STAR, system design and coding templates.

## Interview preparation

- **My plan**: interview date, daily goal, streak, weakest topics, and backup.
- **Daily practice**: rate each answer; forgotten questions come back the same day, known ones later,
  and always before the interview date.
- **Mock interview**: random questions with a timer for each, then a report by topic.

Boards and progress are stored only in the browser you use. Use "Save backup" on the My plan page to keep a copy
or to move them to another device.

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
self-contained copy: **Interview-Notes-offline.html** (everything inlined, about 14 MB).
Copy only that file to the device and open it in Chrome or Samsung Internet.
Rebuild it after `python build/build.py` with: `python build/standalone.py`.

## Differences, Java versions and streams

- "Differences" in the sidebar lists every "X vs Y" comparison as a table, by topic. The tables are in
  `build/differences_java.txt` and `build/differences_other.txt`. A table goes on top of the questions named on its
  `=` lines; without such a line it becomes a new question. The first lines of each file explain the format.
- The Java 11, 17 and 21 interview notes are in `build/java_versions.txt`; the Modern Java page has a button for each version.
- groupingBy, mapToInt, mapToDouble and the other stream operations are explained in `build/stream_operations.txt`.

## Programming Practice

85 Java 8 Stream questions in five groups: strings, numbers, collections and maps, senior-level coding, and concepts. Every example compiles on Java 8 and shows its output.

The questions are in `build/programming_practice.txt`. After changing them, run `node build/check_practice.js` (needs a JDK, 21 or newer): it runs every example and compares what it prints with the answer.

## Executor Framework

50 questions on thread pools at three levels (easy, medium, senior), 30 of them real scenarios. They are in `build/executor_framework.txt`, and `node build/check_practice.js` runs their examples too. An example with a Spring annotation is shown but not run.

## Advanced Interview Questions

56 senior-level questions in five groups: Kafka, microservices, payments, concurrency, and concurrent collections. They are in `build/advanced_questions.txt` and hold only what the other topics do not answer yet. `node build/check_practice.js` runs their Java examples.

## Project Interview Answers

135 spoken answers in 13 groups, from architecture to Spring Security, in `build/project_answers.txt`. The site is public, so names, employers, clients and internal figures stay out of this file. The pictures of the question packs are in `build/pictures`.

## Hibernate & Struts

49 questions in five groups: Hibernate concepts, Hibernate scenarios, Struts 1, Struts 2, and migration to Spring Boot. They are in `build/hibernate_struts.txt`, next to the basic questions in the Hibernate and Servlets topics. `node build/check_practice.js` runs the examples that print something.

## Java editor

Press **Java** in the top bar (or `J`) to write and run Java. The editor floats over the page, half of the screen high: drag its title bar up or down to move it, drag its top or bottom edge to change the height, and double-click the title bar to go back to half. The ◨ button puts it beside the notes instead.

- **Try it** on a Java example copies it into the editor, inside the `main()` of the `Demo` class. Its methods and classes go below `main()`, and its imports on top. An example that already has its own `main()` opens as it is. The button shows only on the 761 examples that compile.
- A class and a main method are optional, and the common imports are added for you. Your code starts with a `Demo` class and its `main()`, on Java 8; Java 11, 17, 21 and 25 can be chosen. An example that needs a newer Java selects it by itself.
- `Ctrl+Enter` runs the code. Put what the program reads from the keyboard in the **Input** tab.
- Your own code is saved in this browser and stays separate from the examples ("My code" in the list).
- The code is sent to Compiler Explorer (godbolt.org), or to Wandbox when that cannot be reached, so running needs the internet. Do not paste passwords or company code.

After changing the notes, run `node build/java_ok.js` (needs a JDK, 21 or newer) before `standalone.py` to find the examples that compile.

## Scenario questions and animations

- The Kafka, React and REST API documents added in December 2026 live in `build/more_notes.py`: 131 new questions,
  and 30 fuller answers for questions that were already here. The other 73 of their 232 questions were already answered well.
- Scenario questions and the extra explainers live in `build/scenarios.py` (sidebar: Scenario questions).
- Animations live in `assets/anim.js` (sidebar: Animations). `ANIM_RULES` in `build/build.py`
  attaches them to matching answers.
