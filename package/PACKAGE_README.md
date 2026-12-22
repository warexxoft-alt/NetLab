# CPE451 practical companion

This is a lecturer master package containing answer keys. Distribute candidate papers separately.

This folder accompanies the expanded textbook, graded question bank, lecturer slides and specimen examinations. All datasets are synthetic teaching scenarios. Preserve binary strings, addresses and octal modes as text when importing them into a spreadsheet.

## Quick start

Use Python 3.10 or later. The following three commands require only the Python standard library. Run them from this folder:

```bash
python scripts/generate_data.py
python scripts/analyse_cases.py
python scripts/validate_package.py
```

Generation replaces the supplied synthetic CSV files with the reproducible baseline. Save altered experiments under another name or folder before regenerating. Analysis writes `case_results.json`. Validation checks finite examples and model properties. It does not validate IOS configuration syntax or a real network.

## Package contents

- `deliverables/`: editable textbook, 64-slide PowerPoint with lecturer notes, graded question bank, candidate papers, separate marking schemes, review report.
- `datasets/`: fifteen chapter CSV files and a field, unit and provenance manifest.
- `scripts/`: generation, analysis, algorithms, graph simulator and checks.
- `configs/`: seventeen Cisco-style teaching templates. These require local simulator/device validation.
- `screenshots/`: eight rendered captures of executed teaching-model reports. These are not Packet Tracer/GNS3 screenshots.
- `LAB_GUIDE.md`: configuration steps, fault exercises and native screenshot checklist.
- `DATASET_DICTIONARY.md`: per-chapter task, fields, units and interpretation.

## Assessment use

UG A and B are alternative 70-mark final papers. The practical paper carries 20 marks. Continuous assessment remains a separate 10 percent. The 100-mark PG paper and PG bank are optional advanced resources. Keep the marking schemes and answer bank out of candidate distributions. Papers are original specimens for moderation, not official past examinations.

## Evidence boundaries

The illustrated baseline textbook retains its diagrams, AI activity pictures and exercise implementation panels. AI pictures illustrate activities and are not measurements. New report captures show output of the companion code. Native Packet Tracer/GNS3 screenshots and device tests remain lecturer acceptance tasks because those applications were unavailable during preparation. Do not use graph iterations as measured RIP/OSPF convergence times. The review is an authoring-stage self-review rather than independent peer review.

## Optional report regeneration

`python scripts/render_reports.py` requires ReportLab and PyMuPDF. These optional packages only render evidence images and are unnecessary for calculations or data validation. The bundled PNG files are ready to view.
