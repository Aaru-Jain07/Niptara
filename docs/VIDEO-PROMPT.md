# Landing clip: prompt and shot list

The landing scrubs through a 3D town as you scroll. Today it uses 60 frames path-traced in Blender Cycles (`tools/town_scene.py`). For a fully photoreal look, generate one continuous clip in an AI video tool (Veo, Kling, Runway, Higgsfield) and drop it in `public/video/`. The page picks it up by itself.

## Prompt (16:9, then 9:16 for phones)

> One continuous cinematic drone shot, no cuts, over an Indian MIDC industrial street in Bhiwandi, Maharashtra. Start high and wide at 9 a.m. soft morning light: a small CNC job shop with a sawtooth tin roof, faded cream plaster walls, a blue band at the base and a navy sign board, workers in cotton shirts and a woman in a sari loading cardboard cartons into a white Tata goods truck. The camera glides down to street level and follows the truck along a wet asphalt road with puddle reflections, auto-rickshaws, parked scooters, concrete electric poles with sagging wires, neem trees. It rises along a tall blue-glass corporate tower, then turns to a roadside calendar board, then drifts to an old stone government building with columns and a saffron flag. It ends back at the workshop at golden hour, street lamps and signs switching on, warm haze in the air. Steady constant camera speed, no shake, no sudden turns, hold still 1 second at the start and end. Photoreal, natural colour, real people with natural faces and clothes, 35 mm lens, shallow depth of field on close shots, volumetric light, 4K, 16 to 20 seconds.

Negative: no text overlays, no logos of real companies, no cartoon or CGI look, no fisheye, no fast cuts.

## Shot list (matches the six steps on the page)

| Time | Shot | Step on the page |
|---|---|---|
| 0–2 s | High wide view of the street, morning | Who are you? |
| 2–5 s | Down to the workshop, cartons loaded into the truck | Day 0: when does the clock start? |
| 5–8 s | Follow the truck along the wet road | Day 45: is 90 days allowed? |
| 8–11 s | Rise along the glass tower | Day 46: how much is owed? |
| 11–14 s | Turn to the roadside board, people walking past | Day 60: what do you send? |
| 14–17 s | Drift to the stone council building | Day 76: where do you file? |
| 17–20 s | Back at the workshop, golden hour, lights on | Day 91: what does the buyer pay? |

## Prepare the clip

```bash
ffmpeg -i in.mp4 -vf "scale=1920:-2,fps=30" -c:v libx264 -preset veryfast -crf 24 -g 1 -keyint_min 1 -pix_fmt yuv420p -an -movflags +faststart public/video/town-wide.mp4
ffmpeg -i in-tall.mp4 -vf "scale=720:-2,fps=24" -c:v libx264 -preset veryfast -crf 26 -g 1 -pix_fmt yuv420p -an -movflags +faststart public/video/town-tall.mp4
```

Every frame is a keyframe, so scrolling never stutters. Keep each file under about 20 MB.
