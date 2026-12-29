# Before uploading: itch.io, CrazyGames, Poki

`python tools/build.py` makes `dist/nh48-itch.zip`, `dist/nh48-crazygames.zip` and `dist/nh48-poki.zip` (1.3 MB each).

## Checked in this version (Chrome, no graphics card)

- [x] First picture with ground, sky and a car you can drive: under 0.2 s
- [x] The game starts without a menu; a first bike taxi job is given after 2.5 s
- [x] Bike taxi, food delivery and cab jobs can be finished and are paid
- [x] Esc pauses and goes on again, and tells the portal
- [x] CrazyGames build: SDK v3 loading, gameplay and midgame ad calls; no own full screen button
- [x] Poki build: SDK loading, gameplay and commercialBreak calls; no other servers are asked
- [x] An ad can only come after a finished job, at most every 3 minutes, with the sound off. No rewarded ads
- [x] Touch buttons on a phone
- [x] Shop, company and place names are made up (city, signs, maps, tickets, the statue circle)
- [ ] GSRTC (buses, bus station) and HP (petrol pumps) are still real names. CrazyGames asks for original names: decide before sending

The SDK calls were tested with a stand-in, because the real ones only answer on the portals.

## To do by hand

- [ ] Try each zip in the portal's own test page (CrazyGames QA tool, Poki Inspector)
- [ ] A real phone and a laptop without a graphics card
- [ ] Cover pictures and a short text for each site
