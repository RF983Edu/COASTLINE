# COASTLINE — Dakshin Coast

**A browser-based 3D coastal life simulator.** The project is being built to open and play directly from a website — no desktop game installation or executable required.

## Play in a browser

The browser entry point is `index.html`. It uses Three.js from a public CDN and is designed for static hosting such as GitHub Pages.

To preview locally, serve the repository folder with any simple local web server and open the served address in a modern browser. Opening the HTML file directly may be blocked by browser module-loading rules.

## Current browser prototype

- 3D coastal town inspired by Goa and Kerala, with beach, sea, road, palms and houses
- Third-person playable character with follow camera
- WASD movement, mouse look, sprint and jump
- Roaming town residents
- Four businesses: Seaside Cafe, Coast Mart, Tide Fitness and Shell & Sand
- Nearby interaction with shops and a parked car
- Snack and meal purchases, wallet, energy and strength progression
- Rest action, in-game clock and changing daylight
- Save and restore progress using browser local storage
- Responsive HUD and basic touch movement controls

## Controls

- **W / A / S / D** — Move
- **Mouse** — Look around (click the game to capture the mouse)
- **Shift** — Sprint
- **Space** — Jump
- **E** — Interact with a nearby business or vehicle
- **Esc** — Release mouse
- On touch screens, use the on-screen directional controls

## Prototype status

This is an early browser-playable foundation. The current character, buildings, residents and vehicle are procedural placeholder models. It is not yet a finished realistic open-world game. The next development stages include a richer map, detailed interiors, a full wardrobe, more vehicle systems, expanded NPC interactions, weather, audio, and a gradual avatar body-form simulation as part of the fictional life-sim systems.

The original Godot prototype files remain in the repository as development history; `index.html` is the new browser-game entry point.

## Hosting

Enable GitHub Pages for this repository and select the `main` branch with the `/ (root)` folder as the publishing source. Once Pages finishes publishing, the game will be available at the repository's GitHub Pages address. The game itself still requires an internet connection to load the Three.js module from its CDN.
