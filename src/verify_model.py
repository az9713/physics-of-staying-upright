"""Numerical checks of every result proved in docs/science.html. Needs only numpy."""
import numpy as np
g, h = 9.81, 1.0
w = np.sqrt(g / h)

def ankle_limit(tau, T, b):
    return b * np.exp(-w * tau) * (1 - np.exp(-w * T)) / (w * T)

def recovers(xi0, tau, T, b, dt=2e-5):
    """Integrate xddot = w^2 (x - p) with the fastest allowed pressure; recovered if xi < b at full force."""
    x, v = 0.0, w * xi0
    for i in range(int((tau + T) / dt)):
        p = b * min(1.0, max(0.0, ((i + .5) * dt - tau) / T))
        v += w * w * (x - p) * dt
        x += v * dt
    return x + v / w < b

print(f"omega = {w:.3f} 1/s, doubling time = {np.log(2)/w:.3f} s")
print("\n1. Ankle limit: formula vs. simulation (cm)")
for tau, T in ((.15, .2), (.18, .2), (.15, .3), (.18, .3)):
    lo, hi = 0.0, 10.0
    for _ in range(18):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if recovers(mid, tau, T, 10.0) else (lo, mid)
    print(f"   tau={tau:.2f} T={T:.2f}  formula {ankle_limit(tau,T,10):.3f}  simulated {lo:.3f}")

def cheb(n):
    x = np.cos(np.pi * np.arange(n + 1) / n); c = np.r_[2, np.ones(n - 1), 2] * (-1.0) ** np.arange(n + 1)
    X = np.tile(x, (n + 1, 1)).T; D = np.outer(c, 1 / c) / (X - X.T + np.eye(n + 1))
    return D - np.diag(D.sum(axis=1))

def rightmost(kp, kd, a, n=24):
    """Largest real part of the roots for delay a = w*tau (time in units of 1/w, gains in w^2 and w)."""
    D = np.kron(cheb(n) * 2 / a, np.eye(2))
    D[:2] = 0; D[:2, :2] = [[0, 1], [1, 0]]; D[:2, -2:] = [[0, 0], [-kp, -kd]]
    return np.linalg.eigvals(D).real.max()

print("\n2. Delay threshold w*tau = sqrt(2) = 1.4142: best (most negative) growth rate found near Kp = w^2, Kd = w^2 tau")
for a in (1.0, 1.3, 1.40, 1.41, 1.42, 1.45, 1.6):
    best = min(rightmost(1 + e, a * (1 + f), a) for e in np.r_[1e-6, 1e-5, 1e-4, 1e-3, .01, .03, .1, .2] for f in np.r_[np.linspace(0, .01, 15), np.linspace(.01, .5, 50)])
    print(f"   w*tau={a:.2f}  rate {best:+.5f}  {'stable' if best < 0 else 'unstable'}")

def body(fs=1, fn=1, fm=1, ff=1, extra=0):
    tau = .040 / fs + .110 / fn; ts = .35 * fm ** (-1 / 3); b = 10 * ff
    step = (60 + b) * np.exp(-w * (tau + extra + ts)); sig = .5 * fs ** -.5 * np.exp(4.9 * (tau - .15))
    return step, sig
def share(step, sig, s=2.5): return np.exp(-step / s + sig ** 2 / (2 * s * s))

print("\n3. Fall risk: closed form vs. 4 million random disturbances")
rng = np.random.default_rng(1); N = 4_000_000; base = share(*body())
cases = {"all 100%": {}, "senses 70%": dict(fs=.7), "nerves 70%": dict(fn=.7), "muscle 70%": dict(fm=.7), "foot 70%": dict(ff=.7),
         "+100 ms": dict(extra=.1), "all 70%": dict(fs=.7, fn=.7, fm=.7, ff=.7), "all 70% +100 ms": dict(fs=.7, fn=.7, fm=.7, ff=.7, extra=.1)}
for name, k in cases.items():
    st, sg = body(**k); mc = (rng.exponential(2.5, N) + rng.normal(0, sg, N) > st).mean()
    print(f"   {name:16s} step limit {st:5.1f} cm  formula {share(st,sg):.5f}  simulated {mc:.5f}  x{share(st,sg)/base:.1f}")
st, sg = body(); st2 = st * np.exp(-w * .01)
print(f"\n10 ms more delay: step limit x{np.exp(-w*.01):.3f}, falls x{share(st2,sg)/share(st,sg):.2f}")
