"""The Experience page: helmet, cockpit, Moon, Earth, dust, cameras, opening film and film archive."""


def page_experience(H, p, media):
    e, up = H.e, "../"
    M = {m["id"]: m for m in media["items"]}
    pic = lambda i: H.fig(M[i], up, sizes="(max-width: 800px) 100vw, 50vw")

    def part(anchor, kicker, title, text, ids):
        shots = "".join(pic(i) for i in ids)
        return f'<section class="wrap exp" aria-labelledby="{anchor}"><div class="sec-head"><div><p class="kicker">{e(kicker)}</p><h2 id="{anchor}">{e(title)}</h2></div></div><p class="exp-text">{text}</p><div class="exp-grid n{len(ids)}">{shots}</div></section>'

    def film(no, title, text):
        return f'<figure class="shot film"><video controls preload="none" playsinline poster="{up}assets/film/film-{no}.webp" width="1280" height="720"><source src="{up}assets/film/film-{no}.mp4" type="video/mp4"><track kind="captions" src="{up}assets/film/film-{no}.vtt" srclang="en" label="English" default></video><figcaption><b>{e(title)}</b> {e(text)}</figcaption></figure>'

    body = f"""<section class="page-head wrap"><p class="kicker">The Experience</p><h1>Look out through a curved visor.</h1><p class="lead">You never leave the astronaut’s head. The helmet, the cabin and the ground below all answer to the same simulation. Every picture on this page is a capture from the packaged game unless it says otherwise.</p>
<nav class="exp-nav" aria-label="On this page"><a href="#helmet">Helmet</a><a href="#cockpit">Cockpit</a><a href="#moon">Moon</a><a href="#dust">Dust</a><a href="#earth">Earth</a><a href="#cameras">Cameras</a><a href="#opening">Opening film</a><a href="#films">Film archive</a></nav></section>
{part("helmet", "Helmet and visor", "A dome, not a frame.", "The opening is a true oval and the glass is an ellipsoid. Its reflections are the real cabin and the real view outside, photographed by the game from the pilot’s head and bent by the curve of the glass. Take the helmet off and it waits on a fold-down shelf, gold visor and all.", ["helmet-worn", "helmet-shelf"])}
{part("cockpit", "Cockpit", "Every breaker has a name.", "Panels carry lettering in the style of the 1960s, and the live switches say what they really do. The window has an etched scale: each tick is a real angle below the horizon, measured from the pilot’s eye.", ["panel-labels", "window-scale"])}
{part("moon", "The Moon", "Built from lunar orbiter data.", "The globe uses NASA colour and height maps. The landing area is shaped from a Lunar Reconnaissance Orbiter terrain model of the Apollo 15 region; craters and rocks smaller than the data are added by the game.", ["moon-window", "canyon"])}
{part("dust", "Lunar dust", "Thin, fast and close to the ground.", "There is no air to hold dust up. The engine drives it outward in flat sheets at one to three degrees, the angle NASA researchers measured in the Apollo landing films. When the engine stops, it is gone.", ["dust-landing", "landing-shadow"])}
{part("earth", "Earth", "Home, the right way round.", "Continents, oceans, clouds and city lights come from NASA Earth imagery. The sunlit side always faces the Sun of the mission. Earth is drawn larger than its true size in the lunar sky so that it can be read through a small window.", ["earth-window"])}
{part("cameras", "Six cameras", "The cockpit is home.", "Cockpit, window, external, landing, free look and cinematic. A camera only changes the view. It never touches the flight.", ["cam-external", "cam-landing"])}
{part("opening", "The Human Frontier", "Ninety-nine seconds before the menu.", "The opening film goes from 1957 to 1969 in five acts. Half of it is rendered live by the game; the other half uses film clips made with a video generator. The narrator is a synthetic voice. It plays once, can be skipped at any time and is in the menu as Watch Intro.", ["opening-satellite", "opening-moon"])}
<section class="wrap exp" aria-labelledby="films"><div class="sec-head"><div><p class="kicker">Film archive</p><h2 id="films">Nine short films, inside the game.</h2></div></div>
<p class="exp-text">They play between missions and in the archive. <strong>These are not gameplay.</strong> The pictures were generated with Google Gemini and directed by Alpis Bayram; the voice is synthetic and the music was written for the game. The spacecraft in them differs from the one you fly.</p>
<div class="exp-grid n3">{film(1, "First Light.", "Earth before dawn.")}{film(7, "Orbit.", "The lander above the far side.")}{film(8, "Earthrise.", "The film between landing and the way home.")}</div></section>
<section class="wrap"><p><a class="link" href="{up}devlog/">How it was built, in the dev log →</a> &nbsp; <a class="link" href="{up}media/">Full gallery →</a></p></section>"""
    return H.shell("experience/index.html", "The Experience", "The AETHER9 helmet and visor, cockpit, Moon, Earth, landing dust, cameras, opening film and film archive, with captures from the packaged game.", body, p, active="experience/")
