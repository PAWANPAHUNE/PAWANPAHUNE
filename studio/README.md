# Studio

Source of the scenes in `../assets`. Every scene is made of the same 84,128 points: one for each passage in the knowledge bases of [ControlPlane.ai](https://github.com/PAWANPAHUNE/ControlPlane_AI). Each scene is a pure function of time, so every frame can be reproduced.

- `cloud.npy`, `labels.npy`: where each passage sits (a 3D UMAP of its embedding) and which knowledge base it comes from.
- `shapes.py`: turns the points into the name, the internships and the projects. Writes `shapes/*.bin`.
- `engine.js`: the WebGL2 renderer. Light adds up in floating point, with depth of field, motion blur from 6 to 12 moments per frame, and a mode that draws ink on white.
- `scenes.js`: what happens in each scene. `render.cjs`: records it in Chrome.
- `render-all.sh`: records every scene in both themes and encodes looping AVIF files.

Run, from this folder, with ffmpeg (libsvtav1), Chrome and Node installed:

```bash
npm install playwright-core && pip install numpy pillow
mkdir -p shapes && python shapes.py
PW="$PWD/node_modules/playwright-core" OUT=out ./render-all.sh
```

Fonts: Archivo and Host Grotesk, both under the SIL Open Font License.

The picture rules in the profile README are written in two ways on purpose. When a visitor fixes GitHub to dark or light, GitHub rewrites every `(prefers-color-scheme: dark)` rule and drops any other condition in it. The rules for phones and reduced motion are therefore written `(prefers-color-scheme:dark)`, without the space, which GitHub leaves alone. Keep these colour-scheme rules as they are.
