# Aether9 Game Dev Agent Rules

## THIS IS AN OPEN WORLD GAME (owner, 2026-12-28 21:13: "Bu oyun Open World bir oyun, artık bunu kafana yaz")
Every decision is measured against this first. A mission never holds the player: he can walk away at any moment, take another vehicle, swim, sleep; the job waits where he left it and nothing punishes him. No invisible walls, no forced teleports, no locked movement outside a seat he took himself, no blocked doors (`Tools/a9_yuru_sina.py`). The world goes on without him. Test every job by leaving it in the middle.

## Hardware & Rendering Constraints
- Target GPU: AMD RX 560X (4 GB VRAM). Keep VRAM low (~450 MB baseline) and FPS in 47–60 FPS band.
- Keep Lumen and Nanite disabled unless explicitly instructed otherwise.
- Always use real scene coordinates and metric (cm) measurements; never guess dimensions.

## Material & Light
- New rooms, vehicles and props follow `Documentation/MATERIAL_AND_LIGHT_GUIDE.md` (owner's decision, 2026-12-23): baked bounce light in closed rooms, one shared material table for look and sound, touchable small props, wear with a cause.

## Touch and feel (owner's decision, 2026-12-24: "word for word")
Learned from Half-Life: Alyx as a way of thinking. No Valve files, models, sounds or code. Each room must pass all five; status per room in `Documentation/DOKUNUS_KURALLARI.md`.
1. Everything can be touched: loose props can be held, swung and thrown, fall by their own mass and the gravity of the place; liquids slosh by the real formula.
2. Every material has its own sound: metal, glass, plastic, cloth and paper hit differently.
3. Light is computed beforehand (baked), not by heavy real-time systems.
4. Small but full rooms: every corner tells something about who lives there.
5. Smoothness first: when frames drop, the game lowers its own resolution.

## Realism (owner's non-negotiable rule, 2026-12-23)
- Evidence first: NASA, ESA, JAXA or published engineering. No fake NASA, no magic physics, no decorative engineering, no complexity for show.
- Never change physics for difficulty. Easy gives assistance and automation, Normal gives decisions, Hardcore gives detailed procedures. Outcomes stay credible in all three.
- Failures have a cause, a sign and a solution. Random failures never replace engineering simulation.
- Every major system has an entry in `Documentation/REALISM_REGISTER.md`: reference, model, simplifications, limits, tests. Unknown is called unknown, speculative is labelled, impossible is not built as real.
- Radiation: absorbed dose (mGy), dose equivalent (mSv), organ dose of storms (mGy-Eq) and effective dose are different quantities. Never add or swap them.

## Menu
- The main menu has at most four headings (owner's decision, 2026-12-23): Play Game, Archive, Options, Exit Program. New sections go inside Play Game or Archive.

## Workflow & Safety
- Always inspect existing files/scene state before editing.
- Work in a dedicated git branch for non-trivial changes; never overwrite working systems silently.
- After visual or geometry changes, capture screenshots from cockpit views and run `a9.Bench` / `Olcum.bat` on packaged builds before declaring success.
- Do not perform final public/release actions without explicit user approval.

## Reference (current state, 2026-12-05, branch feat/aether9-complete-loop)
- Real cockpit measurements: `cockpit_real_measurements.json` (read in PIE by `Tools/a9_olcum_gercek.py`).
- Cockpit shell v2: `Tools/blender/build_cockpit.py` -> `Kaynak_Varliklar/Blender/SM_A9_LM_Cockpit.fbx`, imported by `Tools/a9_adim15_gercek_kokpit.py` (via `Tools/a9_adim17_tam_dongu.py`). 33,904 triangles, 0 occluded rays (2,755 eye/window rays, 5 eye positions).
- Materials: `Tools/a9_adim18_firca_mat.py` (brushed matte aluminium, roughness 0.65–0.85; never the metal_plate diamond texture).
- Story loop: `Source/Aether9/.../Mission/A9StoryLoopSubsystem` (a9.Hikaye 0|1|yeniden|geridonus, -A9Hikaye=0). Test: `Tools/a9_hikaye_test.py`.
- Audio: `Kaynak_Varliklar/08_Ses/*.wav` -> `/Game/_Project/Audio/A9` (always cooked via DefaultGame.ini).
- Windows/RX 560X profile: `Config/DefaultDeviceProfiles.ini` [Windows DeviceProfile] (r.ScreenPercentage=67, DF shadows/AO off, VSync off + 60 cap) and `Config/DefaultGameUserSettings.ini` (sg High, Shadow/PP Medium).
- Baseline (packaged, 1920x1080 HDPI, story loop running): avg 49.8 FPS, 1% low 45.6, GPU 17.9 ms, ~402 MB committed RHI memory, RAM ~963 MB.
- Measurement: `Olcum.bat` -> `OlcumSonuc.txt`; sweeps: `Olcum_Tarama*.bat`. Launch .bat files from the editor with `py Tools/a9_bat.py <file>.bat`.
- Git commits from the editor: `py Tools/a9_git_commit.py "message"`.

## Skills (account Skills, `anthropic-skills:` prefix; added 2026-12-07)
Load the matching Skill before the work; the main Skill always applies, the others add one workflow each. Do not copy Skill contents here.
**Applies every Aether9 session (autonomous selection):** load `aether9-unreal-oyun` first, read CLAUDE.md + DURUM.md, then choose and combine the needed Skills yourself using its section 0 table. Never ask the user which Skill to use; report honestly if a needed Skill is missing. Approval rules, protected files, backups and one-batch-per-session still apply.
- `aether9-unreal-oyun` – main project rules: locked decisions, art direction, controls, VRAM profile, editor/PIE/package/git method, known pitfalls. Use for every Aether9 task.
- `a9-guvenli-degisiklik` – before any change: backups + sha256 hashes, changed-file list, onceki.json/geri.py, rollback order (never `git reset --hard`), restore verification.
- `a9-unreal-python-sorun` – when writing or debugging editor Python scripts: slate tick-callback PIE flow, ObjectIterator for the PIE world, MaterialEditingLibrary limits, known errors.
- `a9-paket-performans` – only when packaging is explicitly requested: Paketle/Olcum_vN.bat, 3 benchmark scenarios, parse OlcumSonuc, regression thresholds vs previous demo.
- `a9-paket-gorsel-dogrulama` – after a packaged build, only when explicitly requested: 6 fixed camera poses, screenshot metrics (exposure, DSKY/Moon sharpness, Moon flicker), compare with previous version, DEFECT vs PREFERENCE report.
Typical chain: guvenli-degisiklik (backup) -> change (+ unreal-python-sorun) -> PIE check -> paket-performans -> paket-gorsel-dogrulama -> commit + DURUM.md.
Note: the Reference section above is from 2026-12-05; current values (r.ScreenPercentage, latest demo, measurements) are in DURUM.md.

## Development log (website/)
After committing game work: run `python3 website/tools/audit_commits.py --write`, review the new
records in `website/data/commit_ledger.json` (summary, area, verification, limits — never claim a
test that did not happen; physical hardware only with written evidence), write one dev log update
per group, then push. CI rebuilds, deploys and verifies https://fenerhotspur.github.io/aether9/.

## SILO-4 (owner's decision, 2026-12-26)
"Bu Silo 4 bizim meydan okuma alanımız, orası mükemmel olmalı her anlamda, oyuncu oradan ayrılmak istememeli." SILO-4 is the showpiece of the Earth base: light, surfaces, sound, things to touch and a story worth staying for. Compare every change with the pictures taken in game before it.

## Visual and interaction standard (owner's decision, 2026-12-26 15:27, mandatory for the whole game)
Benchmark: Half-Life: Alyx, as a level of craft. Status per place in `Documentation/GORSEL_DENETIM.md` (geçti / kaldı / denenmedi, judged only on a frame taken in the game).
1. Material identity: metal, glass, plastic, concrete, fabric and wood look and behave distinctly.
2. Environmental storytelling: architecture, objects, wear, damage and clutter tell who lives there.
3. Lighting discipline: deliberate light, realistic shadow and reflection, depth, meaning.
4. Visual consistency: one art direction (`Documentation/PORCHLIGHT.md`) in every place and asset.
5. Interaction realism: weight, movement, collision, sound and purpose. Nothing is disposable decoration.
No placeholder look, no asset-store look, quality over quantity.
6. Baked lighting everywhere (owner, 2026-12-26 15:30: "olmazsa olmaz", "mükemmel olmalı her yerde"): bounce light and contact shadow are computed beforehand and baked into every place, inside and outside. A place without a bake is not finished. Inventory: `Documentation/GORSEL_DENETIM.md`.

## ELDEN ELE (owner's decision, 2026-12-26 18:46)
"Tamam bu mekanikleri ve gameplay istiyorum, oyunun temeli bu mekanik üzerine kur." In a mission the player also plays the other people of that mission; the point of view changes when responsibility passes over the radio, and what one person did sets up the next one's work. Rules: `Documentation/ELDEN_ELE.md`. First slice: sea recovery (capsule, Huey pilot, swimmer, hoist operator). Existing missions keep working; they are extended, not replaced. The Huey (`A9HeliSim.h`) is the only aircraft the player flies.

## Usability (owner's decision, 2026-12-26 19:52)
"Easy to learn, effortless to use, incredibly deep to master." "Never sacrifice realism for simplicity; simplify the experience, not the simulation." Full text: `Documentation/gorev_kullanim_2026-12-26.txt`; audit and status: `Documentation/KULLANIM_DENETIMI.md`. The same action uses the same key in every place, on keyboard and gamepad. Approved menus keep their look.

## Every object has a mechanic (owner's decision, 2026-12-26 20:47)
"Sana verdiğim neredeyse her eşyanın bir mekaniği olsun, Apple kolaylığı seviyesinde." Nearly every object he supplies must do its real job: one object, one key (E / X), one clear result that can be seen, heard and felt; the depth comes from the simulation underneath, never from extra buttons. An object without a mechanic is not finished. List and status: `Documentation/ESYA_MEKANIKLERI.md`.

## Free roam (owner's decision, 2026-12-27 01:27)
"Ben görevi kendim seçmek istiyorum ... Tamamen özgür dolaşmak istiyorum şehirde." No mission starts by itself; the player picks it on the white map (M / D-pad down). Rules: `Documentation/SERBEST_DOLASMA.md`. Gameplay tests run at the default level (`a9.Kolay 2`) with real key input (`a9.Pad`).

## NEW EARTH BASE MAP (owner's approval, 2026-12-27 14:06 and 14:09)
"APPROVED — BEGIN THE NEW EARTH BASE MAP." A 2 × 2 km World Partition prototype with real terrain and real collision: home, town, Earth Base, launch ramp. Rules: `Documentation/YENI_HARITA.md`.
**Most important rule:** do not expand to 4 × 4 km until he has played the 2 × 2 km prototype himself and approved it.
**Size is now 3 × 3 km (owner, 2026-12-28 04:00: "3x3 km yapalım").** The map grows around what is already there: home, diner, roads and town keep their coordinates. Real elevation data for the new ground, new files only (`arazi_3km.r16`), the 2 × 2 km version stays until the new one is tested; graphics memory measured before and after. 4 × 4 km is still not approved.
Real doors and walkable interiors, no teleports or black-screen room changes. The old map is preserved and frozen, never deleted. No large-scale asset migration before the asset inventory and the backup are complete.
One building at a time, no exceptions: the next building starts only after the current one is finished, tested in the packaged game and approved by him (2026-12-27 14:16). No random scattering: every tree, lamp, car and prop comes from the written plan with a reason.
**Official 12-stage order (2026-12-27 14:24): `Documentation/ASAMALAR.md`. Follow exactly; never invent, skip, reorder or combine stages.** Existing UE Store/Fab assets first; no AI-made replacement assets, no downloads or purchases without his approval.
**Moon and Mars maps, assets, code and settings are read-only, protected worlds (2026-12-27 14:25).** Florida tools write only under `/Game/Florida`; anything that could affect Moon or Mars needs his explicit approval first. Every Florida build compares sha256 of all other Content files before and after.

## Full autonomy for the new Earth Base (owner's decision, 2026-12-27 15:43)
Routine production decisions are mine: do, test, fix, report; do not ask what comes next. No waiting for approval between buildings, but one building is completely finished and tested before the next. Text: `Documentation/gorev_tam_otonom_2026-12-27.txt`; how it fits the 12 stages: `Documentation/ASAMALAR.md`. Not lifted: 4 × 4 km, purchases and downloads, Moon/Mars protection, "finished" for MAY.

## Picture and sound together (owner's decision, 2026-12-27 17:03)
"Every environment, building, interior, vehicle, character and interactive object must receive its finished visual and audio implementation together." "No silent environments. No unfinished visuals. No placeholder audio. No disconnected effects." MetaSounds and spatial audio; sound follows gameplay, physics, machinery, weather and people. Nothing is finished while it is silent.
**Ask him for pictures before each new building (27 Dec 20:11-20:36):** list what is needed with ready prompts (flat front view, even light, grey ground, no text or logos); his pictures are what lifted the diner. Never wait idle for them. **HLSL is compiled with slang before a job is sent.**
**His own picture packs come first (16:55, 16:56):** before a building or street is started, look through `Documentation/SAHIBIN_PAKETLERI.csv` and use his photoreal signs, walls, surfaces and objects; report which were used.

## One sky (owner, 2026-12-27 17:52 and 18:09)
The Sun has top priority: one global Sun, sky, weather and light system for the whole Florida map (`Documentation/GUNES_VE_GOK.md`). Every Florida surface, interior and sound reads `MPC_FL_Hava` / `AA9Sky`; no second sun, no private light constants. **The time of day never jumps**; it flows (one day = two hours). Moon and Mars lighting is not touched.

## Honest terrain (owner's directive, 2026-12-27 18:36)
"Never invent hills, terrain features or historical details to make the world look more impressive." Measured elevation data is preserved (`arazi.r16` and its sources are never overwritten; every change goes to a new file: `arazi_yollu.r16`, `arazi_ev.r16`). Every approximation and fictional change is written down in `Documentation/YENI_HARITA.md` / `YERLESIM_DEFTERI.csv`. Where today's survey differs from 1960-1978, the period landscape wins, from dated sources. "Quality and realism come before quantity."

## Nothing at random (owner's directive, 2026-12-27 17:10)
"Every asset must belong exactly where it is placed, with a clear environmental, historical or functional reason." "Build Florida as a believable real place, not a randomly assembled game map." Every placed thing gets a row in `Documentation/YERLESIM_DEFTERI.csv` (where, why, source, how certain); no row, no placement.

## One game, old base stays as an old town (owner, 2026-12-27 22:56, 23:02, 23:13)
"Birleştir oyunları." New expeditions start at home in the new Earth map; space missions open the main map (`UA9Crossing`, a9.YeniDunya). "Kademe kademe üssü ve SILO-4'ü yeni haritaya Next Gen şekilde taşırsın." "Dünya üssü silinmesin, eski bir şehir olarak kalsın, ama oradaki görünmez duvarlar kalksın": the old base is never deleted; its coded walls are replaced by real ground and real collision, never by emptiness. "Eski şehre de yeni haritadaki gibi gerçek zemin ve gerçek çarpışma ver. Kendi boyutunda." (23:24): measured ground from the scene, the shapes of the meshes themselves as collision, no hand-written boxes; the town keeps its size. "Tüm vegetationu kaldır eski şehirden." (23:25) "Tüm binalar ve araçlar, tren yolları kalsın, gerisini UE5 halletsin." (23:26): buildings, vehicles and railway stay at their own place and size; ground and plants are laid by PCG in a separate level (`/Game/Florida/EskiSehir/Harita/L_A9_FL_EskiSehir`, never inside `/Game/Florida/Maps` because the Florida builder empties that folder), built from a dump of the running scene (`a9.SahneDok`). The old version stays until that one is approved. "Dahice bir zemin giydirme yap, kasaba havası olsun, toprak yollar, çimler" (23:31): the ground is worn by the people who live there: walking routes between doors, station and parking are computed and wear the grass to dirt; every stain has a cause. The trees at the railway station go too (28 Dec 00:01). MAY stands in its own garage, not in front of the house (27 Dec 23:59).

## Motor Pool 08 pickup (owner, 2026-12-28 00:14 and 00:15)
"Bu aracın bende bir hikâyesi var ... çok değerli benim için." It cooks in the background while other jobs build. Text: `Documentation/gorev_kamyonet_2026-12-28.txt`; pictures and rulings: `Kaynak_Varliklar/Florida/Kamyonet/sahip/NOT.md`. Every part works, is tested and is seen in the game before it is called done. No real brand lettering or emblem. The ten-material sheet (01) is the shared material table for the CARS (00:16: "arabalarda demek istedim"): sedans, station wagons, police car, this pickup. MAY keeps its approved look.

## Connie first, then the others from her (owner, 2026-12-28 00:36)
"Connie kusursuz olmalı ... acelesi yok, bir kere yaptın mı NPC'lerde aynı modeli kopyala: farklı renk, elbise, göz, makyaj." Long-term work, no rush. Once she is finished the same body, materials and animation system carry every other person, with different hair, clothes, eyes, make-up and small differences in the face, so that nobody looks like her twin.

## Heavy Recovery is the game's opening (owner, 2026-12-28 00:59)
"Elden ele earth görevi, oyunun bu görev ile başlamasını istiyorum. Geliştirmek istersen yetki sende. Eski şehir bitince buna başla; truck'taki eforu buradaki araçlarda da yap." Order: old town first, then this. It is an ELDEN ELE mission: the player also becomes the other people of the job. Text: `Documentation/gorev_agir_kurtarma_2026-12-28.txt`; pictures and rulings: `Kaynak_Varliklar/Florida/AgirKurtarma/sahip/NOT.md`. It replaces "no mission starts by itself" only for the opening; afterwards free roam as decided on 27 Dec. Every vehicle gets the Motor Pool 08 treatment (each part separate, working, tested). Loads stay within what the real helicopter and trailer could carry, from published sources. No agency insignia. Moon and Mars untouched. 01:03: "Bu görev bizim birinci meydan okumamız, maksimum efor ile AAA kalite çalışan bir görev istiyorum, oyuncu buna hayır diyemez." Design: `Documentation/AGIR_KURTARMA.md`. 28 Dec 01:11: "Araçlar arası modifiye yapabilirsin, işi hızlandırmak için" and "Zaten hazır olan kokpite giydir bazılarını": the truck cabs are dressed over the finished Motor Pool 08 cab, the crane helicopter over a copy of the Huey cockpit; body, size, colour, dash layout and wear stay each vehicle's own. The lunar module cockpit and MAY are neither changed nor used as a source.

## Sound lesson (owner, 2026-12-28 02:30)
"Ses konusunda iyi değilsin, sana bir ders hazırladım, oku ve öğren iyice." Rules for every sound: `Documentation/SES_DERSI.md` (four layers, at least three takes, real recordings before synthesis, one shared short reverb, no sound enters the game without passing `Tools/a9_ses_olc.py`). A hinge must never sound like a throat again.

## Serious production (owner, 2026-12-28 03:06)
"Audit the entire project. Identify and fix underlying problems, not symptoms." "No placeholder-quality work presented as finished." "Do not tell me what you intend to do. Show me what you have actually completed." Text: `Documentation/gorev_ciddi_uretim_2026-12-28.txt`; findings and their state: `Documentation/DENETIM.md`. Reports list finished and tested work, then known faults; plans are not reported. Moon/Mars protection, purchases, downloads, menus and MAY rules are not lifted.

## Oak Road between the towns (owner, 2026-12-28 03:30, 03:36, 03:54)
"Yol geniş ve dolambaçlı olsun, vista geniş olsun, AAA bir müzik çalsın orada." Its own map (`/Game/Florida/MeseYolu`), takes no ground from either town; no loading screen, no text. Builders: `Tools/a9_my_hazir.py`, `a9_my_yol.py`, `a9_my_kur.py`, music `a9_my_muzik.py` (he liked it, 03:54). Fictional connection, flat like the lagoon coast. The tourist Ömeriye (35, a Viking woman from Copenhagen) will ask the way there: `Documentation/OMERIYE.md`.

## Night of 28 Dec, three requests (owner, 06:14, 06:19, 06:29)
- Oak road: "o ağaçlar hiç olmamış ... daha renkli açık yeşil ince ağaçlar koy. Yolun ortasına kadar yaprakları var": slender light green trees, nothing hangs over the road.
- "roket rampasının bir kopyasını yeni haritaya kur, zenginleştirilmiş": `Tools/a9_rp_arazi.py`, `a9_rp_mesh.py`, `a9_rp_kur.py` at (1020, -900); the original pad stays.
- Menu: "Play Game içinde iki dal olsun sadece" and the main screen shows the world the character is on (Earth, Moon or Mars). This is his permission for exactly these two menu changes.

## The first mission comes first (owner, 2026-12-28 13:23)
"Unutma ilk görev uçtan uca kusursuz ve AAA Half-Life Alyx seviyesinde olmalı. Tâbi ki oyunun tamamı Half-Life Alyx seviyesinde olmalı." Heavy Recovery is finished end to end before further town buildings (after the siren room and the grocery). Order: playable from beginning to end first, then every moment is worked over: light, sound, touch, story. It is not called finished before a complete run in the game, and the packaged game, has passed. The petrol station generator (`Tools/a9_bz_oda.py`) waits as a draft.

## Three manuals from the owner (28 Dec 13:45, 13:52, 14:09)
Read in full; what is used, what is not and why: living world, people and animals `Documentation/YASAYAN_DUNYA.md`, light and rendering `Documentation/ISIK_KITABI.md`, missions `Documentation/GOREV_KITABI.md` ("bu missions işleri çok kritik oyun için"). Every new mission passes the ten-point test in GOREV_KITABI.md before it is built. Moon and Mars chapters wait for his explicit approval.

## Evi Alia (owner, 2026-12-28 14:20)
"Bu kadını Connie gibi özenli istiyorum adı Evi Alia": the measuring technician. Same care and same test as Connie, built second, never a twin of her. `Documentation/EVI_ALIA.md`. Other people sheets and casting: `Kaynak_Varliklar/Florida/Insanlar/sahip/NOT.md`.

## One man and one woman first (owner, 2026-12-28 14:56)
"Bu tüm karakterleri yapmadan önce UE5 FAB assetleri ile bir erkek ve bir kadın NPC kusursuz hale gelene kadar seri üretime geçme." No series production of people. First one woman (Connie) and one man (Eddie, first mission) are made flawless with the Fab assets already downloaded; he approves both in the game; only then the 28 sheets are used.

## The first mission is a living world (owner, 2026-12-28 16:07)
"Bu görevin müzikleri olmak zorunda, radyo direktifleri, şoförün kendi kendine konuşması, birden bir geyiğin geçmesi yoldan etc. Bu Mission çok değerli, yaşayan bir evren yap." Heavy Recovery gets its own music, radio directions, drivers who talk to themselves and life that crosses the road. Each of these changes the drive (a hard stop for the deer loosens the chains); none is decoration. List and state: `Documentation/AGIR_KURTARMA.md`.

## Standards are Ada's job (owner, 2026-12-28 16:11)
"Neden her seferinde ben sana hatırlatmak zorundayım bu standartları, sen kendin hatırla artık her işte." Before every job read the document of that job and say nothing about it: sound `SES_DERSI.md`, light `ISIK_KITABI.md`, material `MATERIAL_AND_LIGHT_GUIDE.md`, mission `GOREV_KITABI.md`, music `MUZIK_KITABI.md`, animals and people `YASAYAN_DUNYA.md`, objects `ESYA_MEKANIKLERI.md`. The gate `Tools/a9_standart.py` runs before every package and stops it when a rule fails; an exception needs a written reason in its table. 16:10: truck sounds as in real life, every mechanical part audible: `Tools/a9_ck_mekanik_ses.py`.

## The 27 tasks (owner, 2026-12-28 16:23)
"DURMA O ZAMAN NONSTOP FULL OTONOM ÇALIŞ." Text: `Documentation/gorev_27_is_2026-12-28.txt`; live checklist: `Documentation/YIRMIYEDI_IS.md`, updated after every test. Strict order, no questions, inspect, implement, test, fix, optimize, document, next. Owner approval is never marked by Ada. Mission text: the game's own mission style (`EA9Moment::Started`), not letters in the world (16:15).

## Four flawless people, the rest from them (owner, 2026-12-28 16:40)
"Connie, Evi, Eddie mantıklı şekilde diğer NPC'lere kendi karakteristik özelliklerine göre hızlıca modifiye edilecek; siyahî Gospel sanatçımızı da Connie ve Evi seviyesinde yapmanı istiyorum." The four pass the same test. Everyone else is made from them quickly, each with their own face proportions, skin, hair, eyes, age, height, posture, walk, voice and clothes; nobody is a twin.

## Walt's garage, and the player flies the crane helicopter too (owner, 2026-12-28 16:45-16:54)
"İkinci kamyon garajdan başlasa daha mantıklı değil mi?" "Garajda ofisinde otururken telefon gelsin ve işi kabul etsin. Geçişi iyi yap." The second tractor starts in its own garage (`AA9Garage`, HG): hiss of steam becomes the coffee pot, the radio finishes the sentence, the phone rings, lifting it accepts the job, he walks to the truck. "Yani helikopter'i de biz kullanacağız": in Heavy Recovery the player flies the crane helicopter (pilot, then the aft-facing hoist operator); this replaces "the Huey is the only aircraft the player flies" for this mission. Order stays: quay crane first, helicopter after the delivery (he was told, 16:53).

## The crane operator's morning (owner, 2026-12-28 18:45)
Heavy Recovery opens before the crane: Gus rides a 1960s American bicycle along the coast road to the harbor, parks and locks it, takes his gloves and load sheet in the workers' hut, walks to the crane and climbs in. Short, playable, no tutorial, no cinematic; the bicycle stays in the world. Text: `Documentation/gorev_vincci_sabahi_2026-12-28.txt`. Built after BAY 3 has passed (one building at a time); real workers only after the flawless man is approved. Accepted points of his evaluation report (18:39): `Documentation/AGIR_KURTARMA.md`, last section.
**Extended by him at 18:48** (`Documentation/gorev_vincci_sabahi_genis_2026-12-28.txt`): 5 to 6 playable minutes. He wakes in his own modest wooden house on a small farm (garden, shed, water pump, chickens, fruit trees, dirt drive), prepares for work, optional chores, rides 2-3 minutes through coast and small farms to the harbor, parks and locks, checks in, then the crane. No quest markers, no tutorial text, not filler. The crane operator is not Gus (Gus is the foreman on the radio).
He is **Earl** (people sheet A9-HUM-032, 28 Dec 18:57); the house stands inland near (-560, -800), about 950 m from the quay (owner, 18:54: make the ride longer, he is below middle class). The closed room is his son's; nobody explains it.

## Subtitles in every scene (owner, 2026-12-28 18:58)
"Altyazı işine de dikkat et, herkes İngilizce bilmiyor sonuçta. Her sahnede altyazı olsun." Subtitles are on by default in every map, in English, Danish and Turkish; Options can still turn them off. Every spoken line of the mission is written in `Content/Data/Language/agir_sozler.txt`; the gate `Tools/a9_standart.py` refuses a line without all three.

## The people of the first mission live on (owner, 2026-12-28 19:09)
"Bu ilk mission'daki her karakterin oyun içinde yaşamasını istiyorum otonom, mission bitince herkes hayatına devam etsin, çiftçilik, tamir etc., herkes AI otonom NPC olsunlar." After Heavy Recovery everybody goes on with their own life: home, work, daily hours, reactions to weather and to what the player did in the mission. Runs locally by rules, no online service. Plan and state: `Documentation/YASAYAN_INSANLAR.md`. Order: first the daily order and its traces (lights, moved vehicles, watered garden), bodies only after Connie and Eddie are approved.

## Order: Earl first, then BAY 3 (owner, 2026-12-28 19:15 and 19:16)
"BAY 3 her anlamda AAA next gen görünmeli, Half-Life: Alyx seviyesinde. Elinden gelenin en iyisini yap orada, içi ve dışını." and "Hayır, önce Earl bitir, sonra BAY 3." Found in the first game frames of BAY 3 and still to fix: flat light, no depth in the corners, hard repeating floor stains, empty walls, box-like props (yellow hydraulic cart), dark engine, sun baked from the wrong side (fixed in `a9_oda_pisir.py`, not rebaked). Pictures: `AgirKurtarma/montaj_sahip/03, 05, 06, 07, 09, 10`.

## Full authority to add (owner, 2026-12-28 20:01 and 20:03)
"Bizim herkesten daha iyi olmamız lazım ADA." "Sana full yetki veriyorum, kimsede olmayan bizde olacak her şeyi ekle, bana sormana gerek yok." New ideas for the first mission and the Earth map are added without asking, as long as they serve the person whose place it is and are finished and tested one at a time. What nobody else has here: one job passed through six people, where what one did changes the next one's work. Not lifted: Moon/Mars protection, purchases and downloads of asset packs, 4 × 4 km, menus, "finished" for MAY, order (Earl, then BAY 3).

## Gameplay design bible (owner, 2026-12-28 20:29)
"İşimize yarayacak herşeyi öğren, al, adapte et." 38 pages and the implementation brief read in full: what is used, what is not and why is in `Documentation/OYUN_KITABI.md`. Read it before a new mission or mechanic. Working systems are not rebuilt to match its class names. "Mekanik ve hikaye anlamında patron sensin" (20:11): story and mechanics are decided by Ada; the measure is Half-Life: Alyx.

## Every object can be held; the Moon is earned (owner, 2026-12-28 20:38 and 20:46)
20:38, interaction directive: every object has a real physical interaction, hand-based, the same rules everywhere, built on what exists. In the Earth map this is `AA9Loose` (one key: take, put down, swing to throw, hold to inspect); it starts in Earl's house and goes to every finished room. Moon base code (`UA9Touch`) is not changed.
20:46: "Serbest oyunda da KİLİTLİ ... oyunun yol haritası bu, önce ayı hak etmek, teknolojiyi geliştirmemiz lazım." The Moon mission readiness system decides when the Moon opens, in the story and in free roam. Requirements are read from real gameplay records, never from a checkbox. This is his permission for a check at the launch gate, not for changes to the Moon world. The lock is switched on only when every requirement can really be earned in the game. Plan and state: `Documentation/AY_HAZIRLIK.md`.

## Movement and collision (owner, 2026-12-28 21:29)
"Her şeyi oku, öğren, adapte ol, hatırla, oyuna uygula." The open world engineering bible, 17 pages, is read in full: `Documentation/HAREKET_KITABI.md`. Read it before any new map, room, vehicle or movement work. Every finished place passes `Tools/a9_yuru_sina.py` (rooms reachable) and `a9.Duvar` in the game (no blocker without a visible surface). A coordinate in code that describes a room is measured in the game, not memorised.

## Haptics (owner, 2026-12-28 22:20)
"Every physical event the player should feel must have a meaningful, hardware-appropriate response." One engine for all machines, fed only by real physics: `Documentation/DOKUNMA_MOTORU.md`. A new vehicle gives its telemetry to `UA9Haptics::Feed` and gets a profile in `Content/Data/Haptics/profiller.json`; it never calls the gamepad itself. One vehicle at a time, heavy truck first, each one measured in the game with `a9.Titresim izle`. Moon and Mars vehicles stay unconnected until he approves changes there.

## Performance (owner, 2026-12-28 23:12)
The optimization bible, 21 pages, is read in full: `Documentation/HIZ_KITABI.md`. Read it before a new map, room, vehicle or package. Ceiling for the whole graphics card in the open world: 3,400 MB; the old "~450 MB" line above is only the game's own memory in the small cockpit of 5 December. Measured numbers beat the book's estimates.

## Where the lessons live
Owner's PDFs: `Documentation/El_Kitaplari` (his laptop and Ada's workspace, never pushed). What was learned, used, refused and why: one `*_KITABI.md` / `*_DERSI.md` per subject. Rules and his own words: this file. Jobs and their real state: `YIRMIYEDI_IS.md`, `DENETIM.md`. Automatic gates: `Tools/a9_standart.py`, `a9_basliklar.py`, `a9_titresim_test.cpp`. After every new manual the PDF and the book are copied to his laptop the same evening.

## Music fits the period (owner, 2026-12-28 23:57)
"Şarkıları sil, oyunun teması ve döneme uygun değil." The two "Beyond the Infinite" tracks are rejected and used nowhere. The first question for any music: does it belong to the theme of the game and to its years? `Documentation/MUZIK_KITABI.md`.

## The new town stays empty; only what is needed (owner, 2026-12-29 00:28)
"Yeni şehrin böyle boş olması hoşuma gidiyor aslında, sadece gerekli binaları ekle, şimdilik. Liman, karakol, okul, Silo 4, hepsi târihi olarak doğru yerinde, en doğru şehir planı ile yapılacak, görünmez duvar istemiyorum. İsmænd şehrin her yerinde 3 minibüse sahip olsun operational, dondurma satın alıp tüketebilelim. Sen de ekle istediğin şeyleri, söyle bana." Empty road is not a fault any more. Buildings: harbor (exists), school, police station, SILO-4, one at a time, after Earl's house and BAY 3. Three İsmænd vans that really drive, stop and sell; the ice cream is bought and eaten. Ada's additions, told to him at 00:28: a day of its own for each van (beach, school, harbor; no sales in rain), ice cream melts in the sun, one bus line (home, school, harbor, base), a water tower as a landmark. Real test silos (LC-31/32) stood about 6 km north of this map: SILO-4's place is fiction and is labelled so. Places and sources: `Documentation/EKSIKLER.md`.

## His requests are kept by Ada, not by him (owner, 2026-12-29 00:13)
"Her şeyi ben mi sana hatırlatmak zorundayım?" Every new request is written the same day into the table in `Documentation/EKSIKLER.md`; a row is never deleted, only its state changes. `Tools/a9_standart.py` refuses a package while a row has no state.

## His favourite vehicles get better all the time (owner, 2026-12-29 00:40)
"Sevdiğim araçları oyun boyunca fırsat buldukça mükemmelleştir." Standing work for spare moments between jobs: Motor Pool 08, İsmænd, the motorcycle, the heavy tractors, the bicycle, the pickup's interior and MAY. One vehicle and one part at a time, seen and tested in the game. MAY's look, name and "finished" stay his alone. List and state: `Documentation/ARAC_KITABI.md`.

## Holte Havn is cancelled (owner, 2026-12-29 01:27)
"Holte Havn iptal et. Oyunun gerçekçilik hedefini bozmayalım." The Danish lake (asked for at 01:03) is not built. The Earth map stays Florida, 1960-78. Record only: `Documentation/HOLTE.md`.

## Every object at the level of Evi's instruments (owner, 2026-12-29 01:29)
"Oyunda ki her alet Evi'nin aletleri standartlarında olmalı ... sürükle bırak Asset gibi [duranların] hepsini düzelt. Tüm Assetleri." Six tests per object and the state of each: `Documentation/ESYA_STANDARDI.md`. Telephones first, then room by room. No boxes standing in for objects. Pictures that no pack covers: `Documentation/EKSIK_RESIMLER_2.txt`.

## The paper boy opens the game (owner, 2026-12-29 01:46)
"Bisiklette başlasın, oyun, gazete dağıtalım, sonra motor ile limana gidelim." Heavy Recovery opens on the paper boy's bicycle at dawn (3 minutes at most); the last paper hits Earl's door and Earl wakes from that sound. Earl rides his motorcycle to the harbor; the finished bicycle morning is kept behind a switch. Design: `Documentation/AGIR_KURTARMA.md`, last section.

## Eddie keeps getting better (owner, 2026-12-29 02:57)
"Eddie'yi fırsat buldukça geliştir. Daha çok yolu var onun." Standing work in spare moments, like the favourite vehicles: face, hair, hands, clothes, walk, breath, looks, speech. One thing at a time, seen in the game, compared with his picture (`Kaynak_Varliklar/Florida/Insanlar/sahip/11_tamirci_eddie.jpg`). What Eddie learns is given to Connie, Evi and Calvin. State: `Documentation/INSAN_KITABI.md`. He is finished only when the owner says so.

## The old town is the testing ground (owner, 2026-12-29 04:26)
"Kabartmalı yüzey (POM) teste gerek yok eski şehir bizim test alanımız olsun herşeyi test et orada. Ve uygula geliştir. Orada radikal herşeyi yapabilirsin." New techniques are tried in the old town (with SILO-4) first, boldly and without asking; what works is developed and carried to the new map. Relief surfaces (`a9.Kabarti`) are simply on. A backup is made before every large experiment; the old town is not deleted. Moon and Mars protection, purchases and downloads are not lifted by this. His worry from 04:16 stays a rule: relief must never disturb the baked light (it moves only colour and bump, never the light map). iPhone face capture (Live Link Face) is cancelled (04:06).

## Finish the new town (owner, 2026-12-29 04:45)
"Yeni şehri mükemmel hale getir, yarım kalan işlerin hepsini tespit et ve bitir. Half-life Alyx AAA ışık, mekanikler, gameplay istiyorum senden. Full otonom yetki sende." No new building before the started ones are finished. Order and state: last table of `Documentation/EKSIKLER.md`; a row closes only with a frame from the game. Moon/Mars protection, purchases, menus, MAY and force-push rules are not lifted by this.

## HARD RULE: no relief mapping (POM) in the new town (owner, 2026-12-29 05:16)
"Yeni şehre girmesin bu features, katı kural koy yeni şehre giremez bu özellik ... eski şehirde de sadece silo 4 de deneylere devam et." Parallax occlusion mapping (`a9.Kabarti`) is forbidden everywhere in the new map, SILO-4's future copy there included. In the old town it is tried only in SILO-4. This replaces "what works is carried to the new map" for this technique. `Tools/a9_standart.py` (rule 7) refuses every package that breaks it; there is no exception table for it.
