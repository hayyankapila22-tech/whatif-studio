speedy_devv style bible: replicate it 1:1

Dec 15, 2026 @Hayyan Kapila

How to use this doc

This doc is the full visual spec of speedy_devv's explainer reels (292k
followers, 8.0M-view top reel), written so you can rebuild the style
without ever watching his account. Every rule comes from frames I pulled
out of 6 of his reels, scrubbing them to exact timestamps.

Reels studied

  ------------------------------------------------------------------------
  Role    Reel                                          Views    Length
  ------- --------------------------------------------- -------- ---------
  Top 1   Why does Elon Musk want to build the biggest  8.0M     92.4 s
          building in human history? (Terafab)                   

  Top 2   What if you left a server open to the whole   3.3M     87.9 s
          internet and told nobody?                              

  Top 3   What's the exact order to build a gaming PC?  1.6M     68.9 s

  Flop    How did North Korea steal $6.3B from Binance? 48.2k    137.1 s

  Flop    Comment FOLDER promo (voxel view-counter      58k      75.6 s
          town)                                                  

  Flop    How does GitHub work under the hood?          58.3k    126.1 s
  ------------------------------------------------------------------------

What this doc can and can't tell you

-   Measured: everything visible. That covers framing, caption type,
    colours, overlays, mascot poses, the order of scenes, endings, post
    captions and comments.

-   Not measured: audio. I could not hear the reels, so the voice, music
    and sound effects are described only from what the captions imply.
    The captions follow the voiceover word by word, so caption text =
    script text.

-   Every screenshot carries two Instagram overlays that are NOT part of
    the video: the white play triangle in the centre and the red "♥ 2"
    bubble on the left edge. Ignore both.

-   Pixel sizes are given as a share of a 1080 × 1920 frame, so you can
    apply them at any resolution.

The account at a glance

speedy_devv posts about 2.8 reels a week (12 between 15 Nov and 15 Dec
2026). The reels are 3D-rendered tech explainers, and every caption
advertises his own editing tool. One in three posts is a "Comment
FOLDER" lead-gen promo, not an explainer.

  -----------------------------------------------------------------------
  Field                         Value
  ----------------------------- -----------------------------------------
  Handle                        speedy_devv (verified)

  Followers / following / posts 292k / 379 / 309

  Bio                           "📩 hugues@topr.io / I edit all my videos
                                using my own tool⬇️ /
                                getkeyframes.com/products/full-visual"

  Audio label on every reel     "Original audio" (custom voiceover, no
                                trending sounds)

  Pinned reels                  Touchscreen 18.4M · Phone keyboard 10.9M
                                · Processors 6.4M

  Typical explainer length      69–92 s for hits, 126–137 s for flops

  Engagement on hits            Elon reel 264K likes / 3,607 comments;
                                server reel 131K / 595
  -----------------------------------------------------------------------

His "Comment FOLDER" promo says every frame is "drawn in code with
Claude, no camera". So the likely pipeline is AI-written code renders
(Three.js or a similar web 3D engine, rendered out to video), not
hand-animated Blender scenes. He doesn't show his tool working, so treat
that as likely, not confirmed.

The formula, second by second

Every hit follows the same skeleton: a hook question spoken over 3
different shots in 3 s, the mascot arriving by about 5–8 s, then a run
of explain-beats, then a fake Instagram UI ending that asks for a
comment or a share. The table maps the Elon reel (8.0M) against the
server reel (3.3M).

  ------------------------------------------------------------------------
  Time     What happens   Elon reel (8.0M)        Server reel (3.3M)
  -------- -------------- ----------------------- ------------------------
  0.0 s    Wide hero      Dusk aerial of a giant  Rack server in a storm
           render, first  lit factory, caption    of flying grey devices,
           caption word   "Elon"                  caption "What"
           on screen,                             
           voice starts                           

  ~1.5 s   Cut to the     7-layer glowing         Exploded server:
           signature      chip-factory stack:     OpenSSH, nginx, Ubuntu,
           exploded /     design, lithography,    CPU, motherboard,
           stacked view   memory, packaging,      network card over IP
           with labels    testing; caption "the   "192.0.2.74"; caption
                          biggest"                "open to the"

  ~3.0 s   Third shot;    Wider aerial; caption   3D Earth with "Paris
           hook question  "But the craziest"      eu-west-3" pin; caption
           finishes                               "and told nobody?"

  5–8 s    Mascot slides  "TERAFAB" monument sign Server in red laser-beam
           up from the    at night with Tesla /   rack; caption "This is
           bottom edge; a SpaceX / xAI logos;     how safe the internet
           named "thing"  mascot presents         is."
           is introduced  palm-up; caption        
                          "Terafab,"              

  10–60 s  Explain beats, Split screen            IPv4 world map
           one idea per   factory/aerial (25 s);  "4,294,967,296" with
           3–6 s, mascot  sun + satellite with    caption "4 billion" (20
           reacting at    "on the ground" vs "in  s); crt.sh browser
           the bottom     orbit" bars (40 s);     mock-up (44 s); terminal
                          4-step progress dots    "Permission denied
                          over Earth (60 s)       (publickey)" + port
                                                  grid, caption "keys."
                                                  (65 s)

  Last 3 s Fake Instagram Balance scale "stroke   Fake Reels share sheet
           UI CTA, mascot of genius" vs "biggest  with 4 friend avatars
           waves or gives mistake", fake comment  and a "Sent" button;
           a thumbs up    sheet typing "Genius";  caption "who just
                          caption "in the         deployed their first
                          comments."              app."
  ------------------------------------------------------------------------

Elon reel (8.0M), frame by frame. Note the caption box on "Terafab," (8
s), the split screen (25 s), the comparison bars (40 s), the progress
dots (60 s) and the fake comment sheet ending (91.6 s).

[Elon reel frames at 0, 1.5, 3, 8, 25, 40, 60 and 91.6 seconds]

Server reel (3.3M), frame by frame. Three shots in 3 s, red laser rack
(8 s), IPv4 map (20 s), crt.sh browser mock-up (44 s), terminal plus
sticky note (65 s), share-sheet ending (87.3 s).

[Server reel frames at 0, 1.5, 3, 8, 20, 44, 65 and 87.3 seconds]

The gaming PC reel (1.6M, 68.9 s) uses the same skeleton without hard
cuts in the hook. It's one continuous camera move: the case at 0 s, the
parts exploding out at 1.5 s, every part labelled at 3 s, then macro
close-ups of each install step ("zero force" at 10 s, "one screw" at 30
s, "without it." at 55 s).

[Gaming PC reel frames at 0, 1.5, 3, 10, 30 and 55 seconds]

Pacing rule: in the first 3 s, a new visual every 1.0–1.5 s. After that,
one idea per caption phrase, with the shot changing on or near each new
phrase.

Frame 0 and the hook

The hook is one spoken question of 8–13 words, finished by 3.0 s, laid
over three different shots. That's about 4 words per second. The first
shot is always the subject at its most impressive: biggest, most
chaotic, or most product-like.

[Hook frames at 0 s and 3 s: top 3 reels in green, bottom 3 in red]

Frame 0 rules

1.  The subject fills 40–70% of the frame, centred or slightly below
    centre. Factory aerial: about 70%. Server: about 40%, but surrounded
    by flying devices that fill the rest. PC case: about 65%.

2.  Something is already moving at 0.0 s: flying debris, a slow camera
    drift, or a light sweep. There's never a static title card.

3.  The first caption word sits top-centre at 0.0 s. On the strongest
    reels it's crisp and fully white ("Elon", "What"). On the PC reel
    and the Binance flop it's still fading in, blurred and at about 40%
    opacity. Use the crisp version.

4.  There's no logo, intro, "hey guys" or title card. Frame 0 is already
    mid-story.

5.  The background is dark or dusk in 5 of 6 reels: near-black #0E0E10,
    or a dusk gradient from purple #3A2A4A to orange #E08A5A at the
    horizon.

Hook formulas that worked

  ------------------------------------------------------------------------
  Reel        Hook (from the captions)              Formula
  ----------- ------------------------------------- ----------------------
  Elon 8.0M   "Why does Elon Musk want to build the Famous person +
              biggest building in human history?"   superlative + "why"

  Server 3.3M "What if you left a server open to    "What if" experiment
              the whole internet and told nobody?"  with a hidden
                                                    consequence

  PC 1.6M     "Building [a PC] looks hard, but it's Fear, then a
              only eight parts"                     reassuring number
  ------------------------------------------------------------------------

All three still make sense with the sound off, because the captions
carry the words and the visuals prove the claim (giant building, swarm
of attackers, 8 labelled parts). The second caption phrase always lands
on the payoff word, boxed: "biggest", "nobody?", "eight".

Audio at frame 0 is unclear. The voice clearly starts on frame 0, since
a caption word is already showing.

Captions spec

The captions are his most copyable signature. They sit high in the
frame, build up word by word, and put the newest key word inside a blue
"selected text box" with corner handles, as if someone just clicked it
in Figma or Keynote.

  -----------------------------------------------------------------------
  Property                    Spec
  --------------------------- -------------------------------------------
  Position                    Top-centre. Baseline about 17–20% down from
                              the top (y ≈ 330–380 px of 1920). Never at
                              the bottom, which the mascot owns. On the
                              PC reel they sit slightly lower, about
                              23–28%.

  Horizontal                  Centred, with a max line width of about 70%
                              of the frame (≈ 750 px). Wraps to 2 lines
                              at most ("the sun shines / nonstop.", "This
                              is how safe / the internet is.").

  Font                        Clean geometric sans: Inter, SF Pro Display
                              or similar. Not condensed, not rounded, no
                              outline, no drop shadow.

  Size                        Cap height about 5.5–6.5% of frame width (≈
                              60–70 px at 1080 wide, roughly a 90–100 px
                              font size).

  Earlier words in the phrase Regular / Medium weight, mid-grey around
                              #9A9A9A (about 60% white).

  Current / key word          Bold / Semibold, pure white #FFFFFF.

  Key-word box                A thin 2–3 px blue stroke (≈ #3B82F6)
                              hugging the word with about 6–10 px
                              padding, square corners. Two small handle
                              dots (≈ 10–12 px circles, blue outline with
                              a white or blue fill) on the top-left and
                              bottom-right corners. On bright backgrounds
                              the box gets a dark navy fill at about 70%
                              opacity (≈ #1B2A55) so white text still
                              reads.

  Which word is boxed         The payoff noun or number of each phrase:
                              "biggest", "nobody?", "eight", "Terafab,",
                              "sun", "comments.", "zero", "safe", "4",
                              "keys.", "app.", "without it." Punctuation
                              stays inside the box.

  Reveal style                Word by word, synced to the voice. Each new
                              word appears in white and the previous word
                              turns grey. About 2–6 words show at once
                              (one phrase).

  Entry animation             A soft fade plus de-blur, about 3–5 frames.
                              Words are caught mid-fade at 40% opacity
                              with a blur ("But the craziest", "How
                              did"). No bounce or scale pop.

  Clearing                    The whole phrase is replaced at the next
                              phrase boundary, with no lingering.

  Keyword colour              Never coloured differently. Emphasis is
                              only white vs grey plus the blue box.

  Emoji in captions           An emoji only replaces a noun, and rarely
                              (a 🔑 key emoji before "keys.").
  -----------------------------------------------------------------------

Secondary on-object captions. The PC reel also uses small labels
anchored to objects. Examples: "zero force" in a dark rounded pill
(radius ≈ 12 px, fill #1C1C1E at 80%, white Inter Medium at about 2.2%
of frame width), and "one screw" or "or you game without it" in a pill
at the lower third. These repeat or annotate what the voice says, as a
second sound-off layer.

3D render style

The look is "premium product render": clean, low-noise 3D objects with
soft studio lighting on a dark or dusk backdrop, with one hero object
per shot and nothing photographic. Think Apple keynote product shots
made in a web 3D engine, not gritty realism.

Subjects

-   One hero object per shot, always the thing the sentence is about: a
    server, a GPU, a factory, Earth, a coin pile, a logo puck.

-   Objects are realistic in shape (correct ports, fans, PCB traces,
    branded labels such as "GEFORCE RTX", "990 PRO", "MSI") but
    simplified in texture. There's no dirt, wear or dust.

-   Real brand marks appear freely (Tesla, SpaceX, xAI, Binance, GitHub,
    Samsung).

Lighting

  -----------------------------------------------------------------------
  Scene type                      Lighting
  ------------------------------- ---------------------------------------
  Dark tech (server, GitHub,      Black or near-black (#0B0B0D to
  Binance)                        #151518) background, a soft top key
                                  light, a subtle rim light on edges, and
                                  a faint floor reflection under the
                                  object (Binance logo, GitHub puck).

  Dusk exterior (Elon)            Purple-to-orange sky gradient, warm
                                  sodium-orange building lights, a long
                                  horizon haze, and the building's own
                                  emissive windows.

  Desk product (PC)               A warm wooden desk, a dark grey wall
                                  behind, a soft window-style key light
                                  from the front-left, and shallow depth
                                  of field on macro shots.

  Space (Elon mid-video)          Black starfield, Earth with city lights
                                  and atmospheric glow, and a huge
                                  lens-flare sun with star-burst rays.
  -----------------------------------------------------------------------

Palette

Each scene uses a base of black or dusk plus 1–2 accents. Accents seen:

  -----------------------------------------------------------------------
  Accent             Approx hex        Used for
  ------------------ ----------------- ----------------------------------
  Signal blue        #3B82F6           Caption box, progress dots, Earth
                                       atmosphere rim

  Gold               #E6B422           Binance logo, "$6.3B", coins

  Laser red          #FF2D2D           Attack beams on the server rack

  Terminal green /   #22C55E / #EF4444 Port grids, check marks,
  red                                  "Permission denied" text

  Warm orange        #F2994A           Dusk sky, factory lights

  Neon green         #39FF88           GitHub contribution squares,
                                       "stroke of genius" label

  Neon pink          #FF4D8D           "biggest mistake" label
  -----------------------------------------------------------------------

White UI scenes are the deliberate exception: browser mock-ups and the
GitHub repo list are flat white (#FAFAFA) with dark text. They break up
the dark rhythm about once per reel.

Camera

-   Slow continuous drifts and push-ins (about 5–10% scale change over a
    shot). There's no handheld shake.

-   Aerial obliques from about 35–45° above for buildings and maps.

-   Hero objects get a 3/4 front view from slightly above, the classic
    product angle.

-   Exploded views are animated: parts fly outward along one axis
    (vertical stacks) or radially (PC parts) over about 1 s, ease-out.

-   Macro shots for install steps (CPU socket, M.2 screw, GPU cable),
    with shallow depth of field.

-   Transitions are mostly hard cuts on the phrase change. The PC reel
    instead uses one continuous move from case to explosion to labels. I
    saw no whip pans or glitch transitions.

-   One split-screen device: the Elon reel at 25 s stacks a factory
    interior (top half) over an aerial site (bottom half), separated by
    a thin dark bar.

Exploded views, labels and overlays

The exploded, labelled "layer stack" is the screenshot moment of almost
every reel. It shows up by about 1.5 s and turns a complex system into a
stack of 5–8 named slices.

The layer stack (Elon 1.5 s, server 1.5 s, GitHub 1.5 s)

1.  Take the system and slice it into 5–8 thin horizontal plates,
    stacked vertically with even gaps (about 6–8% of frame height apart)
    and seen from about 30° above.

2.  Each plate holds a small 3D model of its part: a chip die, a wafer,
    a PCB, a terminal window.

3.  Plates have glowing edges in the scene's accent colour (Elon:
    rainbow edge per layer — purple, blue, cyan, green, yellow, orange;
    server: dark glass with grey edges; GitHub: white discs).

4.  Labels sit outside the stack, alternating left and right, each with
    a 1 px white leader line to its plate.

5.  Label text is white, lower-case or Title Case, in Inter Medium at
    about 2.5–3% of frame width ("design", "lithography", "memory",
    "packaging", "testing"). Technical names use a monospace font
    ("OpenSSH 9.6", "nginx 1.24", "Kafka").

6.  Small grey monospace sub-labels under the main ones give versions
    and specs ("Ubuntu 24.04", "Spokes 5 copies").

Radial explosion (PC reel)

Parts fly outward from the case over about 1 s and hang in the air
around it. Then 8 labels appear one by one: CPU, RAM, Case, Graphics
card, Cooler, Power supply, M.2 SSD, Motherboard. The labels are plain
white text with no box, or a dark pill for single callouts.

Other overlays

  ------------------------------------------------------------------------
  Overlay          Look                                   Where seen
  ---------------- -------------------------------------- ----------------
  "planned" tag    Tiny white Inter Medium text (≈ 2%     Elon, every
                   width) with a short vertical leader    aerial
                   line, pinned to a building             

  Location pin     Dark rounded card: white bold city     Server 3 s
  card             name over grey monospace sub-text      
                   ("Paris / eu-west-3"), with a white    
                   dot pin and glow                       

  Big number       Huge monospace or bold numeral in      Server, GitHub
                   light grey ("192.0.2.74",              
                   "4,294,967,296", "1,000,000,000")      

  Gold hero number "$6.3B" in 3D bevelled gold with a     Binance
                   reflection                             

  Comparison bars  Two dark rounded bars with segmented   Elon 40 s
                   yellow fill, each with an icon and a   
                   label ("on the ground" short bar, "in  
                   orbit" full bar)                       

  Progress stepper 4 blue numbered circles joined by thin Elon 60 s
                   lines, the current one brighter        

  Port grid        Dark tiles with a port number (22, 80, Server 65 s
                   443, 2375, 3306, 6379, 8080) and green 
                   or red status chips                    

  Terminal         Dark rounded window with monospace     Server 65 s
                   lines, red "error" words ("Permission  
                   denied (publickey)")                   

  Check mark       Green circle with a white tick, over   PC 55 s
                   the step just done                     

  Sticky note      Yellow Post-it held by the mascot with Server 65 s
                   handwriting ("deny password auth")     

  View counters    Dark rounded pills with white bold     FOLDER promo
                   numbers floating over characters       
  ------------------------------------------------------------------------

Mascot spec

A cartoon 3D presenter stands at the bottom-centre of the frame for most
of each reel. He's a face for a faceless channel: he reacts to the facts
instead of explaining them.

Design

-   Style: a stylised 3D cartoon (Memoji / Bitmoji-like, smooth plastic
    shading, big head of about 1:2.5 head-to-body).

-   Hair: brown, swept-up quiff.

-   Eyes: hidden behind wraparound sport sunglasses with a mirrored
    green-to-teal gradient lens and a black frame.

-   Skin: light, a friendly closed-mouth smile.

-   Clothes: a plain bright red crew-neck T-shirt (≈ #E53935). There's
    no logo.

-   Lighting: the same key light as the scene, plus a soft rim so he
    separates from dark backgrounds.

Placement

-   He's cropped at about the waist by the bottom edge and takes up
    about 22–28% of frame height and about 30–40% of its width, centred
    (shifted right in the PC reel's last scene).

-   He enters by sliding up from below at about 5–8 s, then stays for
    most of the reel. Some shots drop him (full-frame reveals such as
    the IPv4 map or the GitHub repo list).

-   Keep the bottom ~30% of every scene free for him and for Instagram's
    own caption and username overlay.

Poses seen (one per beat, matched to the line)

  -----------------------------------------------------------------------
  Pose                           When it's used
  ------------------------------ ----------------------------------------
  Palm-up "presenting" hand      Introducing the named thing ("Terafab,")

  Hand on forehead, shielding    Something blinding or huge ("the sun
  eyes                           shines nonstop")

  Index finger pointing up       Making a point or a step ("to run", "one
                                 screw")

  Holding binoculars             Looking something up ("you can search it
                                 on crt.sh")

  Stop hand, palm out            A warning ("with zero force")

  Pointing at a yellow sticky    A tip to remember ("deny password auth")
  note                           

  Open-hand wave                 Greeting mid-video and the goodbye at
                                 the end

  Thumbs up                      A share CTA ending
  -----------------------------------------------------------------------

Mid-video devices

After the hook, each reel rotates through a small kit of reusable scene
types, changing roughly every caption phrase (3–6 s). A replicator needs
these 7 templates.

1.  Hero object close-up. One 3D object, product lighting, a slow
    push-in. Used for the thing being named.

2.  Exploded stack / radial explosion. See the overlays section. Used
    once early, and sometimes again to recap.

3.  Globe or map. A 3D Earth with city lights, glowing atmosphere and
    pinned location cards, or a dark flat world map dotted with points
    plus one huge number ("4,294,967,296"). Used for scale ("the whole
    internet", "in orbit").

4.  Fake UI mock-up. A clean flat recreation of a real interface: a
    Chrome window on crt.sh, a terminal, a GitHub repo list, an
    Instagram comment or share sheet. It's white or dark, with
    real-looking text, often with a cursor typing. Used as "proof" and
    to break the dark rhythm.

5.  Comparison visual. Two bars, a split screen, or a balance scale.
    Used for "X vs Y" lines.

6.  Big number reveal. A huge numeral on its own ("$6.3B",
    "1,000,000,000"), with the caption boxing the same number. Used for
    stats.

7.  Macro step. A tight close-up of a single action (lever lowered,
    screw turned, cable plugged), with a dark pill label and a green
    tick when it's done. Used in how-to reels.

Every scene keeps three fixed layers so the frame never feels busy:
captions in the top ~25%, the subject in the middle ~45%, and the mascot
plus Instagram UI in the bottom ~30%.

Endings and CTAs

The hits end inside a fake Instagram interface that acts out the exact
thing he wants the viewer to do next. None of the hits end on "follow
for more" in the video; that line lives only in the post caption.

Elon reel: debate ending (3,607 comments)

-   A brass balance scale with a gold "?" coin on top. The left pan
    holds a neon-green sign "stroke of genius"; the right pan holds a
    neon-pink sign "biggest mistake".

-   An Instagram comments sheet slides up over the lower half (dark grey
    #262626, rounded top corners, "Comments" title, a row of reaction
    emoji ❤️🙌🔥👏😢😍😮😂). A comment from "noah.builds" reading
    "Genius" appears, with a cursor tapping the blue send arrow.

-   The caption reads "[tell me] in the comments." with "comments."
    boxed. The mascot waves.

Server reel: share ending

-   A fake Reels tile of the same video sits inside a share sheet with a
    search bar, 4 round friend avatars with names, and a blue "✓ Sent"
    button.

-   The caption reads "[send this to someone] who just deployed their
    first app." with "app." boxed. The mascot gives a thumbs up.

Rules

1.  Pick one action only: comment or share.

2.  For a comment, give a binary choice the viewer can answer in one
    word ("genius" or "mistake").

3.  For a share, name a specific person to send it to ("someone who just
    deployed their first app").

4.  Show the action happening in fake UI so the viewer copies it.

5.  The videos don't loop. The last frame is a static CTA, not a match
    to frame 0.

The flops use keyword-gated CTAs in the post caption instead ("Comment
HEIST to get the articles"). That produced only 1-word comments with 0–2
likes and no reach.

Topics, titles and post captions

Topics about objects people own, or famous people with huge stakes,
reach 1M+ views. Developer and machine-learning internals stall at
50–300k.

  -----------------------------------------------------------------------
  Views       Topic
  ----------- -----------------------------------------------------------
  18.4M       How does the touchscreen really work?

  10.9M       How does your phone's keyboard really work?

  8.0M        Why Elon Musk wants to build the biggest building in
              history

  6.4M        Different processors and how to pick the best one

  3.3M        What if you left a server open to the whole internet?

  1.6M        Exact order to build a gaming PC

  979k        How a Mac with 16GB RAM beats a PC with 32GB

  943k        Does a quantum computer try every answer at once?

  512k        How does Stripe work under the hood?

  398k        Every RAM size explained ep.1: 4GB

  312k        How PCA squeezes 512 dimensions into 2

  293k        OLED vs QLED vs Mini-LED vs AMOLED

  226k        How Meta beat k-means with 10x fewer epochs

  113k        Every RAM size explained ep.2: 8GB

  107k        How swipe-to-type works under the hood

  74.7k       Why Sam Altman is going after the RAM in your computer

  58.3k       How GitHub works under the hood

  48.2k       How North Korea stole $6.3B from Binance
  -----------------------------------------------------------------------

Title formulas that win

-   "How does your [everyday object] really work?" (touchscreen,
    keyboard)

-   "Why does [famous person] want to [superlative thing]?"

-   "What if you [did a risky thing] and told nobody?"

-   "How can [cheaper thing] humiliate [expensive thing]?"

Post caption template (copy exactly)

[The hook question, word for word as spoken]
This video was made with my own tool: getkeyframes.com
Follow for more.

There are no hashtags, no emoji beyond an occasional 😉 or 🫡, and no
line about the content. The caption is just the question, a plug and
"Follow for more." Swap the plug line for your own channel line.

What the flops did wrong

The flops use the same tool and the same render quality. They lose on
the hook, length and topic, not on visuals.

  ------------------------------------------------------------------------
  Factor          Hits (1.6M–8.0M)        Flops (48k–58k)
  --------------- ----------------------- --------------------------------
  Length          68.9–92.4 s             126.1–137.1 s

  Text at 0.0 s   Caption word on screen  None at all (GitHub) or
                  (2 of 3 crisp)          half-faded (Binance)

  Hook length     8–13 words, done by 3 s 17+ words, still going at 4 s
                                          (Binance at 3 s shows only "in")

  Hook type       Stakes, a famous        "How does [dev tool] work", or a
                  person, or "what if"    dubious claim

  Shot at 3 s     Clearly new scene or    GitHub: still a logo and a repo
                  labelled explosion      list on a white card

  Title card      None                    GitHub shows a static "GitHub"
                                          title instead of a word-by-word
                                          question

  CTA             Comment debate or a     "Comment HEIST" keyword gate
                  named share             

  Comment quality Arguments and           One-word keyword replies, 0–2
                  corrections (up to      likes
                  49,563 likes on one     
                  comment)                
  ------------------------------------------------------------------------

[Flop hooks: Binance and GitHub at 0, 1.5 and 3 seconds]

GitHub's frame 0 has no text at all, and Binance's first words are still
fading in. Compare with the crisp "Elon" and "What" on the hits.

The FOLDER promo is a separate case. It's a voxel town ad for his tool
with captions at the bottom, and its 841 comments are all "Folder".
Don't benchmark against it.

Production checklist for a 25–33 s version

His hits run 69–92 s. At 25–33 s, keep the hook and ending exactly as
they are and compress the middle to 3–4 explain beats.

  -------------------------------------------------------------------------
  Time      Shot                        Caption (boxed word in Mascot
                                        caps)                  
  --------- --------------------------- ---------------------- ------------
  0.0–1.2 s Hero object wide, already   First word crisp at    Hidden
            moving, dark or dusk        0.0 s                  
            background                                         

  1.2–2.4 s Exploded stack with 5–8     Hook continues, PAYOFF Hidden
            labels                      word boxed             

  2.4–3.0 s Third shot: scale (globe,   Question ends, "?"     Hidden
            map, big number)            inside box             

  3–7 s     Named thing, hero close-up  "This is [NAME],"      Slides up,
                                                               presenting
                                                               hand

  7–12 s    Beat 1: fake UI or macro    One fact, NUMBER boxed Pointing up
            step                                               

  12–18 s   Beat 2: comparison bars or  "X vs Y"               Reaction
            split screen                                       pose

  18–24 s   Beat 3: the reveal (big     The surprise fact      Shock /
            number or final state)                             shading eyes

  24–30 s   Fake Instagram comment or   Binary question or     Wave or
            share sheet                 "send this to          thumbs up
                                        [person]", final word  
                                        boxed                  
  -------------------------------------------------------------------------

-   ☐ Hook is 8–13 words and ends by 3.0 s

-   ☐ First caption word fully visible at frame 0 (no fade-in)

-   ☐ 3 different visuals in the first 3 s

-   ☐ Exploded labelled view by 1.5 s

-   ☐ Captions top-centre at about 18% from the top, word by word, grey
    to white, key word in a blue box with corner handles

-   ☐ Bottom 30% kept clear for the mascot and Instagram UI

-   ☐ One accent colour per scene on a dark or dusk base

-   ☐ One white UI scene to break the rhythm

-   ☐ Ends on a fake Instagram UI acting out one CTA

-   ☐ Topic is an everyday object or a famous person with stakes, not a
    dev tool

-   ☐ Post caption = hook question + one plug line + "Follow for more.",
    no hashtags
