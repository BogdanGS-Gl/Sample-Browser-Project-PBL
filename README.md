# Sample Browser (CrateTrack)

> **Granular Audio Passage Discovery and Acoustic Bookmarking for Independent Music Producers**

[![Course](https://img.shields.io/badge/Course-FAF.PCAS25.1%20(PBL)-blue.svg)](conceptual_design/docs/guidelines/PCAS_Project_PBL_Guideline.pdf)
[![Institution](https://img.shields.io/badge/Institution-UTM%20%2F%20FCIM-red.svg)](https://utm.md/)
[![Status](https://img.shields.io/badge/Status-Midterm%201%20Passed%20%7C%20Midterm%202%20Field%20Validation-success.svg)]()
[![Report](https://img.shields.io/badge/Report-LaTeX%20%2F%20PDF-orange.svg)](conceptual_design/FAF.PCAS25.1_Team16_Report.pdf)

---

## 📌 Executive Summary

**Sample Browser (CrateTrack)** is an academic software engineering project developed within the **Problem-Based Learning (PBL)** framework at the **Technical University of Moldova (UTM)**. 

Independent music producers operating in sample-based genres (hip-hop, lo-fi, neo-soul, electronic) spend disproportionate hours manually scrubbing through full-length recordings to locate short, usable 4–30 second passages (such as isolated drum breaks, vocal-free Rhodes progressions, or clean melodic hooks). 

Contemporary platforms (Spotify, YouTube) index audio strictly by **whole-track metadata** (Artist, Title, Album), leaving creators trapped between generic, overused loop libraries (Splice) and unstructured, fatiguing crate-digging across streaming catalogs. **Sample Browser** resolves this via:
1. **Sub-Track Timestamp Indexing (`start_time`, `end_time`):** Zero server-side audio downloading or parsing (100% compliant with YouTube API Section III.E Terms of Service). Playback is handled client-side via the official YouTube IFrame Player API.
2. **Two-Tier Preset Taxonomy:** Eliminating tag disagreement and vocabulary friction through high-priority objective tags (*Isolation*, *Instrumentation*, *Section Role*) paired with instant audio auditioning.
3. **Seed-Passage ("Berrypicking") Exploration:** Navigation by associative chains from acoustic segments the producer is actively listening to, bypassing blank text search queries.

---

## 👥 Team 16 Members & Responsibilities

* **Mentor:** Prof. Elena Graur (Technical University of Moldova, FCIM)
* **Students (FAF-261 / FAF-262 / FAF-263):**
  * **Bogdan Glavan** (`FAF-261`) — *Team Leader*: Project coordination, YouTube IFrame architecture boundaries, and Berrypicking UI concept design.
  * **Leonid Tiscenco** (`FAF-263`) — *Methodology & Systems Architecture*: Architectural analysis, pivot synthesis, and validation hypothesis formulation ($H_1$–$H_6$).
  * **Andrei Simon** (`FAF-261`) — *Field Validation & Customer Discovery*: Interview questionnaire drafting, producer outreach, and field interviews.
  * **Nikita Creciun** (`FAF-263`) — *Domain Analysis & Competitive Research*: Problem analysis refinement, market landscape, and comparative SWOT benchmarking.
  * **Mihai-Constantin Sîrghii** (`FAF-262`) — *User Research & Personas*: Target creator segmentation, user personas (Annie Lee & Alex Rivera), and workflow mapping.

> [!NOTE]
> Within the Problem-Based Learning (PBL) framework, team members collaboratively conduct customer validation interviews (~4 interviews per student, $N \approx 20$ total) and jointly author project specifications.

---

## 🚀 Key Project Deliverables

| Deliverable | Format | Path / Link | Description |
| :--- | :--- | :--- | :--- |
| **Academic Project Report** | LaTeX / PDF | [`main.tex`](conceptual_design/report/main.tex), [`full.tex`](conceptual_design/report/full.tex), [`FAF.PCAS25.1_Team16_Report.pdf`](conceptual_design/FAF.PCAS25.1_Team16_Report.pdf) | Midterm 1 & Midterm 2 engineering report with mixed-methods validation ($N_1 = 6$ interviews, $N = 11$ survey), $H_1$–$H_6$ pivots, and SRS (`FR-01`–`FR-09`). |
| **UFD & UML Diagram Set** | HTML / SVG / PNG | [`sample_browser_diagrams.html`](conceptual_design/report/images/diagrams/sample_browser_diagrams.html), [`images/diagrams/`](conceptual_design/report/images/diagrams/) | Standalone HTML suite + 17 normalized SVG/PNG diagrams (8 UML, 8 UFD, and UFD notation legend) built from `normalized_diagrams.mmd`. |
| **Hi-Fi Mockups** | HTML suite / JS / PNG | [`sample_browser_mockup_suite.html`](conceptual_design/mockups/sample_browser_mockup_suite.html), [`export_mockups.py`](conceptual_design/scripts/export_mockups.py), [`serve_mockups.sh`](scripts/serve_mockups.sh), [`report/images/mockups/`](conceptual_design/report/images/mockups/) | Interactive 9-view web-catalog UI suite (`S1–S8`, including mobile `S3m`) in a clean neutral light aesthetic, with real YouTube thumbnails, Live YT IFrame auto-loop mode, and 2x PNG export. |
| **Interactive HTML Pitch Deck** | HTML | [`conceptual_design/presentation/html/index.html`](conceptual_design/presentation/html/index.html) | Responsive 16:9 minimalist visual pitch deck ([`variant_3_clean_pitch.html`](conceptual_design/presentation/html/variant_3_clean_pitch.html)) for Midterm 2 defense. |
| **Interview Transcripts & Viewer** | JSON / Python | [`conceptual_design/data/interviews/transcripts/`](conceptual_design/data/interviews/transcripts/) | WhisperX dialogue transcripts ($P_{01}$–$P_{06}$, `original/` & `en/`) and interactive CLI reader (`viewer.py`). |
| **Empirical Hypotheses Synthesis** | Markdown / PDF | [`Sample_Browser_hypotheses_and_results.md`](conceptual_design/interview_files/Sample_Browser_hypotheses_and_results.md), [`Sample_Browser_hypotheses_and_results.pdf`](conceptual_design/interview_files/Sample_Browser_hypotheses_and_results.pdf) | Consolidated evaluation of $H_1$–$H_6$ across $N = 11$ usable survey responses and $N_1 = 6$ interviews. |
| **Interview Recordings Catalog** | Markdown / Drive | [`conceptual_design/data/interviews/recordings/README.md`](conceptual_design/data/interviews/recordings/README.md) | Direct index to video/audio recordings on Google Drive. |
| **Course Guidelines & Summaries** | Markdown / DOCX | [`conceptual_design/docs/guidelines/`](conceptual_design/docs/guidelines/) | Course requirements, syllabus summary, and executive summary of mandatory 2026 template. |
| **Validation Protocol & Script** | Markdown | [`conceptual_design/docs/validation_protocol.md`](conceptual_design/docs/validation_protocol.md) | Single Source of Truth for $N \approx 20$ interviews and Google Forms survey. |
| **Customer Interview Kit** | PDF / TeX / MD / HTML | [`conceptual_design/interview_files/`](conceptual_design/interview_files/) | EN/RU 10-question Mom Test scripts, live interview plan, flow helper, and multi-language survey links. |
| **Google Drive Storage Workflow** | Markdown | [`conceptual_design/docs/gdrive_storage_workflow.md`](conceptual_design/docs/gdrive_storage_workflow.md) | Replaces DVC: lightweight Git tracking paired with team Google Drive media storage. |
| **Telegram Sync Automation** | Python Script | [`scripts/sync_telegram_chat_to_gdrive.py`](scripts/sync_telegram_chat_to_gdrive.py) | Reusable tool syncing chat attachments to Google Drive and embedding links into `result.json`. |
| **Beamer Presentation** | PDF / PPTX | [`conceptual_design/presentation/presentation.pdf`](conceptual_design/presentation/presentation.pdf) | Original Midterm 1 slide deck with architecture and SWOT appendices. |

---

## 🗂️ Repository Structure

```text
sample-browser/
├── README.md                      # Project overview, team onboarding, and architectural index
├── .gitignore                     # Ignore rules for LaTeX, media (*.mp4, *.mp3, *.wav, archives) & OS files
├── scripts/
│   ├── build_normalized_diagrams.py    # Symlink: builds 16 UML/UFD SVG/PNGs + sample_browser_diagrams.html
│   ├── build_report.sh                 # Symlink: syncs full.tex and compiles both report PDFs
│   ├── export_mockups.py               # Symlink: exports S1–S8 mockups to PNG via Playwright Chromium
│   ├── serve_mockups.sh                # Symlink: serves mockups over localhost for live YouTube IFrame
│   └── sync_telegram_chat_to_gdrive.py # Symlink: Telegram chat media uploader
│
└── conceptual_design/
    ├── FAF.PCAS25.1_Team16_Report.pdf   # Compiled PDF report (recompile after LaTeX edits)
    │
    ├── docs/                            # CANONICAL DOCUMENTATION (Single Source of Truth)
    │   ├── validation_protocol.md       # Hypotheses, 10-Q Mom Test script, 4 recruitment channels
    │   ├── report_text.md               # Early markdown draft of the academic report
    │   ├── gdrive_storage_workflow.md   # Google Drive team remote storage rules (replacing DVC)
    │   ├── specs/                       # Modeling specs and report audit logs
    │   │   ├── audit_inconsistencies.md # Cross-check audit against guidelines & template
    │   │   └── ufd_spec.md              # UFD & UML v4 specification and traceability matrix
    │   ├── guidelines/                  # Course guidelines and executive summaries
    │   │   ├── MANDATORY_PBL report_template_26.docx      # Official 2026 mandatory template
    │   │   ├── MANDATORY_PBL_report_template_26_summary.md # Distilled requirements & conflict analysis
    │   │   ├── Mockups and user flows (and UML ref).pdf   # UFD / Mockup / UML lecture slides
    │   │   ├── Mockups_and_user_flows_and_UML_ref_summary.md # Executive summary of UFD & mockup rules
    │   │   ├── PCAIT_Latex_Presentation_Slides.pdf        # LaTeX academic writing intro slides
    │   │   ├── PCAIT_Latex_Presentation_Slides_summary.md # Executive summary of LaTeX guide
    │   │   ├── PCAS_Freerider_Protocol.pdf                # Team free-rider escalation protocol
    │   │   ├── PCAS_Freerider_Protocol_summary.md         # Executive summary of escalation rules
    │   │   ├── PCAS_Project_PBL_Guideline.pdf             # Course syllabus from Prof. Elena Graur
    │   │   ├── PBL_GUIDELINE.md                           # Markdown transcript of syllabus
    │   │   ├── PCAS_Project_PBL_Guideline_summary.md      # Summary of grading rubrics & milestones
    │   │   ├── PCAS_Project_PBL_Marking.pdf               # Official Midterm 1 evaluation grid
    │   │   └── PCAS_Project_PBL_Marking_summary.md        # Executive summary of grading criteria
    │   └── templates/                   # University templates and LaTeX cheat sheets
    │       ├── getting_started.md
    │       ├── latex_cheat_sheet.md
    │       └── presentation_template.docx
    │
    ├── interview_files/                 # Customer validation assets, synthesis & survey links
    │   ├── Sample_Browser_hypotheses_and_results.md       # Empirical synthesis (H1–H6, N=11 survey + 6 interviews)
    │   ├── Sample_Browser_hypotheses_and_results.pdf      # PDF export of hypotheses & results
    │   ├── SB_Interview_Questions.pdf / .tex              # Typeset 10-question EN interview script
    │   ├── SB_Interview_Questions_RU.pdf / .tex           # Russian interview script
    │   ├── SB_Live_Interview_Plan_RU.md / .pdf / .tex     # Live interview guide (RU)
    │   ├── interview_flow_helper.html                     # Interactive interview helper
    │   ├── interview_questions_tailored.md                # Tailored interview follow-ups
    │   ├── pre_interview_screening_questions.md           # Screening questionnaire
    │   └── form_links.md                                  # Google Forms distribution links (EN, RO, RU)
    │
    ├── data/                            # Customer validation data and interviews
    │   └── interviews/
    │       ├── README.md                # Overview of customer discovery data
    │       ├── Sample_Browser_hypotheses_and_results.docx # Source DOCX synthesis
    │       ├── recordings/              # Media directory (binaries ignored by Git)
    │       │   └── README.md            # Direct Google Drive catalog for recordings
    │       └── transcripts/             # Qualitative interview data (P01–P06)
    │           ├── en/                  # English-normalized WhisperX transcripts (1–6)
    │           ├── original/            # Original-language WhisperX transcripts (1–6)
    │           └── viewer.py            # Interactive CLI viewer for WhisperX transcripts
    │
    ├── mockups/                         # Interactive HTML mockup suite & assets
    │   ├── assets/
    │   │   └── logo.svg                 # Lucide disc-3 brand mark
    │   ├── export_mockups.js            # Node Playwright/Puppeteer exporter (with --anatomy mode)
    │   ├── sample_browser_mockup_suite.html # 9-view neutral web-catalog UI suite (S1–S8, S3m) + YouTube IFrame
    │   └── thumbs/                      # Local 16:9 YouTube thumbnails for offline/PDF rendering
    │
    ├── meetings/                        # Official team minutes & decisions
    │   └── 2026-11-07_pivot_meeting_notes.md  # Architectural pivot notes (Bogdan & Leonid debate)
    │
    ├── report/                          # LaTeX source code for the project report
    │   ├── main.tex                     # Master modular LaTeX document
    │   ├── full.tex                     # Single-file LaTeX report (all .tex sections inlined)
    │   ├── tum_report.cls               # Technical University of Moldova document class
    │   ├── title_page.tex               # Title and signature page
    │   ├── abstract.tex                 # Project abstract
    │   ├── abbreviations.tex            # Mandatory List of Abbreviations
    │   ├── introduction.tex             # Introduction (unnumbered)
    │   ├── midterm1.tex                 # Chapter 1: Problem Analysis and Conceptual Proposal
    │   ├── midterm2.tex                 # Chapter 2: Empirical Customer Validation, SRS & UML
    │   ├── conclusion.tex               # Conclusions (unnumbered)
    │   ├── bibliography.tex             # Academic & industry references
    │   ├── appendix_a.tex               # Appendix A: Sequence Diagrams
    │   ├── appendix_b.tex               # Appendix B: User Flow Diagrams
    │   └── images/                      # Vector diagrams & UI mockups
    │       ├── diagrams/                # Normalized diagrams (normalized_diagrams.mmd, HTML, 00_legend, ufd/, uml/)
    │       ├── mockups/                 # 9 high-resolution UI captures (S1–S8, S3m)
    │       ├── problem_bottlenecks.png  # M1 domain bottleneck diagram (.png/.svg)
    │       ├── architecture_overview.png # Client-side YouTube IFrame pointer architecture (.png/.svg)
    │       ├── before_after_workflow.png # Before/After producer digging comparison (.png/.svg)
    │       ├── ui_concept_mockup.png    # Conceptual wireframe (.png/.svg)
    │       └── milanote_map.png         # Initial Milanote concept board
    │
    ├── presentation/                    # Presentations (Beamer & HTML)
    │   ├── html/                        # Interactive 16:9 Presentation Deck (Chosen Pitch Format)
    │   │   ├── index.html               # Hub & presentation launcher
    │   │   ├── variant_3_clean_pitch.html # Minimalist, photo-centric startup pitch deck
    │   │   └── assets/                  # High-resolution studio photography & hardware visuals
    │   ├── README.md                    # Context note regarding Midterm 1 vs. post-pivot architecture
    │   ├── main.tex                     # Master Beamer LaTeX file
    │   ├── presentation.pdf             # Compiled Beamer presentation slides
    │   ├── output.pptx                  # PowerPoint conversion
    │   └── images/                      # Slide graphics & photos
    │
    ├── scripts/                         # Automation tools
    │   ├── build_normalized_diagrams.py # Normalized SVG/PNG & HTML diagram generator
    │   ├── build_report.sh              # LaTeX build script (main.tex + full.tex -> PDFs)
    │   ├── export_mockups.py            # Playwright Chromium PNG mockup exporter
    │   ├── generate_diagrams.py         # Midterm 1 vector diagram generator (Inkscape)
    │   ├── serve_mockups.sh             # Local HTTP server for live YouTube IFrame preview
    │   ├── sync_telegram_chat_to_gdrive.py # Telegram media uploader & result.json link updater
    │   └── telegram_media_cache.json    # Upload cache mapping local files to Google Drive IDs
    │
    └── archive/                         # Historical archive (early drafts & audits with deprecation notices)
        ├── README.md                    # Explanation of superseded concepts and project evolution
        ├── audits/                      # Independent audit reports (RU/EN) identifying initial gaps
        ├── early_drafts/                # Pre-pivot drafts (Oct 2026) with explicit [!WARNING] banners
        │   └── interviews/              # Deprecated questionnaire versions (OLD_InterviewQ_update1/2)
        ├── milestone0_ideation/         # Milanote ideation maps and initial pitch attempts
        └── raw_logs/                    # Team communication records
            └── TelegramChatExport_2026-11-19/
                └── result.json          # Chat export with 135 direct permanent Google Drive links
```

---

## 🛠️ Instructions for Team Members

### 1. Compiling the LaTeX Report & Regenerating Assets
Use the helper scripts from the repository root:
```bash
./scripts/build_report.sh                  # Updates full.tex & compiles main.pdf + FAF.PCAS25.1_Team16_Report.pdf
python3 scripts/build_normalized_diagrams.py  # Rebuilds 17 SVGs/PNGs + sample_browser_diagrams.html
uvx --from playwright python scripts/export_mockups.py  # Exports mockup PNGs to report/images/mockups/
./scripts/serve_mockups.sh                 # Opens mockups on http://127.0.0.1:8765 (live YouTube IFrame)
```
*(Pass `--full` to `./scripts/build_report.sh` to compile directly from `full.tex`.)*

### 2. Viewing the Interactive HTML Presentation
Open [`conceptual_design/presentation/html/index.html`](conceptual_design/presentation/html/index.html) in any modern browser or jump directly to the active deck:
* **Active Deck:** [`conceptual_design/presentation/html/variant_3_clean_pitch.html`](conceptual_design/presentation/html/variant_3_clean_pitch.html)
* **Controls:** `→` / `Space` (Next slide), `←` / `Backspace` (Previous slide), `F` (Toggle 16:9 fullscreen mode).

### 3. Reading Interview Transcripts (Interactive CLI Viewer)
To inspect qualitative dialogues with timestamps, search keywords, and speaker turns:
```bash
python3 conceptual_design/data/interviews/transcripts/viewer.py
```

### 4. Syncing Telegram Chat Backups to Google Drive
When exporting an updated Telegram chat history into `conceptual_design/archive/raw_logs/`:
```bash
python3 scripts/sync_telegram_chat_to_gdrive.py --delete-local
```
This automatically uploads new media to Google Drive, updates `result.json` with direct drive URLs, and cleans local binaries.

### 5. Running Customer Interviews (Midterm 2 Protocol)
* Review the interview script and rules in [`conceptual_design/docs/validation_protocol.md`](conceptual_design/docs/validation_protocol.md).
* **Sample Target:** $N \approx 20$ recorded video interviews (~4 per team member) across 4 channels (University peers, Instagram DMs, Discord servers, and YouTube sample-flip creators).
* **Language:** Any language (English, Romanian, Russian) as long as the respondent is an active music maker.
* **Core Rule:** Strictly adhere to *The Mom Test* (ask about concrete past behavior in recent digging sessions; do not pitch future hypothetical features).
