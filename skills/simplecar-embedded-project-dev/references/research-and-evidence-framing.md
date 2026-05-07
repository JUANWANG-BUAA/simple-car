# Research and Evidence Framing

Use this reference when the task touches a thesis, capstone report, defense document, source-aware review, figure generation, or formal project positioning for `SimpleCar` or a similar embedded control platform.

## 1. Frame the Project Correctly

For this class of system, the strongest framing is usually:

- a problem-driven software re-engineering effort,
- not a technology-stack showcase,
- and not just a hardware feature list.

For `SimpleCar`, the core story is the transformation from a hard-to-maintain, hardware-bound, weakly observable control stack into a modular, simulation-capable, web-controlled, testable platform.

State the stack as supporting detail. The main argument should be:

1. what failed in the original engineering workflow,
2. what architectural boundary or policy was introduced,
3. how that boundary changed development, operation, or safety,
4. what evidence verifies the improvement.

## 2. Use a Standard Traceability Chain

For major claims, reconstruct this chain explicitly:

1. problem
2. requirement
3. design decision
4. implementation location
5. verification evidence

If one of these links is missing, the claim is weak.

Good deliverables include:

- a problem-to-requirement table,
- a requirement-to-design table,
- a source-to-thesis mapping,
- and a verification evidence map.

## 3. Handle Technology-Route Changes Honestly

Capstone and thesis projects often pivot during implementation. Do not hide that.

For `SimpleCar`, early materials may discuss routes such as:

- Qt or QML desktop GUI,
- MVVM in a desktop-framework sense,
- heavier multiprocessing assumptions.

The current mainline is a different route:

- Vue frontend,
- FastAPI backend,
- HTTP plus WebSocket boundary,
- single mainline with async service orchestration and simulation fallback.

Present that pivot as a constraint-driven refinement:

- remote-control needs changed the UI boundary,
- maintainability and deployment needs changed the service boundary,
- testability and hardware access changed the runtime design.

Do not reuse old-stack diagrams to explain the final system.

## 4. Keep Claims Source-Aware

Do not let thesis or report text drift away from the code.

Check these items against source or current docs before writing strong claims:

- route and page counts,
- command lists,
- runtime modes,
- hardware ranges,
- module counts,
- test counts,
- coverage or quality metrics,
- actual architecture boundaries,
- current auth and deployment behavior.

If a number or architecture view comes from an older snapshot, label it as historical. Do not present it as current fact.

## 5. Prefer Source-Derived Figures

Figure discipline matters.

Prefer:

- real hardware photos,
- real UI screenshots,
- source-derived architecture diagrams,
- regenerated metric charts,
- manually verified flow diagrams tied to the current code.

Avoid:

- decorative AI-style system overview art,
- duplicated diagrams with different captions,
- diagrams that describe a different stack than the actual implementation,
- stale charts copied from an old script or old metric run.

For `SimpleCar`, the companion artifact for deterministic figure generation is:

- `F:\\graduate\\tools\\generate_source_diagrams.py`

## 6. Close the Evidence Loop

Do not let a document claim more than the evidence supports.

Typical evidence surfaces for this class of project are:

1. static quality metrics,
2. functional tests,
3. simulation-to-runtime consistency checks,
4. operator workflow validation,
5. long-run stability data when available.

If the real data is missing:

- downgrade the claim,
- convert the section into a test plan or pending validation note,
- and keep the abstract, conclusion, and chapter summary consistent with that downgrade.

Never keep empty tables or placeholder text while still writing "the system has been verified."

## 7. SimpleCar Companion Artifacts in `F:\\graduate`

When the task is specifically about the thesis or defense materials, start here:

- Thesis entrypoint: `F:\\graduate\\main.tex`
- Design rationale: `F:\\graduate\\data\\chapter3.tex`
- Implementation choices and hybrid process: `F:\\graduate\\data\\chapter4.tex`
- Quality and validation chapter: `F:\\graduate\\data\\chapter5.tex`
- Source-to-thesis mapping: `F:\\graduate\\thesis_code_mapping.md`
- Living review and writing guidance: `F:\\graduate\\文字稿建议\\GPT5.5的建议.md`
- Figure review and source verification: `F:\\graduate\\插图建议\\figure_review_source_verification.md`
- Early-route context: `F:\\graduate\\opening_report.md`, `F:\\graduate\\midterm_report.md`

## 8. Reusable Method Lessons

The graduate materials reinforce several general lessons that are worth reusing beyond `SimpleCar`:

- choose embedded software methods based on resource limits, timing, and hardware-interface constraints, not fashion;
- simulation is most valuable when it is automatic, non-intrusive, and close enough to real timing to support regression;
- layered sensor or acquisition systems need observability and lifecycle control, not just device drivers;
- process isolation, subprocess management, or message passing are justified only where hardware or sensor runtime boundaries truly require them;
- validation chapters should quantify architectural improvement where possible, not only restate implementation details.

## 9. Expected Outputs for Thesis or Report Tasks

A strong result from this skill should usually leave behind:

- a correct project framing paragraph,
- synchronized counts and metrics,
- figure provenance that can be explained,
- explicit verified versus pending claims,
- file-level links back to source,
- and a short list of unresolved evidence gaps.
