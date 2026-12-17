# Media sources (not committed: download them yourself)

All media used is free for commercial use. Put the files in these folders next to the scripts:

## `music_pixabay/`: Pixabay Music (Pixabay Content License)
Search pixabay.com/music for these moods and save them under these names:
`uke_funny.mp3` (funny ukulele), `funk_walk.mp3` (playful funk walk), `xmas_swing.mp3` (jolly Christmas swing),
`whistle_song.mp3` (happy whistle), `comedy_bgm.mp3` (energetic comedy, ~123 BPM), `funny_music.mp3` (bouncy
comedy), `uke_circus_funk.mp3` (circus-style ukulele funk), `bouncy_fun.mp3` (bouncy fun).
Unused spares that also fit: `mischief`, `sneaky_quirky`, `funk_happy`, `uke_happy`, `funk_breakbeat`, `quirky_short`.
Rule: a **different, funny, energetic** track for every reel — note which reel used which in `reel_configs.py`.

## `images_unsplash/`: Unsplash (Unsplash License)
| file | Unsplash photo id |
|---|---|
| headphones.jpg | photo-1766338055584-5ffe426a7e57 |
| earphones.jpg | photo-1580236176063-bea7f16aec30 |
| coffee.jpg | photo-1657037721632-4f0b6d07b45a |
| coffee_mug.jpg | photo-1542556398-95fb5b9f9b48 |
| snacks.jpg | photo-1528751014936-863e6e7a319c |
| chocolates.jpg | photo-1769775264026-fbc4e974dea8 |
| writer_desk.jpg | photo-1650735311842-699bd178babd |
| star_lights.jpg | photo-1639244324424-8a0ac6cc6a41 |
| mini_tree.jpg | photo-1641867287269-b9a0d8cf88ba |
| normal_cap.jpg | photo-1638112110884-8aff837033e5 |

Download: `https://images.unsplash.com/<id>?w=1400&q=88&fm=jpg`.
Avoid photos with visible brand logos. For the creator's own product, use a crop of their own footage instead
(e.g. `star_cap.jpg`, `heartpen_real.jpg`: `ffmpeg -ss <t> -i <clip> -frames:v 1 -vf crop=W:H:X:Y out.jpg`).

## AI images (Figma AI, `generate_image` in the Figma connector — uses Figma AI credits)
For use cases the clip can't show. Prompt pattern: *"Product photo: <product, colours, details>, <setting>. Bright
soft daylight, clean aesthetic lifestyle shot, shallow depth of field, square composition, product in the centre,
no text, no logos."* Examples used: `avocado_bag.jpg` (keychain on a tote bag), `avocado_keys.jpg` (keychain on
keys), `heartpen_gift.jpg` (heart pen in a gift box).

## Fonts
Poppins ExtraBold and ExtraBold Italic (Google Fonts, OFL), installed in `~/Library/Fonts`.
Emoji come from macOS's Apple Color Emoji.
