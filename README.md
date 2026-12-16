# Pocket Modeller v0.2 (tile presets + editable dimensions)

## What's included in v0.2
- Keeps the original box/cylinder, move, rotate, resize, OBJ and FBX features.
- Adds a Tile Type dropdown with rectangular paving slab, rectangular brick, large concrete slab, square tile and custom box presets.
- Width, depth and height are editable in millimetres. Tap Add Tile to create the rectangular tile.
- The selected tile is stored as a box mesh; the preset name is retained in the scene metadata.

## Build the APK from your phone
1. Make a GitHub account and a new repository.
2. Upload main.py, model.py, buildozer.spec, relay.py, requirements.txt.
3. Add file > Create new file, name it `.github/workflows/build.yml`, paste in build.yml, commit.
4. Open Actions, wait for the build (can take a long while), download "apk", unzip, install.
   If it fails, send the build log screenshot for diagnosis. The Android build-tools version is pinned to 35.0.0 to avoid selecting a preview build-tools package.

## Connect Claude
1. Host relay.py as a web service (for example on Render) from the same repository.
   Build: `pip install -r requirements.txt`  Start: `python relay.py`
   Set environment variable KEY to a long random word. Keep it secret.
2. In Claude: add a custom connector with URL `https://YOUR-HOST/KEY/mcp`, no sign-in.
3. In the app, type `https://YOUR-HOST/KEY` and tap Connect.
Keep the app on screen (split screen with Claude) while using it: Android may pause it in the background.
