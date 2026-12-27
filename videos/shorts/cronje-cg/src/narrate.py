"""English narration through ElevenLabs, one request, with character timings -> audio/narration.mp3, audio/words.json"""
import json, base64, subprocess, sys, os
VOICE = sys.argv[1] if len(sys.argv) > 1 else 'nPczCjzI2devNBz1zQrb'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '../audio/narration')
LINES = ["This was the golden boy of South African sport: Hansie Cronje.", "A captain so admired, even Nelson Mandela praised him.", "But he had one weakness... money.",
         "Bookmakers came with cash, and Cronje listened. Once, he even took an offer to lose a match, to his whole team!",
         "January 2000, Centurion. The Test against England had been almost completely washed out by rain.", "So Cronje made England's captain an offer: let's each give up an innings, and play for a result.",
         "England won, and the world applauded Cronje's sporting spirit.", "But the truth? A bookmaker had given him around five thousand pounds, and a leather jacket.",
         "Then, police in Delhi were listening to a bookmaker's phone. And the voice on the other end... was Cronje's.", "First, he denied it. Then, he confessed. And he was banned from cricket for life.",
         "Two years later, he died in a plane crash. He was just thirty-two.", "It took him years to become a hero. And one phone call, to lose it all."]
T = ' '.join(LINES)
r = subprocess.run(['curl', '-sS', '-m', '100', f'https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128', '-H', 'xi-api-key: dummy', '-H', 'content-type: application/json', '-d',
                    json.dumps(dict(text=T, model_id='eleven_multilingual_v2', seed=7, voice_settings=dict(stability=.42, similarity_boost=.8, style=.35, speed=1.08)))], capture_output=True, text=True).stdout
d = json.loads(r)
if 'audio_base64' not in d: sys.exit(r[:600])
open(OUT + '.mp3', 'wb').write(base64.b64decode(d['audio_base64'])); a = d['alignment']; c, s, e = a['characters'], a['character_start_times_seconds'], a['character_end_times_seconds']
W, i, out = [], 0, []
for li, L in enumerate(LINES):
    for w in L.split(): W.append([li, w, round(s[i], 2), round(e[i + len(w) - 1], 2)]); i += len(w) + 1
assert len(c) == len(T), (len(c), len(T))
json.dump(W, open(OUT + '.words.json', 'w'), ensure_ascii=False)
for li, L in enumerate(LINES): x = [w for w in W if w[0] == li]; print(li, x[0][2], x[-1][3], ' '.join(f'{w[1]}@{w[2]}' for w in x))
