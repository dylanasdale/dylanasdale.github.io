# Asdale Dynamics: Design Brief

**Status: FROZEN.** This is the site's design as of 10 December 2026 (frozen at commit `c0ccb78`, git tag `design-v1`).
The design does not change unless Dylan Asdale asks for a specific change. A content overhaul, a new page or a
"refresh" is **not** permission to restyle anything. New pages must reuse this design as it is.

Paste this brief into any AI tool or give it to any developer who touches the site.

---

## 1. The idea in one line

A near-black night sky alive with hot pink and violet light, where everything responds to the visitor's hand.
The pointer bends the background, scatters particles, tilts cards, pulls a string, blows sparks about and lights up
hidden code. It should feel like editorial luxury (a heavy serif display face) wired into a living machine.

Taste rules (from Dylan): fast, dark and pointer-reactive, with a burning or glowing signature. Never hokey,
cartoonish or theatrical. Motion must feel precise, never bouncy.

## 2. Identity

### Colour (CSS custom properties, `assets/home.css` and `assets/site.css`)
| Token | Value | Use |
|---|---|---|
| `--ink-0` | `#07060a` | the night: page background |
| `--glass` | `rgb(16 11 16 / .62)` (.72 on inner pages) | frosted panels, with `backdrop-filter: blur(14–18px)` |
| `--line` | `rgb(255 255 255 / .09)` | hairline borders |
| `--text` / `--text-2` / `--text-3` | `#f7eff4` / `#cfbfc9` / `#b8a5b0` | warm pink-tinted whites |
| `--pink` | `#ff3fa4` | THE brand colour: glow, buttons, logo, focus ring |
| `--pink-hot` | `#ff2e88` | hotter accent |
| `--pink-soft` | `#ff8cc6` | eyebrows, outlined numerals, soft light |
| `--pink-ink` | `#12030b` | text on pink |
| `--violet` | `#b06bff` | the second light: gradients, second card accent |
| `--gold` | `#ffd166` | rare highlight (inner pages only) |

Particle and spark palette everywhere: `#ff3fa4`, `#ff8cc6`, `#b06bff`, `#ffffff` (sparks add `#ffd3ea`).
Glow is always pink: `drop-shadow(0 0 8–22px var(--pink))` or `box-shadow: 0 0 40–90px rgb(255 63 164 / .45–.9)`.

### Type
- **Display:** *Bluu Next* Bold and Bold Italic (self-hosted, `assets/fonts/`, SIL OFL). Fallbacks: Didot, Bodoni 72, Georgia.
  Huge, tight and slightly negative-tracked: h1 `clamp(46px, 8.4vw, 136px)/.9`, h2 `clamp(44px, 7vw, 108px)/.95`.
  Italic `<em>` words are pink, and in the hero they carry a moving white sheen.
- **Body:** *Hanken Grotesk* 400/500/600 (Google Fonts). 17px/1.6. Labels are 11–13px, uppercase, letter-spaced .16–.24em.
- Outlined numerals and wordmarks: transparent fill with a 1px pink `-webkit-text-stroke`.

### The logo (company mark)
An **A** with a four-point star where its crossbar would be, filled `#ff3fa4` with a pink drop-shadow glow.
It appears inline as SVG in the nav (`viewBox="-36.5 -52.5 800 800"`; A path `M439 0H722L647 67L377 695H330L76 79L5 0H240L151 78L335 539L531 69Z`, mirrored, plus the star path).
On hover it **spins 360° and grows to 1.25×** over .8s. The same mark pulses in the page loader and is the first shape the homepage particles form.
The star `M12 1.5c.7 5.6 4.9 9.8 10.5 10.5…` is the house glyph: dividers, sparks and markers all use it.

### Shape and space
- Pill shapes for the nav, buttons and tags (`border-radius: 999px`); 20–28px radius for cards.
- A max width of 1320px, a 28px gutter and generous section padding `clamp(70px, 9vw, 130px)`.
- A film-grain overlay at 11% opacity, jittering in 6 steps per 1.2s.
- Easing everywhere: `--ease: cubic-bezier(.2, .8, .2, 1)`.

## 3. The layers (back to front)
1. `#gl`: **WebGL background.** A fragment shader of domain-warped fractal noise (5-octave fbm, warped twice) mixing
   ink, violet and pink. It **bends toward the pointer**, glows pink under it, sends a shock ring out on click,
   darkens as you scroll and adds a soft vignette and dither. Inner pages use the same shader, dimmed for reading (`fx.js`).
2. `#fx`: **particle sculpture** (homepage). 3,400 particles (1,500 on phones) sampled from offscreen drawings morph between shapes:
   the company mark, Sidequest's quest path, Orrery's orbits, voice-wave bars and Toskr's network. The pointer scatters them,
   a click bursts them, and hovering a project card summons that card's shape. A caption floats with the shape.
3. Film grain.
4. The page itself, with a 3px violet-to-pink-to-white scroll **progress bar** along the top edge.
5. A **custom cursor** (fine pointers only): a white 8px dot (difference blend) and a 44px pink ring that grows to 92px over links and cards and shrinks on press.
6. The **loader**: the logo pulsing on black, then a circle wipe that opens onto the page.

## 4. Signature moments (do not lose any of these)
- **Hero headline:** letters rise one by one (rotate 12°, from 115% below). Afterwards each letter shies away from the pointer (`drawLetters`).
- **Magnetic buttons:** buttons drift toward the pointer, and a pink circle blooms from the exact entry point (`--bx/--by`). The primary button inverts to white.
- **Floating glass nav:** a frosted pill that hides on scroll down and returns on scroll up. Links fill with pink from below on hover.
- **Collapsing menu** (`nav.js`): a Menu button drops a panel, and a swarm of 560 particles follows the pointer and underlines the hovered link. With the pointer away it drifts in a slow figure of eight.
- **Marquees:** two rows of giant display type (alternating solid and pink-outlined italic) that speed up and **skew with scroll velocity**.
- **Tilt cards:** 3D tilt toward the pointer, a pink-to-violet border light and an inner glow that follow the cursor, and outlined numerals that fill on hover.
  Each project card has its own accent colour (pink, violet, soft pink) and a small animated SVG picture: Toskr's network with travelling packets and a large floating Toskr logo, Sidequest's traveller lighting waypoints and a waving flag, and Orrery's planets on tilted orbits.
- **Lit words:** the company statement starts dim (16% white) and lights up word by word as you scroll. Key words glow pink.
- **Dividers between sections** (`dividers.js`):
  - *string*: a glowing string you can pluck. It vibrates while the voice clip plays.
  - *fuse*: a line that burns left to right as you scroll. The pointer blows its star-shaped sparks about.
  - *rain*: a band of fast code rain (`01<>/{}[]=+*#✦RN`) that speeds up under the pointer.
- **Voice player:** a round pink play button inside a reactive canvas.
- **Contact orb:** a large pink magnetic circle. The footer has a giant outlined **wordmark** whose letters react as it scrolls into view.
- **About page founder portrait** (`portrait.css`, `portrait.js`): a 4:5 card with pink viewfinder corners and a glowing edge. Behind it is hidden code that only appears like a **torch** under the pointer, scrambling in pink and white.
- **The burning signature:** Dylan's signature is **written on in light**. A point of light traces it left to right in 2.4s, ink appears exactly where the light passes and sparks fly off the tip. It re-traces every 7s, sparks lift off the strokes, the pointer stirs them like wind and a click bursts the ink.

## 5. Accessibility and performance rules (part of the design)
- `prefers-reduced-motion`: every animation stops and the page shows a finished, still picture. Dividers fall back to a plain gradient line.
- Pages render fully without JavaScript (`.js` class gates hidden-before-reveal states).
- Custom cursor only on `(hover: hover) and (pointer: fine)`. Touch devices keep the normal cursor.
- Pink 2px focus ring on `:focus-visible`, a skip link, and ARIA labels on split text.
- One `requestAnimationFrame` loop per script, which only draws what is on screen. Particle counts are lower on phones, and the WebGL resolution is capped at 1.25× DPR.
- Each script has a test hook to run N frames at once, so effects can be checked where animation is throttled.

## 6. File map
| File | What it holds |
|---|---|
| `index.html` | homepage markup: loader, cursor, nav, hero, marquees, project cards, dividers, voice, company, contact, footer |
| `assets/home.css` / `assets/home.js` | homepage styles; WebGL, particles, cursor, letters, magnets, tilt, marquee, lit words, voice |
| `assets/dividers.js` | the string, fuse and rain dividers |
| `assets/site.css` | inner-page base styles and tokens |
| `assets/fx.css` / `assets/fx.js` | inner-page motion layer (same shader dimmed, cursor, floating nav, letters, reveals, tilt, wordmark) |
| `assets/nav.css` / `assets/nav.js` | collapsing menu with particle swarm |
| `assets/portrait.css` / `assets/portrait.js` | About portrait frame, torch code and the light-written signature |
| `assets/fonts/` | Bluu Next (OFL) |
| `assets/img/dylan-asdale-signature.webp`, `toskr-mark.svg`, `og-image.jpg` | design images |

## 7. How it was written
- **Hand-written, no framework, no build step.** Plain HTML, CSS and vanilla JavaScript ES modules, served statically by GitHub Pages.
  Nothing is generated by a site builder. Every effect is a few hundred lines of readable, commented code.
- **Written by Claude (Anthropic's Claude Code), directed by Dylan Asdale** in conversation, one effect at a time:
  Dylan described the feeling he wanted and reacted to screenshots ("faster", "darker", "less hokey"), and each pass was previewed locally before going live.
- **Techniques:**
  - The background is a single full-screen triangle running a GLSL fragment shader (value noise, fbm, double domain warp) with uniforms for time, pointer, scroll and click.
  - The particle shapes are drawn once onto a hidden 400×400 canvas, and the lit pixels become target points. Particles spring toward their targets, with velocity and damping, and the pointer pushes them away.
  - Split text is built by walking text nodes into per-letter or per-word spans with an `--i` index that staggers CSS delays.
  - Pointer-following light uses CSS custom properties (`--mx`, `--my`, `--rx`, `--ry`) set from JavaScript and read by radial gradients and transforms.
  - The signature reads the signature image once into a per-column ink-height map, then reveals the ink behind a moving light and emits sparks from ink points.
  - Cache-busting `?v=N` query strings on CSS and JS, and new image filenames, make returning visitors get fresh files.
- **Timeline (git):**
  - 2026-10-18: launch as a simple book hub.
  - 2026-11-08: branded as Asdale Dynamics, LLC.
  - **2026-11-11: `fe9fbee` "Rebuild the homepage with animated, pointer-reactive design"**, the birth of this design.
  - 2026-11-11: `0e940f5` restyled the inner pages and added the collapsing menu and founder portrait.
  - 2026-11-14: `00cc222` added the interactive dividers and the new company logo. `b155166` hid the portrait code until hover.
  - 2026-11-17: `1f5c857` gave each project card its own animated picture and accent colour.
  - 2026-12-04: `1828efb` Toskr, Sidequest and Orrery cards. `e60ae68` added the large Toskr logo.
  - 2026-12-07: `c0ccb78` new founder photo. **Design frozen here.**

## 8. Where copies are kept
1. **Git tag `design-v1`** in the repo `dylanasdale/dylanasdale.github.io` (local and on GitHub).
2. **This brief** at `design/DESIGN-BRIEF.md` in the repo, plus a PDF copy `design/DESIGN-BRIEF.pdf` styled in the design itself.
3. **Archive outside the repo** at `C:\Users\Dylan\Documents\Claude\design-archive\asdale-design-v1\`:
   `asdale-design-v1.zip` (the design files), `site-snapshot\` (the whole site at the freeze, unzipped), and this brief as `.md` and `.pdf`.
4. **Rules:** the site's `CLAUDE.md` and the projects-home `CLAUDE.md` both say the design is frozen.

### To restore the design exactly
```
git checkout design-v1 -- index.html 404.html about/ assets/ brand/
```
Or unzip `asdale-design-v1.zip` over the site folder.
