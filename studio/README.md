# Studio

Source for the images in `../assets`.

- `hero.html` is the 3D stamp scene (three.js). Edit the claims in `CARDS`.
- `shoot.mjs` renders it to frames: `npm i three@0.170 playwright`, then `node shoot.mjs desktop 24 frames` (or `mobile`). Join them with `img2webp -loop 0 -lossy -q 72 -d 42 frames/*.png -o ../assets/hero.webp`.
- `graphics.py` draws the diagrams, dot charts and buttons: `pip install fonttools brotli uharfbuzz`, then `python graphics.py ../assets`.

Fonts: Bricolage Grotesque and Geist, both under the SIL Open Font License.
