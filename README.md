# The science of staying upright

How your body catches a fall, why aging makes it harder, and the mathematics that links the two: two animated films, six interactive demos, and a full write-up with proofs.

**[Open the site: films, demos and proofs](https://az9713.github.io/science-of-staying-upright/docs/)**

## Watch the films

Click a preview to play the film with sound.

### 1. The race to stay upright (2 min, for everyone)

[![The same push twice: a quick step catches the fall, a slow step does not](docs/previews/the-race-to-stay-upright.gif)](https://az9713.github.io/science-of-staying-upright/docs/#the-race-to-stay-upright)

No equations. An animated person acts out balance, the push, reaction time and the catching step.
[Play](https://az9713.github.io/science-of-staying-upright/docs/#the-race-to-stay-upright) · [Video file](docs/videos/the-race-to-stay-upright.mp4)

### 2. The physics of staying upright (6 min 9 s, for science students)

[![Deriving how the capture point moves, step by step](docs/previews/the-physics-of-staying-upright.gif)](https://az9713.github.io/science-of-staying-upright/docs/#the-physics-of-staying-upright)

The same story with symbols, derivations, the biology of muscle down to single molecules (from 2:46), and fall risk.
[Play](https://az9713.github.io/science-of-staying-upright/docs/#the-physics-of-staying-upright) · [Video file](docs/videos/the-physics-of-staying-upright.mp4)

## Read the science and the math

**[The science and math of staying upright](https://az9713.github.io/science-of-staying-upright/docs/science.html)** covers the physics, the physiology with sources, and complete proofs of every formula in the films.

**[Inside the muscle: the biology, from zero](https://az9713.github.io/science-of-staying-upright/docs/biology.html)** follows one push from nerve signal to single molecules and back to the foot. It is interactive and explains each term before using it.

[![A sarcomere, the smallest working link of muscle, pulling during a push](docs/previews/biology.png)](https://az9713.github.io/science-of-staying-upright/docs/biology.html)

## Try the demos

<table>
<tr><td width="33%" valign="top"><a href="https://az9713.github.io/science-of-staying-upright/docs/demos/capture-point.html"><img src="docs/previews/capture-point.png" alt="What is the capture point?"><br><b>What is the capture point?</b></a><br>Choose where the foot lands</td><td width="33%" valign="top"><a href="https://az9713.github.io/science-of-staying-upright/docs/demos/chase.html"><img src="docs/previews/chase.png" alt="Capture point vs. foot pressure"><br><b>Capture point vs. foot pressure</b></a><br>Scrub through a push</td><td width="33%" valign="top"><a href="https://az9713.github.io/science-of-staying-upright/docs/demos/push-recovery.html"><img src="docs/previews/push-recovery.png" alt="Push recovery lab"><br><b>Push recovery lab</b></a><br>Change delay, muscle and push size</td></tr>
<tr><td width="33%" valign="top"><a href="https://az9713.github.io/science-of-staying-upright/docs/demos/body-and-physics.html"><img src="docs/previews/body-and-physics.png" alt="The push, drawn on a body"><br><b>The push, drawn on a body</b></a><br>Any two deficits tip it</td><td width="33%" valign="top"><a href="https://az9713.github.io/science-of-staying-upright/docs/demos/fall-risk.html"><img src="docs/previews/fall-risk.png" alt="From body to fall risk"><br><b>From body to fall risk</b></a><br>Age each tissue separately</td><td width="33%" valign="top"><a href="https://az9713.github.io/science-of-staying-upright/docs/demos/cell-to-fall.html"><img src="docs/previews/cell-to-fall.png" alt="From chemistry to a fall"><br><b>From chemistry to a fall</b></a><br>Three routes, one page</td></tr>
</table>

## The model in one minute

Measure positions forward from the ankle. Let

- $x$ and $v$ be the position and velocity of the center of gravity (CG),
- $p$ be the foot pressure, the spot where the ground's push is centered,
- $h$ be the height of the CG, $g$ gravity, and $\omega=\sqrt{g/h}\approx 3.13$ per second the tipping rate.

A standing body is an upside-down pendulum:

$$\ddot x=\omega^2(x-p)$$

The **capture point** $\xi$ (ksi) is where the fall is heading. It always runs away from the foot pressure:

$$\xi=x+\frac{v}{\omega},\qquad \dot\xi=\omega(\xi-p)$$

Now add the body: $b$ is the distance from ankle to toe edge, $\tau$ the nerve delay, $T$ the time for muscle force to build, $L$ the step length and $t_s$ the swing time. The largest disturbances that the ankle and one step can catch are

$$\xi_{\text{ankle}}=b\,e^{-\omega\tau}\,\frac{1-e^{-\omega T}}{\omega T},\qquad \xi_{\text{step}}=(L+b)\,e^{-\omega(\tau+t_s)}$$

Finally add the world: $\lambda$ disturbances per year with typical size $s$, and sway noise $\sigma$:

$$\text{falls per year}=\lambda\,\exp\left(-\frac{\xi_{\text{step}}}{s}+\frac{\sigma^2}{2s^2}\right)$$

Delay sits in an exponent inside another exponent. That is why gradual aging can look like sudden unsteadiness.

## Run it yourself

View everything offline by cloning the repository and opening `docs/index.html` in a browser.

Check the math (needs only `numpy`):

```bash
python src/verify_model.py
```

It compares each formula with a simulation: the ankle limit, the delay threshold $\omega\tau<\sqrt2$, and fall risk over 4 million random disturbances.

Rebuild the films (needs [ffmpeg](https://ffmpeg.org), the [Inter](https://rsms.me/inter/) font and Latin Modern Math):

```bash
pip install -r src/requirements.txt
export INTER_DIR=/path/to/inter-otf-files
export MATH_FONT=/path/to/latinmodern-math.otf
src/build_films.sh
```

## What is here

| Path | Contents |
|---|---|
| `index.html` | Sends visitors of the site root to `docs/` |
| `docs/index.html` | Landing page with both films and all demos |
| `docs/science.html` | Physics, physiology and full proofs, in one self-contained file |
| `docs/biology.html` | How muscle works, from zero, with interactive figures |
| `docs/demos/` | Six interactive pages, no build step |
| `docs/videos/` | Both films, 1080p MP4 |
| `src/film_general.py`, `src/film_science.py` | Code that draws the films, frame by frame |
| `src/soundtrack_*.py` | Code that synthesizes the music |
| `src/verify_model.py` | Numerical checks of the math |

## Limits

This is a simplified teaching model: a point mass, constant CG height, small angles, one step. The numbers are illustrative, not measured from patients, and the multipliers are not a personal risk estimate. **Not medical advice.** If you have had a fall, or feel newly unsteady, see a clinician.

## Credits

The capture point was introduced in robotics by Pratt, Carff, Drakunov and Goswami (2006). The same quantity is known in human movement science as the extrapolated center of mass, from Hof, Gazendam and Sinke (2005). Physiology sources are listed on the science page. Equations on that page are typeset with [KaTeX](https://katex.org) (MIT License).

Films, demos and write-up made with Claude.
