# house-pitch

A family slideshow and the step-by-step hub that followed it.

- `index.html` and the other pages at the top level: the hub (built files, served by GitHub Pages)
- `slides/`: the slideshow, including the "fix my numbers" calculator on slide 15
- `src/hub/`: the hub's text and layout. Rebuild with `python3 src/hub/build_hub.py`
- `src/deck/`: the slideshow's source, photos and font. Rebuild with `python3 src/deck/build.py`

Edit the files under `src/`, rebuild, and commit both the source and the built pages.
