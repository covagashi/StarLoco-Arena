shader_type spatial;
render_mode cull_disabled;

// S55c: toon.gdshader drawn on both sides, for a garment's cloth (its
// "cloth_*" materials): through an open neckline or armhole the eye meets the
// inside of the cloth, which the back-face cull dropped (the ink's inverted
// hull showed black there). Godot turns NORMAL round on the back face.
#include "res://src/anims/toon.gdshaderinc"
