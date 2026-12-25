"""frames + original Hindi narration + captions -> final mp4.   python finish.py <source.mp4> <out.mp4>"""
import subprocess, sys, os
from shots_table import SHOTS
SRC, OUT = sys.argv[1:3]
F = '/root/work/frames'
# (start, end, text): timed to the narration's word timings
CAP = [(.28, .94, 'teen World Cup'), (.94, 1.56, 'jeetne wala'), (1.56, 2.16, 'duniya ka'), (2.16, 2.72, 'iklauta'), (2.72, 3.45, 'khiladi'), (3.52, 4.14, 'football ka'), (4.14, 4.85, 'raja'), (4.9, 5.42, 'Pelé'),
       (5.66, 6.48, '23 October'), (6.48, 7.6, '1940 ko'), (7.64, 8.22, 'Brazil ke'), (8.22, 9.0, 'Três Corações'), (9.0, 9.9, 'mein janme'), (10.34, 10.8, 'ghar mein sab'), (10.8, 11.8, 'Dico bulate the'),
       (12.14, 12.78, 'pita khud'), (12.78, 13.8, 'footballer the'), (13.94, 14.42, 'bete ne'), (14.42, 15.42, 'bachpan se hi'), (15.42, 15.9, 'gend ko'), (15.9, 16.5, 'apna dost'), (16.5, 17.2, 'bana liya'),
       (17.56, 18.22, '16 saal'), (18.22, 18.74, 'ki umar mein'), (18.74, 19.56, 'Brazil ke liye'), (19.56, 20.5, 'pehla match'), (20.66, 21.36, 'aur pehle hi'), (21.36, 21.92, 'match mein'), (21.92, 22.55, 'gol!'),
       (22.68, 23.86, '1958 ka'), (23.86, 24.75, 'World Cup'), (24.8, 25.6, 'Sweden'), (25.78, 26.74, 'sirf 17 saal'), (26.74, 27.45, 'ki umar'), (27.5, 28.2, 'aur Brazil'), (28.2, 29.0, 'champion!'),
       (29.22, 30.28, '1962 mein'), (30.28, 30.96, 'Chile'), (30.96, 32.2, 'aur 1970 mein'), (32.2, 33.05, 'Mexico'), (33.2, 34.02, 'teesra World Cup'), (34.02, 35.0, 'bhi apne naam'),
       (35.36, 36.18, 'Brazil ke liye'), (36.18, 37.1, '92 match mein'), (37.1, 38.3, '77 gol'), (38.72, 39.7, 'Pelé'), (39.96, 40.98, 'jisne football ko'), (40.98, 41.56, 'duniya ka'), (41.56, 42.5, 'sabse khoobsurat'), (42.5, 43.4, 'khel bana diya')]
ts = lambda t: f'{int(t // 3600)}:{int(t // 60) % 60:02d}:{t % 60:05.2f}'
ass = '/root/work/cap.ass'
with open(ass, 'w') as h:
    h.write('[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n'
            'Style: C,Open Sans ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,2,5,60,60,0,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n')
    # the 1962/1970 captions sit higher, clear of the gold year signs
    for a, b, t in CAP: h.write(f'Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{{\\pos(540,{1265 if 29.1 < a < 33.1 else 1480})\\fscx82\\fscy82\\t(0,70,\\fscx104\\fscy104)\\t(70,120,\\fscx100\\fscy100)}}{t}\n')
n = 0; lst = '/root/work/list.txt'
with open(lst, 'w') as h:
    for s, (a, b) in SHOTS.items():
        for f in range(1, b - a + 1):
            p = f'{F}/{s}/{f:04d}.png'; assert os.path.getsize(p) > 1000, p; h.write(f"file '{p}'\nduration {1 / 24:.8f}\n"); n += 1
print('frames', n)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '24', '-f', 'concat', '-safe', '0', '-i', lst, '-i', SRC, '-map', '0:v', '-map', '1:a', '-vf',
                f'fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,ass={ass}:fontsdir=/root/.fonts,format=yuv420p', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-c:a', 'copy', '-t', f'{n / 24:.4f}', '-movflags', '+faststart', OUT], check=True)
