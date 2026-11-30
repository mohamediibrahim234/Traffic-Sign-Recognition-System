# Project deliverables — DEPI Project Documentation Guidelines

Each item of the DEPI documentation table has its own folder. PDFs are the submission copies; the
`.docx` / `.pptx` files are the editable sources.

| # | Item (DEPI table) | DEPI deadline | Folder | Files |
|---|---|---|---|---|
| 1 | Project Planning & Management | 16 Oct 2026 | [Stage_1_Project_Planning_and_Management](Stage_1_Project_Planning_and_Management) | `01_Project_Planning_and_Management.pdf` |
| 2 | Literature Review | 16 Oct 2026 | [Stage_2_Literature_Review](Stage_2_Literature_Review) | `02_Literature_Review.pdf` |
| 3 | Requirements Gathering | 16 Oct 2026 | [Stage_3_Requirements_Gathering](Stage_3_Requirements_Gathering) | `03_Requirements_Gathering.pdf` / `.docx` |
| 4 | System Analysis & Design | 6 Nov 2026 | [Stage_4_System_Analysis_and_Design](Stage_4_System_Analysis_and_Design) | `04_System_Analysis_and_Design.pdf` / `.docx` |
| 5 | Implementation (Source Code & Execution) | 30 Nov 2026 | [Stage_5_Implementation](Stage_5_Implementation) | `05_Implementation.pdf` / `.docx` + [SOURCE_CODE.md](Stage_5_Implementation/SOURCE_CODE.md) |
| 6 | Final Presentation & Testing & Reports | 4 Dec 2026 | [Stage_6_Final_Presentation_Testing_and_Reports](Stage_6_Final_Presentation_Testing_and_Reports) | `06_Final_Presentation.pptx` / `.pdf`, `06_Final_Report_and_Testing.pdf` / `.docx`, `06_Video_Demo_annotated.mp4` |

## What each document contains

- **Stage 3 – Requirements Gathering:** problem statement, stakeholders, elicitation method, 13 functional
  requirements (FR-01..FR-13), 10 non-functional requirements (NFR-01..NFR-10), user stories, data requirements,
  constraints, and a traceability matrix (objectives → requirements → tasks → test cases).
- **Stage 4 – System Analysis & Design:** architecture, use-case and sequence diagrams, data and preprocessing design,
  model designs, API specification with error codes, UI design, video module, deployment design, design decisions.
- **Stage 5 – Implementation:** environment, module-by-module implementation, how to run, data-pipeline checks,
  training runs on the Colab T4 GPU, model comparison and selection, deployment, deviations from the plan.
- **Stage 6 – Final report & testing:** results against every objective, model evaluation and error analysis,
  the full test table (24 automated + 7 manual tests), the video demo results, limitations, future work; plus the
  12-slide presentation and the annotated demo video.

All Stage 3–6 documents are generated from the real results in `reports/` by
`scripts/build_deliverables.ps1`; re-run it after retraining to refresh every number.
