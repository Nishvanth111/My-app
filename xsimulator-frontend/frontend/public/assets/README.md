# Put your files here
- models/    .glb .gltf .stl .obj  (use self-contained .glb where possible)
- images/    .png .jpg
- documents/ .pdf
- data/      .csv .json

Then list each file in manifest.json:
{ "files": [ { "name": "Panel", "path": "models/panel.stl", "subsystem": "NIKOTES-1", "units": "mm", "up_axis": "z" } ] }
units: mm | cm | m.  up_axis: y | z.
Everything in public/ is visible to anyone who can open the app. Do not put restricted material on a hosted copy.
