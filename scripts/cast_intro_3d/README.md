# 3D cast intro (12 s)
Needs Python 3.13 with `bpy==5.3.1 numpy scipy scikit-image opencv-python-headless pillow fonttools`, plus `CHR_Paxy_v002.blend`, `CHR_Prag_v002.blend` (project files, characters/models), `Titan.ttf` and `logo.png` (channel logo) beside the scripts.

1. `python scene.py plates <shot 0-5> 100 14 pl` renders the jungle layers, `python logfix.py` the log.
2. `python scene.py title <0-4> ti` and `python scene.py wipe 0 wi` render the names and leaf transition.
3. `python scene.py char <shot> <first> <last> 1 100 10 ch` renders the characters with shadows.
4. `python comp.py out 0-287` puts the layers together, then `../cast_intro_2d/enc.sh out/f_%04d.jpg video.mp4` encodes with the sound from `../cast_intro_2d/audio.py`.
5. `python save_models.py <folder>` saves the kitten, puppy and butterfly as .blend files.

Shot starts: 0, 45, 89, 134, 178, 221 (288 frames, 24 fps). Rendered with Cycles on CPU because the cloud machine has no GPU for EEVEE.
