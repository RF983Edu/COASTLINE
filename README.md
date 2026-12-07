# COASTLINE — Dakshin Coast

A third-person coastal life-simulation game prototype for Windows, built with **Godot 4** and maintained on GitHub.

## Current prototype
- Procedurally generated coastal neighbourhood inspired by Goa and Kerala
- Third-person female character placeholder with follow camera
- WASD movement, mouse look, sprint and jump
- Outfit colour changes
- Simple wallet and food system
- Food delivery order action
- Gym / strength progression and energy-rest loop
- Friendly arm-wrestling mini-activity with a small reward
- Friendship progression
- Parked car with a basic drive mode
- In-game clock with a changing daylight cycle
- Four explorable businesses: Seaside Cafe, Coast Mart, Tide Fitness and Shell & Sand boutique
- Six roaming town residents
- Proximity-based E interactions at shops and the parked car
- Daily coastal plan with a ₹250 completion reward
- Local save/load for player stats, outfit, position, time and mission progress
- Home area, beach, sea, road, houses and palm trees

## Run locally
1. Install **Godot 4.3 or newer**: https://godotengine.org/download/
2. Clone or download this repository.
3. Open Godot Project Manager → **Import** → select `project.godot`.
4. Open the project and press **F6** or **F5**.

## Controls
- **W / A / S / D** — Move / drive
- **Mouse** — Camera look
- **Shift** — Sprint
- **Space** — Jump
- **E** — Interact with a nearby business or enter / exit the car
- **Escape** — Release mouse; click the game to capture it again

## Important prototype notes
This is an early playable foundation using procedural placeholder geometry, not final realistic character or vehicle art. Businesses and residents are currently simple procedural prototypes; shop interiors, NPC conversations and full vehicle physics are still planned. The character's daily-life simulation is planned to include gradual body-condition changes influenced by eating patterns, alongside energy, stamina and strength systems. Social progression currently represents friendship; romance simulation is not part of this teen-friendly project.

## Roadmap
- Replace placeholder character with a rigged, animated 3D character
- Full wardrobe with clothing models and saved outfit slots
- Expand the town into a larger explorable coastal district
- Proper vehicle physics, multiple vehicles and traffic
- Detailed restaurant interiors, menus, food delivery locations and home deliveries
- House interiors, furniture and daily routines
- NPC schedules, conversations and friendship quests
- Railway station, tracks, crossings and moving trains
- Save/load, settings, audio and weather
- Windows export and performance optimisation

## Project structure
```
COASTLINE/
├── project.godot
├── README.md
├── scenes/
│   └── main.tscn
└── scripts/
    └── main.gd
```
