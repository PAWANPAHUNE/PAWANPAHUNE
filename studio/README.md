# Studio

Source for the 3D scenes in `../assets`. Each scene is a pure function of time, so every frame is reproducible.

- `engine.js`: offline renderer. Averages about 20 passes per frame with moved lights for soft shadows, then adds bloom.
- `hero.js`: the name. Rapier simulates the balls against the exact shape of the letters.
- `plane.js`: ControlPlane.ai as a sorting machine. `tiles.js`: internships and projects. `desk.js`, `claim.js`: the audit desk.
- `graphics.py`: the link buttons (`pip install fonttools brotli uharfbuzz`, then `python graphics.py ../assets`).

Render: `npm install && npx playwright install chromium`, then `node shoot.mjs hero desktop 20 out/frames` or `./enc.sh tiles:foliox desktop 20 foliox 60` for a finished loop (needs `img2webp`).

Fonts: Bricolage Grotesque and Geist, both under the SIL Open Font License.
