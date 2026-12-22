"""Mission pages of the AETHER9 site: Earth Return, Spacecraft diagram, Flight Manual.

Pure functions, called by build.py. `H` is the build module (helpers: e, pill, picture, fig, shell).
The flight profile (data/reentry_profile.json) is produced by the game's own re-entry code.
Rows: [time from entry s, altitude km, speed m/s, g, heat W/cm2, range km].
"""
import json
import math


# ---------------------------------------------------------------- illustrations (never presented as game footage)
def illustration(kind):
    head = '<svg viewBox="0 0 1600 900" role="img" aria-label="{}" class="illus"><rect width="1600" height="900" fill="#0e0e0c"/><g stroke="#24221d" stroke-width="1">' + "".join(
        f'<path d="M{x} 0V900"/>' for x in range(0, 1601, 100)) + "".join(f'<path d="M0 {y}H1600"/>' for y in range(0, 901, 100)) + "</g>"
    lab = lambda x, y, t, a="start": f'<text x="{x}" y="{y}" text-anchor="{a}" class="il">{t}</text>'
    moon = lambda x, y, r: f'<circle cx="{x}" cy="{y}" r="{r}" fill="#2b2924" stroke="#cfc8b9" stroke-width="3"/><circle cx="{x - r * .3}" cy="{y - r * .2}" r="{r * .16}" fill="none" stroke="#6f6858" stroke-width="2"/><circle cx="{x + r * .28}" cy="{y + r * .3}" r="{r * .22}" fill="none" stroke="#6f6858" stroke-width="2"/>'
    earth = lambda x, y, r: f'<circle cx="{x}" cy="{y}" r="{r}" fill="#152430" stroke="#b8d4e3" stroke-width="3"/>'
    if kind == "moon":
        return head.format("Diagram of a spacecraft in lunar orbit, with the far side out of radio contact") + moon(800, 450, 210) + \
            '<circle cx="800" cy="450" r="300" fill="none" stroke="#e3a23f" stroke-width="4" stroke-dasharray="14 10"/><path d="M590 450 L120 330 M590 450" stroke="none"/>' \
            '<path d="M1010 330 H1600 V570 H1010 Z" fill="#d24a35" opacity=".13"/><circle cx="588" cy="238" r="12" fill="#e3a23f"/>' + \
            lab(560, 214, "SPACECRAFT", "end") + lab(1300, 458, "NO RADIO CONTACT", "middle") + lab(60, 458, "TO EARTH") + '<path d="M300 450 H440 M300 450 l22 -12 M300 450 l22 12" stroke="#b8d4e3" stroke-width="3" fill="none"/>' + lab(800, 840, "NOT TO SCALE", "middle") + "</svg>"
    if kind == "tei":
        return head.format("Diagram of the trans-Earth injection burn on the far side of the Moon") + moon(1240, 450, 130) + earth(210, 520, 90) + \
            '<circle cx="1240" cy="450" r="190" fill="none" stroke="#6f6858" stroke-width="3" stroke-dasharray="10 10"/><path d="M1430 450 C1430 250 1180 210 900 300 S 420 480 300 505" fill="none" stroke="#e3a23f" stroke-width="5"/>' \
            '<path d="M1430 520 V380" stroke="#d24a35" stroke-width="10"/><circle cx="1430" cy="450" r="13" fill="#e3a23f"/>' + lab(1462, 440, "BURN") + lab(1240, 640, "MOON", "middle") + lab(210, 660, "EARTH", "middle") + lab(840, 270, "TRANS-EARTH COAST", "middle") + lab(800, 840, "NOT TO SCALE", "middle") + "</svg>"
    return head.format("Diagram of the entry corridor: too shallow skips out, too steep exceeds the g limit") + \
        '<path d="M0 760 Q800 560 1600 760 V900 H0 Z" fill="#152430" stroke="#b8d4e3" stroke-width="3"/><path d="M0 620 Q800 420 1600 620" fill="none" stroke="#b8d4e3" stroke-width="2" stroke-dasharray="8 10" opacity=".7"/>' \
        '<path d="M120 90 C500 330 700 480 860 505 S1250 420 1520 230" fill="none" stroke="#f08571" stroke-width="4" stroke-dasharray="16 10"/>' \
        '<path d="M120 90 C480 360 700 560 1130 655" fill="none" stroke="#e3a23f" stroke-width="6"/><path d="M120 90 C330 330 500 520 640 668" fill="none" stroke="#f08571" stroke-width="4" stroke-dasharray="16 10"/>' \
        '<circle cx="300" cy="216" r="12" fill="#e3a23f"/>' + lab(324, 196, "CORRECTION") + lab(1370, 210, "TOO SHALLOW: SKIPS OUT", "middle") + lab(1150, 700, "CORRIDOR") + lab(560, 720, "TOO STEEP: G LIMIT", "end") + lab(1330, 560, "ATMOSPHERE") + "</svg>"


# ---------------------------------------------------------------- flight profile chart
W, HG, PADL, PADR = 1120, 420, 62, 20


def _x(i, n):
    return PADL + (W - PADL - PADR) * i / (n - 1)


def profile_svg(rows):
    n = len(rows)
    alt = lambda a: 20 + (HG - 60) * (1 - math.log10(max(a, .01) / .01) / math.log10(30000 / .01))
    top, h2 = 20, HG - 60
    line = lambda f: " ".join(f"{_x(i, n):.1f},{f(r):.1f}" for i, r in enumerate(rows))
    lin = lambda v, m: top + h2 * (1 - v / m)
    grid = "".join(f'<path d="M{PADL} {alt(v):.1f}H{W - PADR}" class="cg"/><text x="{PADL - 10}" y="{alt(v) + 4:.1f}" text-anchor="end" class="ct">{t}</text>'
                   for v, t in ((10000, "10,000"), (1000, "1,000"), (100, "100"), (10, "10"), (1, "1"), (.1, "0.1")))
    marks = ""
    for t, lb in ((0, "Interface"), (71, "Peak heat"), (547, "Drogues"), (612, "Mains"), (871, "Splash")):
        i = min(range(n), key=lambda k: abs(rows[k][0] - t))
        x = _x(i, n)
        anchor = "end" if lb == "Splash" else "middle"
        marks += f'<path d="M{x:.1f} {top}V{top + h2}" class="cm"/><text x="{x:.1f}" y="{HG - (4 if lb == "Mains" else 20)}" text-anchor="{anchor}" class="ct">{lb}</text>'
    return (f'<svg id="profile" viewBox="0 0 {W} {HG}" role="img" aria-label="Flight profile from 20,000 km to splashdown: altitude on a logarithmic scale, with g load and heat flux" data-l="{PADL}" data-r="{PADR}">'
            f'{grid}{marks}<polyline points="{line(lambda r: lin(r[4], 200))}" class="c-heat"/><polyline points="{line(lambda r: lin(r[3], 8.5))}" class="c-g"/>'
            f'<polyline points="{line(lambda r: alt(r[1]))}" class="c-alt"/><path id="cursor" d="M{_x(n - 1, n):.1f} {top}V{top + h2}" class="cc"/></svg>')


def page_earth_return(H, p, data, media, rows):
    e, up = H.e, "../"
    M = {m["id"]: m for m in media["items"]}
    st = data["stages"]
    rail = "".join(f'<li><a href="#{s["id"]}" data-stage="{s["id"]}"><span class="mono">{i + 1:02d}</span>{e(s["name"])}</a></li>' for i, s in enumerate(st))
    secs = ""
    for i, s in enumerate(st):
        if s["kind"] == "illustration":
            vis = f'<figure class="shot">{illustration(s["media"])}<figcaption>Technical illustration. This stage is not in the game yet.</figcaption></figure>'
        else:
            vis = H.fig(M[s["media"]], up, sizes="(max-width: 900px) 100vw, 55vw")
        figs = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in s["figures"])
        secs += f"""<section class="stage" id="{s['id']}" aria-labelledby="t-{s['id']}">
<div class="stage-vis">{vis}</div>
<div class="stage-txt"><p class="stage-n mono">{i + 1:02d} / {len(st)}</p><h2 id="t-{s['id']}">{e(s['name'])}</h2>{H.pill(s['status'])}
<p>{e(s['text'])}</p><dl class="stage-figs">{figs}</dl><p class="stage-game"><b>In the game</b> {e(s['game'])}</p></div></section>"""
    built = sum(1 for s in st if s["status"] == "Verified")
    r = rows[-1]
    hero = M["er-hero"]
    body = f"""
<section class="hero hero-er" aria-labelledby="er-title">
  {H.picture(hero, up, cls="hero-img", sizes="100vw", lazy=False, eager_high=True)}
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="wrap hero-in"><p class="kicker">Mission · Earth Return</p><h1 id="er-title">The hardest part is coming home.</h1>
  <p class="lead">From lunar orbit to a helicopter over open sea. Seventeen stages, one heat shield, no second try.</p>
  <div class="actions"><a class="btn btn-primary" href="#profile-title">Follow the flight</a><a class="btn" href="{up}manual/#earth-return">How to fly it</a></div>
  <p class="hero-note mono">{e(hero['kind'])} · {e(hero['build'])}</p></div>
</section>
<section class="wrap" aria-labelledby="profile-title">
  <div class="sec-head"><div><p class="kicker">Flight profile</p><h2 id="profile-title">Fourteen minutes from vacuum to water</h2></div></div>
  <p class="lead">Drag the slider to move through the descent. Every number is calculated by the game's own flight code for the automatic entry, not drawn by hand.</p>
  <div class="profile">
    <dl class="readout" aria-live="off"><div><dt>Time from interface</dt><dd id="r-t">{r[0]} s</dd></div><div><dt>Altitude</dt><dd id="r-a">0 m</dd></div><div><dt>Speed</dt><dd id="r-v">{r[2]} m/s</dd></div><div class="k-g"><dt>Load</dt><dd id="r-g">{r[3]} g</dd></div><div class="k-heat"><dt>Heat flux</dt><dd id="r-q">{r[4]} W/cm²</dd></div><div><dt>Stage</dt><dd id="r-s">Splashdown</dd></div></dl>
    <div class="profile-chart">{profile_svg(rows)}</div>
    <label class="sr" for="scrub">Move through the flight</label><input id="scrub" type="range" min="0" max="{len(rows) - 1}" value="{len(rows) - 1}" step="1" aria-valuetext="Splashdown">
    <p class="small muted"><span class="key key-alt"></span>Altitude in km, logarithmic <span class="key key-g"></span>Load, 0 to 8.5 g <span class="key key-heat"></span>Heat flux, 0 to 200 W/cm². The time axis is stretched where more happens.</p>
  </div>
  <script type="application/json" id="profile-data">{json.dumps(rows, separators=(",", ":"))}</script>
</section>
<section class="wrap er-layout" aria-label="Mission stages">
  <nav class="rail" aria-label="Mission stages"><p class="kicker">Mission timeline</p><ol>{rail}</ol></nav>
  <div class="stages">{secs}</div>
</section>
<section class="wrap" aria-labelledby="fail-title">
  <div class="sec-head"><div><p class="kicker">Not every flight ends well</p><h2 id="fail-title">Five ways to lose the capsule</h2></div></div>
  <p class="lead">Nothing in this mission is a cutscene with a fixed ending. The flight code decides, and the panel tells you why.</p>
  <div class="table"><table><thead><tr><th scope="col">What went wrong</th><th scope="col">What the panel says</th><th scope="col">Limit in the simulation</th></tr></thead><tbody>
  <tr><th scope="row">Too much lift, or too shallow</th><td>Skipped out of atmosphere</td><td>Climbs back above 135 km</td></tr>
  <tr><th scope="row">Too steep, or lift pointed down</th><td>G limit exceeded</td><td>Over 12 g for 3 s, or 20 g at once</td></tr>
  <tr><th scope="row">Not turned around in time</th><td>Heat shield not forward</td><td>More than 35° off, hot for 4 s</td></tr>
  <tr><th scope="row">Parachutes opened too early</th><td>Chutes opened too fast</td><td>Drogues above 220 m/s, mains above 95 m/s</td></tr>
  <tr><th scope="row">Parachutes never opened</th><td>Water impact too fast</td><td>Over 15 m/s. Without chutes: 76 m/s</td></tr></tbody></table></div>
</section>
<section class="wrap split" aria-labelledby="dev-title">
  <div><p class="kicker">Development status</p><h2 id="dev-title">{built} of {len(st)} stages are flyable</h2>
  <p>The mission begins on the way home and runs to recovery. The first three stages, from lunar orbit to the coast home, are planned and shown here as technical illustrations.</p>
  <p><a class="link" href="{up}roadmap/#earth-return">Roadmap and evidence →</a></p></div>
  <div class="panel"><p class="kicker">Known placeholders</p><ul class="status-list">
  <li><span class="pill pill-in-progress">Placeholder</span><span>Helicopter and recovery ship are simple models made for this project.</span></li>
  <li><span class="pill pill-in-progress">Placeholder</span><span>The cabin is the lander cockpit. A command module interior is not built.</span></li>
  <li><span class="pill pill-planned">Missing</span><span>Rescue swimmers and the crew hoist.</span></li>
  <li><span class="pill pill-planned">Missing</span><span>Flight with a real controller, and a playtest by anyone but the developer.</span></li></ul>
  <p class="small muted">Service module geometry is adapted from NASA's public 3D resources, without insignia. NASA does not endorse this game.</p></div>
</section>"""
    return H.shell("earth-return/index.html", "Earth Return", "The way home in AETHER9: separation, re-entry plasma, parachutes, splashdown and recovery, with a flight profile calculated by the game.", body, p, og_image="assets/media/er-hero-l.webp", active="earth-return/")


# ---------------------------------------------------------------- spacecraft diagram
PARTS = [
    ("nose", 800, 92, "Parachute compartment", "Two drogue and three main parachutes are packed around the nose. The righting balloons are here too.", "Command module"),
    ("windows", 742, 300, "Windows", "The crew sees little: during entry, the view is back along the glowing wake.", "Command module"),
    ("cabin", 850, 285, "Pressure cabin", "Room for a crew of three behind the instrument panel. In the game this is the cockpit you sit in.", "Command module"),
    ("rcs-cm", 640, 366, "Entry thrusters", "Small jets that turn the capsule around and roll it to steer its lift. They are the only control left after separation.", "Command module"),
    ("shield", 800, 432, "Heat shield", "A blunt spherical dish 3.9 m across with a curve radius of 4.7 m. It chars away and takes the heat with it.", "Command module"),
    ("ring", 960, 478, "Separation plane", "Pyrotechnics cut the joint here, about 2,200 km above Earth.", "Service module"),
    ("quads", 1002, 580, "Thruster quads", "Four groups of four thrusters for turning and small burns during the coast.", "Service module"),
    ("tanks", 800, 640, "Tanks and fuel cells", "Propellant, oxygen, hydrogen and the electricity for the trip home.", "Service module"),
    ("engine", 800, 830, "Main engine", "The engine for the burn that leaves lunar orbit. That burn is planned, not yet in the game.", "Service module"),
]


def page_spacecraft(H, p):
    e, up = H.e, "../"
    svg = """<svg viewBox="440 20 720 900" id="craft" role="img" aria-label="Line diagram of the command module on top of the service module">
<g fill="none" stroke="#cfc8b9" stroke-width="3" stroke-linejoin="round">
<path d="M770 70h60l10 40h-80z" fill="#1b1a17"/><path d="M760 110h80l150 290q6 16-10 20H620q-16-4-10-20z" fill="#151513"/><path d="M614 420q186 58 372 0" fill="#2a1a10" stroke="#c9672e" stroke-width="5"/>
<path d="M712 270l40-8 6 60-52 8zM782 262h36v56h-36zM888 270l-40-8-6 60 52 8z" fill="#152430"/><path d="M690 246h220M660 306l-8 16M650 360h300" stroke="#6f6858" stroke-width="2"/>
<circle cx="640" cy="372" r="9"/><circle cx="960" cy="372" r="9"/>
<path d="M610 480h380v280H610z" fill="#151513"/><path d="M610 520h380M610 720h380M720 520v200M880 520v200" stroke="#6f6858" stroke-width="2"/><rect x="744" y="560" width="112" height="130" rx="50"/>
<path d="M990 560h26v44h-26M1016 566l22-10v52l-22-10M610 560h-26v44h26M584 566l-22-10v52l22-10"/><path d="M750 760h100l12 30h-124z" fill="#1b1a17"/><path d="M738 790h124l58 110H680z" fill="#1b1a17"/></g>
<path d="M590 450h420" stroke="#d24a35" stroke-width="2" stroke-dasharray="10 8"/>"""
    svg += "".join(f'<g class="hot" data-part="{i}"><circle cx="{x}" cy="{y}" r="20"/><text x="{x}" y="{y + 7}" text-anchor="middle">{n + 1}</text></g>' for n, (i, x, y, *_r) in enumerate(PARTS)) + "</svg>"
    lst = "".join(f'<li><button type="button" class="part" data-part="{i}" aria-pressed="false"><span class="mono">{n + 1}</span><span><b>{e(t)}</b><small>{e(g)}</small></span></button><p>{e(d)}</p></li>' for n, (i, x, y, t, d, g) in enumerate(PARTS))
    body = f"""<section class="page-head wrap"><p class="kicker">Spacecraft</p><h1>One part comes home.</h1><p class="lead">The return craft is two machines. The service module does the work of the journey, and the command module survives the end of it. Select a number to see what it does.</p></section>
<section class="wrap craft-layout"><figure class="craft-fig">{svg}<figcaption class="small muted">Simplified technical diagram drawn for this site. Not a game screenshot.</figcaption></figure><ol class="parts">{lst}</ol></section>
<section class="wrap" aria-labelledby="spec-title"><div class="sec-head"><div><p class="kicker">Values used by the flight code</p><h2 id="spec-title">Command module specification</h2></div></div>
<div class="table"><table><tbody>
<tr><th scope="row">Mass at entry</th><td>5,560 kg</td></tr><tr><th scope="row">Base diameter</th><td>3.91 m</td></tr><tr><th scope="row">Reference area</th><td>12.02 m²</td></tr><tr><th scope="row">Heat shield radius of curvature</th><td>4.69 m</td></tr>
<tr><th scope="row">Drag coefficient</th><td>1.29</td></tr><tr><th scope="row">Lift to drag ratio</th><td>0.30</td></tr><tr><th scope="row">Entry speed and angle</th><td>11,030 m/s at -6.5°</td></tr><tr><th scope="row">Main parachutes</th><td>3, reefed for 10 s</td></tr></tbody></table></div>
<p><a class="link" href="{up}earth-return/">See these numbers in flight →</a> &nbsp; <a class="link" href="{up}project/">The lunar lander →</a></p></section>"""
    return H.shell("spacecraft/index.html", "Spacecraft", "Interactive diagram of the AETHER9 return craft: command module, heat shield, parachutes and service module, with the values used by the flight code.", body, p, active="spacecraft/")


# ---------------------------------------------------------------- flight manual
def page_manual(H, p):
    up = "../"
    row = lambda a, b, c: f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>'
    head = '<thead><tr><th scope="col">Action</th><th scope="col">Xbox controller</th><th scope="col">Keyboard and mouse</th></tr></thead>'
    body = f"""<section class="page-head wrap"><p class="kicker">Flight Manual</p><h1>Read this before you light the engine.</h1><p class="lead">Controls and procedures for the current development build. Controller input has been tested with injected signals only, never with a real pad.</p></section>
<section class="wrap prose-grid"><article class="prose manual">
<h2 id="controls">Controls</h2>
<div class="table"><table>{head}<tbody>{row("Look around", "Right stick", "Mouse")}{row("Pitch and roll", "Left stick", "W / S and A / D")}{row("Yaw", "X and B", "Q and E")}{row("Throttle up / down", "RT / LT", "Left Shift / Left Ctrl")}{row("Panel mode (hold)", "LB", "Space")}{row("Press a switch in panel mode", "RT", "Left click")}{row("Silence the Master Alarm", "A", "Click the lamp")}{row("Guidance computer RSET", "D-pad left", "R")}{row("Guidance computer PRO", "D-pad right", "Enter")}{row("Next camera / cockpit", "D-pad up / down", "V / B")}{row("Choose a camera", "—", "F1 cockpit, F2 window, F3 external, F4 free look, F5 cinematic, F7 landing")}{row("Camera zoom", "RB + right stick", "Mouse wheel")}{row("Helmet on / off", "Press left stick", "H")}{row("Skip the opening or a film", "A or B", "Enter, Space or Esc")}{row("Pause", "Menu", "Esc")}</tbody></table></div>
<h2 id="lunar-descent">Lunar Descent</h2>
<p>Starts in orbit at 15 km. Hold the throttle until the horizontal speed is gone, then ride the powered descent. If alarm 1202 sounds, press RSET and keep flying. Touch down at 3 m/s or less, with less than 1.5 m/s of drift.</p>
<h2 id="final-approach">Final Approach</h2>
<p>Starts at 900 m, already descending. It takes about three minutes and is the best way to practise the landing itself.</p>
<h2 id="earth-return">Earth Return</h2>
<p>In <strong>Assisted</strong> mode the capsule flies itself and you can watch from the cabin or from outside. In <strong>Full Simulation</strong> you are the pilot:</p>
<div class="table"><table>{head}<tbody>{row("Separate, open parachutes, try again", "A", "Enter")}{row("Turn the heat shield forward", "Left stick forward", "W")}{row("Roll the lift", "Left stick left / right", "A / D")}{row("Outside view / cabin", "D-pad up / down", "V / B")}</tbody></table></div>
<ul><li>Below 2,500 km, separate the service module.</li><li>Turn the capsule until the unit reads HEAT SHIELD FORWARD. You have until the glow begins.</li><li>During entry, keep the load between 3 and 8 g. Roll to 0 for more lift, toward 180 to stop a climb.</li><li>Open the drogues when the panel asks, near 7.3 km. Open the mains near 3.3 km.</li><li>Keep your hands off after that.</li></ul>
<p>The unit shows TIME X when the flight is running faster than real time.</p>
<h2 id="panel">Reading the panel</h2>
<p>There is no floating interface. The unit under the window has three lines: what is happening, how high and fast you are, and what to do next. Amber means attention. Red means the flight is lost, with the reason.</p>
</article>
<aside class="panel"><p class="kicker">On this page</p><ul class="toc"><li><a href="#controls">Controls</a></li><li><a href="#lunar-descent">Lunar Descent</a></li><li><a href="#final-approach">Final Approach</a></li><li><a href="#earth-return">Earth Return</a></li><li><a href="#panel">Reading the panel</a></li></ul>
<p class="small muted">No public build is available yet. This manual describes the internal build named in the header.</p></aside></section>"""
    return H.shell("manual/index.html", "Flight Manual", "Controls and mission procedures for AETHER9: Lunar Descent, Final Approach and Earth Return.", body, p, active="manual/")
