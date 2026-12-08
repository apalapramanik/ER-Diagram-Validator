# presentation/: the slides (mini poster)
`ER_Validator_Slides.pptx` has 12 slides (16:9): title and members, motivation, approach and pipeline, methods 1 and 2, method 3 (LLM prompt structure), data,
main results, per-type and per-severity results, name reliance, time and computational complexity, highlights, conclusions and limits.
All slide text is at least 18 pt (the build script stops with an error if any text is smaller; text inside the figures is part of the images).
Speaker notes (talking points and likely questions) are in the notes of every slide.

Rebuild from the saved results (every number on the slides is read from `results/*.json`, the figures from `paper/figures/`):
```
./.venv/bin/pip install -r requirements-dev.txt
./.venv/bin/python presentation/build_slides.py        # from the project root; writes ER_Validator_Slides.pptx and qr_repo.png
```
To get a PDF, open the .pptx in PowerPoint (File, Save As, PDF).
Colors: navy 2b4162, orange fa9f42, dark red 721817 (the same as the figures). Fonts: Cambria for titles, Calibri for text.

## Poster

`poster/poster.html` is a one-sheet poster (36 x 24 in) with a QR code (`poster/qr.png`) that links to this repository. It uses the figures in `paper/figures/`. Export with Chrome:

```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --no-pdf-header-footer --print-to-pdf=presentation/poster/poster.pdf file://$PWD/presentation/poster/poster.html
```

The ready-made files are `poster/poster.pdf` and `poster/poster.png`.
