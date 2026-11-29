# Decided

Answered, with the reason. Raised again only if it gets clearly worse.

### I-0001 · LOOSE-NUMS · enemies/vulture_thug/cube_thug.py
- **What:** 27 lines use a number written straight into the code instead of a named setting.
- **Where:** `30: 'knee_l': (0.26, 0.05, 0.48), 'sho_r': (-0.22, 0.10, 1.40), 'sho_l': (0.24, 0.10, 1.40),` · `31: 'elb_r': (-0.32, 0.10, 1.08), 'elb_l': (0.36, 0.12, 1.08), 'neck': (0.0, 0.08, 1.50)}` · `40: 'walk1': {'thigh_r': -24, 'thigh_l': 20, 'shin_l': 28, 'arm_r': 16, 'arm_l': -16, 'fore_l'`
- **Suggested fix:** Give each new number a name in the project's settings table, with a comment, and use the name.
- **Seen:** 2026-11-29
- **Verdict:** keep: the 27 lines are the rows of the script's named settings tables (JOINT, POSES, TIPS, COLOURS, CUT at the top, each with a comment); a pose IS its numbers, so they cannot be named one by one. The loose numbers outside the tables were named (outputs byte-identical); region()'s placeholder colour bands go with the textured Meshy export.
<!-- inspector {"id": "I-0001", "kind": "LOOSE-NUMS", "path": "enemies/vulture_thug/cube_thug.py", "detail": "", "value": 27, "seen": "2026-11-29", "what": "27 lines use a number written straight into the code instead of a named setting.", "fix": "Give each new number a name in the project's settings table, with a comment, and use the name.", "examples": ["30: 'knee_l': (0.26, 0.05, 0.48), 'sho_r': (-0.22, 0.10, 1.40), 'sho_l': (0.24, 0.10, 1.40),", "31: 'elb_r': (-0.32, 0.10, 1.08), 'elb_l': (0.36, 0.12, 1.08), 'neck': (0.0, 0.08, 1.50)}", "40: 'walk1': {'thigh_r': -24, 'thigh_l': 20, 'shin_l': 28, 'arm_r': 16, 'arm_l': -16, 'fore_l'"], "note": "", "session": "120cdaaf-11e4-4db9-90c3-8356dedde031"} -->

### I-0002 · DEEP-NESTING · enemies/vulture_thug/cube_thug.py
- **What:** cubes() at line 152 nests 6 levels deep.
- **Suggested fix:** Return early, or move the inner loop or branch into a named helper.
- **Seen:** 2026-11-29
- **Verdict:** fix later: enemies/README.md To do - split cubes() and export() into helpers
<!-- inspector {"id": "I-0002", "kind": "DEEP-NESTING", "path": "enemies/vulture_thug/cube_thug.py", "detail": "cubes", "value": 6, "seen": "2026-11-29", "what": "cubes() at line 152 nests 6 levels deep.", "fix": "Return early, or move the inner loop or branch into a named helper.", "examples": [], "note": "", "session": "120cdaaf-11e4-4db9-90c3-8356dedde031"} -->

### I-0003 · DEEP-NESTING · enemies/vulture_thug/cube_thug.py
- **What:** export() at line 187 nests 6 levels deep.
- **Suggested fix:** Return early, or move the inner loop or branch into a named helper.
- **Seen:** 2026-11-29
- **Verdict:** fix later: enemies/README.md To do - split cubes() and export() into helpers
<!-- inspector {"id": "I-0003", "kind": "DEEP-NESTING", "path": "enemies/vulture_thug/cube_thug.py", "detail": "export", "value": 6, "seen": "2026-11-29", "what": "export() at line 187 nests 6 levels deep.", "fix": "Return early, or move the inner loop or branch into a named helper.", "examples": [], "note": "", "session": "120cdaaf-11e4-4db9-90c3-8356dedde031"} -->
