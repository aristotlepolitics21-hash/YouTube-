"""Hindi narration (ElevenLabs, one request) with word timings; TRAP: Tease, Re-hook, Answer late, Push to next -> audio/narration.mp3 + captions.json"""
import json, base64, subprocess, sys, os
V = 'nPczCjzI2devNBz1zQrb'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../audio/')
# spoken line, [(number of spoken words, caption)]
L = [('सत्रह रन पर, पाँच विकेट!', [(3, '17 run par'), (2, '5 WICKET!')]),                                                                                       # T
     ('और फिर, एक आदमी ने वो किया, जो किसी टीवी कैमरे में नहीं है।', [(2, 'aur phir'), (5, 'ek aadmi ne wo kiya'), (4, 'jo kisi TV camera'), (3, 'mein nahi hai')]),
     ('अठारह जून, उन्नीस सौ तिरासी। भारत बनाम ज़िम्बाब्वे।', [(2, '18 June'), (3, '1983'), (3, 'Bharat vs Zimbabwe')]),
     ('गावस्कर, ज़ीरो। श्रीकांत, ज़ीरो। देखते ही देखते, आधी टीम वापस!', [(2, 'Gavaskar, 0'), (2, 'Srikkanth, 0'), (3, 'dekhte hi dekhte'), (3, 'aadhi team wapas!')]),
     ('तब आया चौबीस साल का कप्तान... कपिल देव।', [(2, 'tab aaya'), (4, '24 saal ka captain...'), (2, 'KAPIL DEV')]),
     ('लेकिन मुसीबत अभी बाकी थी। अठहत्तर पर सात!', [(5, 'lekin musibat abhi baaki thi'), (3, '78 par 7!')]),                                                    # R
     ('अब सब कुछ, अकेले कपिल पर था।', [(3, 'ab sab kuch'), (4, 'akele Kapil par tha')]),
     ('पहले पारी संभाली... फिर शुरू हुआ तूफान!', [(3, 'pehle paari sambhali...'), (4, 'phir shuru hua TOOFAN!')]),
     ('चौका! छक्का! गेंद सीधे भीड़ में!', [(1, 'CHAUKA!'), (1, 'CHHAKKA!'), (4, 'gend seedhe bheed mein!')]),
     ('शतक! वनडे में, किसी भारतीय का पहला शतक।', [(1, 'SHATAK!'), (4, 'ODI mein kisi Bharatiya'), (3, 'ka pehla shatak')]),
     ('पर असली धमाका, अभी बाकी था।', [(3, 'par asli dhamaka'), (3, 'abhi baaki tha')]),                                                                         # R
     ('कपिल ने बल्ला बदला, और मैच भी बदल दिया!', [(4, 'Kapil ne balla badla'), (5, 'aur match bhi badal diya!')]),
     ('किरमानी के साथ, एक सौ छब्बीस रन की साझेदारी।', [(3, 'Kirmani ke saath'), (6, '126 run ki saajhedari')]),
     ('सोलह चौके। छह छक्के। और आखिर में, स्कोर था...', [(2, '16 chauke'), (2, '6 chhakke'), (3, 'aur aakhir mein'), (2, 'score tha...')]),
     ('एक सौ पचहत्तर, नॉट आउट!', [(3, '175'), (2, 'NOT OUT!')]),                                                                                                # A
     ('भारत इकतीस रन से जीता... और एक हफ्ते बाद, वर्ल्ड चैंपियन!', [(5, 'Bharat 31 run se jeeta...'), (4, 'aur ek hafte baad'), (2, 'WORLD CHAMPION!')]),
     ('लेकिन फाइनल में, कपिल का एक कैच... जिसने सब पलट दिया। वो, अगले वीडियो में!', [(3, 'lekin final mein'), (4, 'Kapil ka ek catch...'), (4, 'jisne sab palat diya'), (4, 'wo, agle video mein!')])]   # P
T = ' '.join(x[0] for x in L); C = '/root/work/kapil.raw.json'
if not os.path.exists(C) or '--new' in sys.argv:
    r = subprocess.run(['curl', '-sS', '-m', '110', f'https://api.elevenlabs.io/v1/text-to-speech/{V}/with-timestamps?output_format=mp3_44100_128', '-H', 'xi-api-key: dummy', '-H', 'content-type: application/json', '-d',
                        json.dumps(dict(text=T, model_id='eleven_multilingual_v2', seed=11, voice_settings=dict(stability=.38, similarity_boost=.8, style=.42, speed=1.1)))], capture_output=True, text=True).stdout
    if 'audio_base64' not in r: sys.exit(r[:600])
    open(C, 'w').write(r)
d = json.load(open(C)); a = d['alignment']; s, e = a['character_start_times_seconds'], a['character_end_times_seconds']; assert len(s) == len(T); open(OUT + 'narration.mp3', 'wb').write(base64.b64decode(d['audio_base64']))
i = 0; caps = []
for k, (t, cap) in enumerate(L):
    w = []
    for q in t.split(): w.append((s[i], e[i + len(q) - 1])); i += len(q) + 1
    assert sum(c[0] for c in cap) == len(w), (t, len(w)); q = 0; R = []
    for n, c in cap: R.append([round(w[q][0], 2), round(w[q + n - 1][1], 2), c]); q += n
    caps += R; print(k, ' | '.join(f'{c}@{x}-{y}' for x, y, c in R))
json.dump(caps, open(OUT + 'captions.json', 'w'))
