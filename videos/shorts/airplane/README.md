# हवाई जहाज़ कैसे उड़ता है (Hindi Short, 9:16, ~54 s)

- `render.py`: 11 procedural Blender shots (reuses helpers from `../submarine` and `../pressure-cooker`). The wing airflow is a real potential-flow solution around a Joukowski aerofoil, so the air over the top reaches the back first.
- `finish.py`: voice placement, synthesised jet sound and music, Hindi captions and labels, final encode.
- `narration_hi.mp3`: Speko, Google voice "Charon". `words_raw_hi.json`: raw word timings.

    python render.py FRAMES 720 4 0 1306
    python finish.py narration_hi.mp3 words_raw_hi.json FRAMES WORK out.mp4

Facts: lift is explained by the wing turning air downward (NASA Glenn), not by "equal transit time".
80 t and 250 km/h are typical of an A320/737-size jet. Glide: about 15:1 to 17:1, so 150 km from 10 km is a careful figure.
The path to the runway in the glide shot is drawn steeper than in reality so it fits the frame.
