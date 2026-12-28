"""MIRCHI cast: mongoose, bear, blackbuck, camel, cart, box, mango, chick."""
from core import *
CRIM = np.array((.62, .022, .008))

def eye(parent, loc, r, m, yaw, lidcol, lidang=1.12):
    n = Node(parent, loc); e = Node(n); s = Node(e, sc=r); s.add(obj("eye", mesh_np("eye", _sph()[0], _sph()[1]), m))
    n.rest_yaw = yaw
    # eyelid: half sphere hinged at the back
    v, f = _sph(); keep = [q for q in f if all(v[i][2] > -.02 for i in q)]
    me = mesh_np("lid", np.array(v) * r * 1.1, keep); paint(me, flat(lidcol)); lid = Node(n); lid.add(obj("lid", me, mat_attr()))
    lo = Node(n); me2 = mesh_np("lid2", np.array(v) * r * 1.07, keep); paint(me2, flat(np.array(lidcol) * .8)); lo.add(obj("lid2", me2, mat_attr()))
    return dict(n=n, e=e, lid=lid, lo=lo, yaw=yaw)
_S = None
def _sph():
    global _S
    if _S is None:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1); _S = ([v.co[:] for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return _S
def turban(parent, loc, r, col, name, tilt=0, tail=True, k=1.):
    m = mat("turb" + name, col, .85, bump=.35, scale=9 / r * .12, stretch=(1, 1, 5), vary=.35)
    n = Node(parent, loc, E(0, tilt, 0)); n.rest_rot = n.rot.copy(); parts = []
    for i in range(7):
        z = i * r * .17; rr = r * (1.0 + .16 * math.sin(i / 6 * pi * .95)) * (1 - .055 * i); a = (14 if i % 2 else -13) * (1 - i * .05); p = i * 2.1
        pts = []
        for j in range(44):
            t = 2 * pi * j / 44; x, y = math.cos(t) * rr, math.sin(t) * rr * .94
            pts.append((x, y, z + math.tan(math.radians(a)) * (x * math.cos(p) + y * math.sin(p)) * .75 + r * .025 * math.sin(3 * t + i)))
        parts.append(tube(pts, r * .235, 12, True))
    v = ball((0, 0, r * .72), (r * .92, r * .88, r * .62)); parts.append(mesh_np("c", v, _if_()))
    n.add(obj("turban", join(parts), m)); seg = []
    if tail:   # loose cloth end, three linked pieces
        p = n; l = (-r * 1.0, 0, r * .25)
        for i in range(4):
            q = Node(p, l); pts = [(-r * .55 * t * k, 0, -r * .05 * t) for t in np.linspace(0, 1.12, 6)]; me = tube(pts, [r * (.17 + .035 * i + .035 * t) for t in np.linspace(0, 1, 6)], 10, flat=.28); q.add(obj("tt", me, m)); seg.append(q); p = q; l = (-r * .55 * k, 0, -r * .05)
    return n, seg
def _if_():
    from core import _if; return _if

class Biped:
    """Forward +X, up +Z, feet at z=0. Bones of the limbs run along local -Z."""
    def __init__(s, kind, dust=0.):
        s.kind = kind; s.root = Node(); s.hips = None
        (s.mongoose if kind == "hero" else s.bear)(dust)
    def base(s, hipz, chest, neck, head, sh, ua, la, hp, ul, ll):
        s.hips = Node(s.root, (0, 0, hipz)); s.chest = Node(s.hips, chest); s.neck = Node(s.chest, neck); s.head = Node(s.neck, head)
        s.arm = {}; s.leg = {}; s.L = (ua, la, ul, ll); s.ovr = []
        for k, y in (("L", 1), ("R", -1)):
            a = Node(s.chest, (sh[0], sh[1] * y, sh[2])); b = Node(a, (0, 0, -ua)); c = Node(b, (0, 0, -la)); s.arm[k] = (a, b, c)
            a = Node(s.hips, (hp[0], hp[1] * y, hp[2])); b = Node(a, (0, 0, -ul)); c = Node(b, (0, 0, -ll)); s.leg[k] = (a, b, c)
    def skin(s, node, me, col, n, ln, **k):
        paint(me, col); node.add(obj("skin", me, mat_attr()), fur(me, n, ln, col, **k)); return me
    def rest(s):
        for q in [s.hips, s.chest, s.neck, s.head, *sum(s.arm.values(), ()), *sum(s.leg.values(), ()), *s.tail]: q.reset()
    def reach(s, k, target, pole=None, hand=None):
        a, b, c = s.arm[k]; y = 1 if k == "L" else -1; W = s.chest.world().to_quaternion()
        ik(a, b, s.L[0], s.L[1], target, pole if pole is not None else W @ V(-.5, y * .9, -.5)); c.rot = hand or Quaternion()
    def step(s, k, target, pole=None, foot=None):
        a, b, c = s.leg[k]; W = s.hips.world().to_quaternion(); ik(a, b, s.L[2], s.L[3], target, pole if pole is not None else W @ V(1, 0, .15))
        # foot stays level with the hips' heading
        w = b.world(); F = foot or s.root.world().to_quaternion(); c.ovr = Matrix.LocRotScale(w @ V(0, 0, -s.L[3]), F, w.to_scale())
    def face(s, lid=.15, tilt=0., low=0., look=(0, 0), wide=0.):
        """lid 0 open..1 shut, tilt>0 angry, look = (yaw, pitch) degrees."""
        for i, e in enumerate(s.eyes):
            y = 1 if i == 0 else -1; e["n"].rot = E(0, 0, e["yaw"] * y); e["n"].sc = 1 + wide
            e["e"].rot = E(0, look[1], look[0] - e["yaw"] * y * .55)
            e["lid"].rot = E(tilt * y, 0, 0) @ E(0, lerp(-62, 26, lid), 0); e["lo"].rot = E(180, 0, 0) @ E(0, lerp(-66, 10, low if lid < .9 else 1), 0)
    def wag(s, t, amp=12, sp=2.2, lift=10, base=0):
        for i, q in enumerate(s.tail): q.rot = E(0, (base if i == 0 else lift / 2) + amp * .5 * math.sin(t * sp * 5 - i * .7), amp * math.sin(t * sp * 3.1 - i * .6))
    def flap(s, t, sp=1., droop=0.):
        for i, q in enumerate(s.tt): q.rot = E(0, -droop * (30 if i == 0 else 14) + 11 * math.sin(t * 17 * sp - i * 1.1), 13 * math.sin(t * 13 * sp - i * .9))

    def mongoose(s, dust):
        s.base(.33, (.0, 0, .10), (.02, 0, .235), (.015, 0, .045), (.01, .085, .215), .16, .15, (0, .06, .0), .165, .15)
        d = lambda c, P, k=1: lerp(c, CRIM[None] * 1., np.clip(dust * k * (.75 + .5 * noise(P[:, 0] * 14, P[:, 1] * 14, P[:, 2] * 14)), 0, 1)[:, None])
        def gz(P):  # grizzled ticking
            n = noise(P[:, 0] * 160, P[:, 1] * 160, P[:, 2] * 160)[:, None]; return lerp(np.array([[.30, .165, .07]]), np.array([[.62, .43, .22]]), npsm(-.45, .5, n))
        def body(P, N): c = gz(P); w = npsm(.35, .95, N[:, 0])[:, None]; return d(lerp(c, np.array([[.72, .55, .36]]), w), P)
        T = blob([ball((0, 0, .0), (.092, .094, .10)), ball((.005, 0, .10), (.086, .088, .11)), ball((.005, 0, .21), (.086, .094, .10)), ball((.012, 0, .30), (.055, .058, .08))], .009, 8)
        xform(T, (0, 0, 0)); cov = lambda P, N: (P[:, 2] < .10) | (P[:, 2] > .285) | ((np.abs(P[:, 1]) < .02 + .13 * (P[:, 2] - .08)) & (N[:, 0] > 0))
        s.skin(s.hips, T, body, 15000, .034, comb=(-.25, 0, -.9), rad=.0011, mask=cov)
        lea = mat("vest", (.20, .075, .028), .55, bump=.5, scale=60, vary=.5)
        vest = [((0, 0, .095), (0, 0, -1)), ((0, 0, .292), (0, 0, 1))]; halves = []
        for y in (1, -1): halves.append(shell(T, vest + [((0, y * .012, .08), (0, -y, .16))], .013, .007))
        s.hips.add(obj("vest", join(halves), lea))
        for y in (1, -1):
            for i in range(3): s.hips.add(obj("btn", mesh_np("b", ball((.108 - .004 * i, y * (.032 + .012 * i), .135 + .05 * i), (.004, .009, .009)), _if_()), mat("brass", (.8, .5, .16), .28, 1)))
        s.hips.add(obj("belt", shell(T, [((0, 0, .045), (0, 0, -1)), ((0, 0, .082), (0, 0, 1))], .010, .006), mat("belt", (.07, .03, .015), .5, bump=.3)))
        s.hips.add(obj("bk", box((.012, .036, .036), .004, (.112, 0, .063)), mat("brass")))
        # head: long wedge
        H = blob([ball((-.012, 0, .035), (.088, .080, .074)), ball((.045, 0, .018), (.070, .058, .053)), *limb([(.06, 0, .006), (.158, 0, -.008)], [.044, .0225]), ball((.03, .046, .0), .038), ball((.03, -.046, .0), .038), ball((.07, 0, -.03), (.06, .026, .015))], .0065, 5)
        def hc(P, N):
            c = gz(P); u = npsm(.0, .8, -N[:, 2])[:, None]; c = lerp(c, np.array([[.74, .58, .40]]), u); m = (npsm(.03, .0, np.abs(P[:, 2] - .035)) * npsm(.0, .05, P[:, 0]) * npsm(.0, .03, np.abs(P[:, 1])) * .55)[:, None]
            c = lerp(c, np.array([[.13, .065, .035]]), m); s1 = npsm(.10, .155, P[:, 0])[:, None]; return d(lerp(c, np.array([[.36, .19, .13]]), s1 * .7), P)
        ey = np.array([(.066, .0485, .040), (.066, -.0485, .040)])
        ok = lambda P, N: (np.linalg.norm(P[:, None] - ey[None], axis=2).min(1) > .0245) & ~((P[:, 0] > .165) & (np.abs(P[:, 1]) < .015)) & (P[:, 2] < .088)
        s.skin(s.head, H, hc, 17000, lambda P, N: lerp(.026, .007, npsm(.02, .13, P[:, 0])), comb=(-1., 0, -.15), lift=.35, rad=.0008, mask=ok, rough=.14)
        s.head.add(obj("nose", mesh_np("n", ball((.178, 0, -.001), (.012, .0145, .011)), _if_()), mat("nose", (.42, .13, .11), .3, coat=.6)))
        dark = mat("dark", (.02, .012, .01), .5)
        for y in (1, -1):
            s.head.add(obj("mouth", tube([(.170, .001 * y, -.018), (.145, .014 * y, -.024), (.115, .026 * y, -.021), (.092, .036 * y, -.014)], [.0014, .002, .002, .0008], 6), dark))
            for i in range(5): a = (i - 2) * .22; s.head.add(obj("wh", tube([(.15, .016 * y, -.006), (.14, (.055) * y, -.006 + a * .05), (.115, .10 * y, -.012 + a * .13)], [.0007, .0006, .0002], 5), mat("wh", (.75, .7, .6), .4)))
        s.ears = []
        for y in (1, -1):
            n = Node(s.head, (-.020, .075 * y, .060)); b = [ball((0, 0, .008), (.012, .030, .032), E(0, 0, 25 * y))]; me = blob(b, .005, 3)
            c = (lambda P, N: d(np.where((N[:, 0:1] > .35), np.array([[.55, .27, .2]]), np.array([[.34, .19, .09]])), P)); s.skin(n, me, c, 1400, .012, rad=.0008, comb=(-.3, 0, .6)); s.ears.append(n)
        em = mat_eye("eyeH", (.72, .30, .035), .40, .80, (.35, .22, .12)); lc = lerp(np.array((.30, .17, .085)), CRIM, dust * .8)
        s.eyes = [eye(s.head, (.058, .0445 * y, .040), .0265, em, 30, lc) for y in (1, -1)]
        s.tur, s.tt = turban(s.head, (-.016, 0, .083), .072, tuple(lerp(np.array((.012, .026, .115)), CRIM, dust * .10)), "H%.1f" % dust, -8)
        lc_ = lambda P, N: d(gz(P), P); pc = lambda P, N: d(lerp(gz(P), np.array([[.16, .085, .05]]), npsm(-.10, -.16, P[:, 2])[:, None]), P)
        for k in "LR":
            a, b, c = s.arm[k]; kw = dict(comb=(-.1, 0, -1), rad=.001)
            s.skin(a, blob(limb([(0, 0, 0), (0, 0, -.16)], [.036, .027]), .008), lc_, 3200, .022, **kw)
            s.skin(b, blob(limb([(0, 0, 0), (0, 0, -.13)], [.028, .021]), .007), pc, 2800, .018, **kw)
            pw = [ball((.004, 0, -.012), (.017, .023, .022))]
            for i in range(4): pw += limb([(.004, (i - 1.5) * .0115, -.022), (.010, (i - 1.5) * .0145, -.046)], [.0075, .0055], 4)
            pw += limb([(.010, (.017 if k == "R" else -.017), -.008), (.022, (.024 if k == "R" else -.024), -.022)], [.007, .005], 4)
            s.skin(c, blob(pw, .0036, 3), lambda P, N: d(np.tile([.17, .09, .055], (len(P), 1)), P), 1500, .006, rad=.0007, comb=(0, 0, -1))
            for i in range(4): c.add(obj("claw", tube([(.011, (i - 1.5) * .0148, -.047), (.016, (i - 1.5) * .0152, -.058), (.024, (i - 1.5) * .0155, -.064)], [.003, .0022, .0004], 6), mat("clawH", (.10, .07, .05), .3)))
            a, b, c = s.leg[k]
            s.skin(a, blob([ball((0, 0, -.02), (.055, .043, .06)), *limb([(0, 0, -.03), (0, 0, -.165)], [.05, .032])], .009), lc_, 4000, .026, **kw)
            s.skin(b, blob(limb([(0, 0, 0), (0, 0, -.14)], [.032, .021]), .007), pc, 2600, .017, **kw)
            s.skin(c, blob([ball((.028, 0, -.005), (.055, .026, .017)), *[ball((.074, (i - 1) * .017, -.008), (.018, .010, .011)) for i in range(3)]], .006, 3), lambda P, N: d(np.tile([.17, .09, .055], (len(P), 1)), P), 1500, .008, rad=.0008, comb=(1, 0, 0))
        s.tail = []; p = s.hips; l = (-.075, 0, -.02)
        for i in range(8):
            q = Node(p, l); r0, r1 = lerp(.036, .017, i / 8), lerp(.036, .017, (i + 1) / 8)
            tc = lambda P, N, i=i: d(gz(P) * (1 - .06 * i), P)
            s.skin(q, blob(limb([(0, 0, 0), (-.075, 0, 0)], [r0, r1], 6), .008, 3), tc, 2600, .058 if i < 6 else .066, comb=(-1.3, 0, 0), lift=.6, rad=.0011); s.tail.append(q); p = q; l = (-.075, 0, 0)
        s.face()
    def bear(s, dust):
        s.base(.92, (0, 0, .32), (.10, 0, .74), (.06, 0, .10), (.02, .43, .56), .50, .48, (0, .24, -.02), .45, .40)
        blk = np.array([[.050, .038, .032]])
        def body(P, N):
            c = blk * (1 + .8 * noise(P[:, 0] * 9, P[:, 1] * 9, P[:, 2] * 9)[:, None])
            v = np.abs((P[:, 2] - .62) - np.abs(P[:, 1]) * 1.05); m = (npsm(.085, .05, v) * (P[:, 0] > .1) * (np.abs(P[:, 1]) < .28))[:, None]; return lerp(c, np.array([[.74, .60, .40]]), m)
        T = blob([ball((.04, 0, .02), (.44, .46, .42)), ball((.07, 0, .32), (.46, .47, .42)), ball((.03, 0, .68), (.36, .46, .34)), ball((.02, 0, .95), (.24, .27, .24))], .035, 10)
        cov = lambda P, N: ~((np.abs(P[:, 1]) > .30 - .1 * (P[:, 2] - .5)) & (P[:, 2] > .2) & (P[:, 2] < .92)) | (P[:, 0] > .30)
        s.skin(s.hips, T, body, 30000, lambda P, N: lerp(.13, .19, npsm(.5, .95, P[:, 2])), comb=(-.1, 0, -1.), lift=.5, rad=.0042, mask=lambda P, N: cov(P, N) | (N[:, 0] > .75), rough=.3)
        wool = mat("wool", (.085, .055, .04), .95, bump=.7, scale=24, vary=.5)
        s.hips.add(obj("vest", join([shell(T, [((0, 0, .16), (0, 0, -1)), ((0, 0, .90), (0, 0, 1)), ((0, y * .27, .5), (0, -y, .10))], .09, .03) for y in (1, -1)] + [shell(T, [((0, 0, .16), (0, 0, -1)), ((0, 0, .95), (0, 0, 1)), ((-.05, 0, 0), (1, 0, 0))], .09, .03)]), wool))
        nb = V(0, .62, .78).normalized(); lea = mat("bando", (.19, .075, .03), .45, bump=.5, scale=30, vary=.4); mid = V(0, 0, .48)
        s.hips.add(obj("bando", shell(T, [(mid + nb * .055, nb), (mid - nb * .055, -nb)], .125, .022), lea))
        # brass shells along the front of the strap
        along = nb.cross(V(1, 0, 0)).normalized()
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromPolygons([v.co for v in T.vertices], [p.vertices[:] for p in T.polygons])
        for i in range(-4, 5):
            p = mid + along * i * .085; h = bvh.ray_cast(V(2, p.y, p.z), V(-1, 0, 0))
            if h[0]:
                q = h[0] + h[1] * .165; s.hips.add(obj("shellb", tube([q - nb * .05, q + nb * .035, q + nb * .055], [.021, .021, .006], 10), mat("brass", (.8, .5, .16), .28, 1)))
        H = blob([ball((-.04, 0, .07), (.27, .275, .25)), ball((.05, 0, .11), (.22, .24, .17)), *limb([(.14, 0, .0), (.40, 0, -.055)], [.165, .098]), ball((.42, 0, -.045), (.075, .088, .07)), ball((.06, .15, -.02), .15), ball((.06, -.15, -.02), .15), ball((.20, .10, .15), (.10, .09, .055)), ball((.20, -.10, .15), (.10, .09, .055))], .02, 5)
        def hc(P, N):
            c = blk * (1 + .5 * noise(P[:, 0] * 14, P[:, 1] * 14, P[:, 2] * 14)[:, None]); m = npsm(.155, .27, P[:, 0] - .35 * np.maximum(0, P[:, 2] - .06))[:, None]; return lerp(c, np.array([[.50, .385, .27]]), m)
        ey = np.array([(.245, .108, .105), (.245, -.108, .105)])
        ok = lambda P, N: (np.linalg.norm(P[:, None] - ey[None], axis=2).min(1) > .078) & (P[:, 0] < .46) & (P[:, 2] < .27)
        s.skin(s.head, H, hc, 24000, lambda P, N: lerp(lerp(.09, .17, npsm(0, -.25, P[:, 0])), .017, npsm(.12, .27, P[:, 0])), comb=(-1, 0, -.35), lift=.45, rad=.0028, mask=ok, rough=.2)
        s.head.add(obj("nose", blob([ball((.492, 0, -.012), (.034, .062, .042)), ball((.48, .03, -.022), .034), ball((.48, -.03, -.022), .034)], .009, 3), mat("bnose", (.018, .014, .014), .22, bump=.4, scale=60, coat=.5)))
        # jaw on its own hinge
        s.jaw = Node(s.head, (.10, 0, -.10)); J = blob(limb([(.0, 0, -.025), (.30, 0, -.045)], [.10, .058]), .014, 4)
        s.skin(s.jaw, J, lambda P, N: lerp(blk, np.array([[.36, .27, .19]]), npsm(.05, .16, P[:, 0])[:, None]), 6000, .03, comb=(-1, 0, -.4), rad=.0022, lift=.4)
        ton = mat("tongue", (.42, .09, .09), .35); s.jaw.add(obj("tong", mesh_np("t", ball((.21, 0, .008), (.11, .040, .018)), _if_()), ton)); iv = mat("ivory", (.78, .68, .48), .35)
        for y in (1, -1):
            s.jaw.add(obj("th", tube([(.295, .036 * y, -.0), (.30, .038 * y, .035), (.292, .038 * y, .065)], [.014, .010, .002], 8), iv)); s.head.add(obj("th", tube([(.44, .055 * y, -.07), (.445, .058 * y, -.115), (.436, .058 * y, -.15)], [.017, .012, .002], 8), iv))
        s.head.add(obj("scar", tube([(.20, -.185, .235), (.26, -.175, .19), (.30, -.150, .03), (.27, -.165, -.05)], [.004, .010, .010, .003], 8), mat("scar", (.42, .17, .15), .5)))
        s.ears = []
        for y in (1, -1):
            n = Node(s.head, (-.08, .27 * y, .13)); me = blob([ball((0, .03 * y, .02), (.035, .095, .095))], .02, 2); s.skin(n, me, flat(blk[0]), 3000, .12, comb=(-.4, .5 * y, -.3), rad=.003); s.ears.append(n)
        em = mat_eye("eyeB", (.62, .20, .02), .36, .70, (.42, .30, .2)); s.eyes = [eye(s.head, (.222, .104 * y, .105), .076, em, 18, (.03, .02, .017)) for y in (1, -1)]
        s.tur, s.tt = turban(s.head, (-.04, 0, .25), .262, (.23, .006, .010), "B", -6, k=1.2)
        c0 = lambda P, N: blk * (1 + .8 * noise(P[:, 0] * 9, P[:, 1] * 9, P[:, 2] * 9)[:, None])
        for k in "LR":
            a, b, c = s.arm[k]; kw = dict(comb=(-.1, 0, -1), rad=.0042, rough=.3)
            s.skin(a, blob([ball((0, 0, -.02), .19), *limb([(0, 0, 0), (0, 0, -.5)], [.185, .13])], .03), c0, 8500, .13, **kw)
            s.skin(b, blob(limb([(0, 0, 0), (0, 0, -.45)], [.14, .115]), .028), c0, 8000, .13, **kw)
            pw = [ball((.01, 0, -.07), (.075, .125, .115))] + [ball((.03, (i - 2) * .052, -.165), (.045, .032, .05)) for i in range(5)]
            s.skin(c, blob(pw, .018, 3), c0, 3500, lambda P, N: lerp(.07, .02, npsm(-.05, -.15, P[:, 2])), comb=(0, 0, -1), rad=.003)
            for i in range(5): y = (i - 2) * .054; c.add(obj("claw", tube([(.04, y, -.19), (.055, y * 1.04, -.26), (.10, y * 1.06, -.325), (.155, y * 1.06, -.36)], [.021, .018, .012, .002], 8), iv))
            a, b, c = s.leg[k]
            s.skin(a, blob([ball((0, 0, -.05), (.22, .20, .22)), *limb([(0, 0, -.05), (0, 0, -.45)], [.21, .15])], .03), c0, 7000, .12, **kw)
            s.skin(b, blob(limb([(0, 0, 0), (0, 0, -.36)], [.155, .12]), .028), c0, 6000, .11, **kw)
            s.skin(c, blob([ball((.08, 0, -.0), (.20, .125, .075)), *[ball((.25, (i - 2) * .05, -.02), (.05, .03, .045)) for i in range(5)]], .02, 3), c0, 4000, .05, comb=(1, 0, -.2), rad=.003)
            for i in range(5): y = (i - 2) * .05; c.add(obj("claw", tube([(.28, y, -.015), (.34, y, -.025), (.39, y, -.06)], [.016, .011, .002], 8), iv))
        s.tail = []; s.face()

class Quad:
    """Four-legged mount with a gallop cycle. Forward +X."""
    def __init__(s, kind):
        s.kind = kind; s.root = Node(); b = kind == "buck"
        if b: H, bl, w, UL, LL = .80, .36, .085, .36, .40
        else: H, bl, w, UL, LL = 1.75, .62, .20, .80, .85
        s.H, s.UL, s.LL = H, UL, LL; s.body = Node(s.root, (0, 0, H)); s.legs = []
        if b:
            brown, wht = np.array([[.10, .042, .02]]), np.array([[.80, .74, .64]])
            col = lambda P, N: lerp(brown * (1 + .5 * noise(P[:, 0] * 8, P[:, 1] * 8, P[:, 2] * 8)[:, None]), wht, npsm(-.055, -.10, P[:, 2] + .02 * noise(P[:, 0] * 20, P[:, 1] * 20))[:, None])
            T = blob([ball((.30, 0, .02), (.19, .135, .185)), ball((.05, 0, .0), (.28, .135, .16)), ball((-.28, 0, .03), (.20, .135, .165)), *limb([(.34, 0, .08), (.45, 0, .20)], [.13, .085])], .018, 6); n, ln, rd = 26000, .020, .0013
        else:
            tan = np.array([[.46, .27, .125]]); col = lambda P, N: tan * (1 + .35 * noise(P[:, 0] * 4, P[:, 1] * 4, P[:, 2] * 4)[:, None]) * (1 - .45 * npsm(.35, .75, P[:, 2]))[:, None]
            T = blob([ball((.50, 0, 0), (.38, .30, .42)), ball((0, 0, -.02), (.62, .34, .40)), ball((-.55, 0, .02), (.36, .29, .36)), ball((-.02, 0, .36), (.36, .20, .30)), ball((-.02, 0, .56), (.20, .13, .17)), *limb([(.62, 0, .02), (.92, 0, -.02)], [.27, .19])], .04, 7); n, ln, rd = 26000, lambda P, N: lerp(.045, .14, npsm(.4, .7, P[:, 2])), .0032
        s.put(s.body, T, col, n, ln, comb=(-1, 0, -.4), rad=rd)
        s.neck = Node(s.body, (.42, 0, .17) if b else (.86, 0, -.02)); s.neck2 = Node(s.neck, (.10, 0, .13) if b else (.42, 0, .22)); s.head = Node(s.neck2, (.06, 0, .12) if b else (.12, 0, .72))
        kw = dict(comb=(-.4, 0, -1), rad=rd)
        if b:
            s.put(s.neck, blob(limb([(0, 0, 0), (.10, 0, .13)], [.10, .078]), .014), col0 := (lambda P, N: brown * (1 + .5 * noise(P[:, 0] * 9, P[:, 1] * 9)[:, None])), 6000, .022, **kw)
            s.put(s.neck2, blob(limb([(0, 0, 0), (.06, 0, .12)], [.080, .062]), .012), col0, 5000, .020, **kw)
            Hm = blob([ball((0, 0, .02), (.082, .062, .07)), *limb([(.03, 0, .01), (.20, 0, -.055)], [.056, .031]), ball((.21, 0, -.058), (.03, .028, .028))], .009, 4)
            ey = np.array([(.052, .052, .03), (.052, -.052, .03)])
            def hc(P, N):
                d = np.linalg.norm((P[:, None] - ey[None]) * np.array([.9, 1, 1]), axis=2).min(1); w = np.maximum(npsm(.041, .032, d), npsm(.03, .012, np.abs(P[:, 2] + .085)) * (P[:, 0] > .05))[:, None]; return lerp(brown, wht, w)
            s.put(s.head, Hm, hc, 9000, .010, comb=(-1, 0, -.1), rad=.0009, mask=lambda P, N: np.linalg.norm(P[:, None] - ey[None], axis=2).min(1) > .021)
            s.head.add(obj("nose", mesh_np("n", ball((.232, 0, -.052), (.012, .020, .016)), _if_()), mat("bnose", (.018, .014, .014), .22)))
            hm = mat("horn", (.055, .04, .03), .5, bump=.2, scale=30)
            for y in (1, -1):
                p, r = [], []
                for i in range(130):
                    t = i / 129; a = t * 2 * pi * 2.6; R = .030 * (1 - .35 * t); p.append((-.02 - .20 * t + R * math.cos(a), y * (.028 + .15 * t) + R * math.sin(a) * y, .075 + .56 * t)); r.append((.019 * (1 - .72 * t)) * (1 + .13 * math.sin(i * 1.15)))
                s.head.add(obj("horn", tube(p, r, 10), hm))
            ears, eyR, eyL, mm = (-.03, .060, .055), .023, (.050, .046, .03), mat_eye("eyeQ", (.10, .045, .02), .55, .9, (.05, .03, .02)); es = (.016, .075, .032)
        else:
            c1 = lambda P, N: tan * (1 + .3 * noise(P[:, 0] * 6, P[:, 1] * 6, P[:, 2] * 6)[:, None])
            s.put(s.neck, blob([*limb([(-.05, 0, 0), (.25, 0, -.02), (.42, 0, .22)], [.21, .17, .145])], .03), c1, 9000, .07, **kw)
            s.put(s.neck2, blob(limb([(0, 0, 0), (.08, 0, .40), (.12, 0, .72)], [.147, .12, .105]), .028), c1, 9000, lambda P, N: np.where(N[:, 0] > .2, .11, .045), **kw)
            Hm = blob([ball((0, 0, .05), (.17, .125, .13)), *limb([(.08, 0, .03), (.42, 0, -.07)], [.115, .078]), ball((.44, 0, -.06), (.085, .080, .07)), ball((.42, 0, -.135), (.075, .06, .035)), ball((.07, .07, .12), .05), ball((.07, -.07, .12), .05)], .018, 4)
            ey = np.array([(.10, .108, .10), (.10, -.108, .10)])
            s.put(s.head, Hm, c1, 9000, .022, comb=(-1, 0, -.1), rad=.002, mask=lambda P, N: np.linalg.norm(P[:, None] - ey[None], axis=2).min(1) > .04)
            red = mat("rope", (.45, .03, .03), .8, bump=.5, scale=80)
            s.head.add(obj("halter", tube([(.30, math.cos(a) * .118, -.03 + math.sin(a) * .125) for a in np.linspace(0, 2 * pi, 25)[:-1]], .014, 8, True), red))
            gold = mat("brass", (.8, .5, .16), .28, 1)
            for i in range(9):   # pompom necklace
                a = pi * (1.0 + i / 8); s.neck2.add(obj("pom", mesh_np("p", ball((.06 + .02 * abs(math.cos(a)) - .18 * math.sin(a) * .5, math.cos(a) * .16, .30 + .16 * math.sin(a)), .04), _if_()), red if i % 2 else gold))
            blanket = mat("blanket", (.42, .05, .05), .9, bump=.6, scale=14, stretch=(1, 6, 1), vary=.6, wave=True)
            s.body.add(obj("blk", shell(T, [((-.42, 0, 0), (-1, 0, 0)), ((.40, 0, 0), (1, 0, 0)), ((0, 0, -.05), (0, 0, -1)), ((0, 0, .40), (0, 0, 1))], .05, .02), blanket))
            ears, eyR, eyL, mm = (-.09, .10, .15), .045, (.095, .095, .10), mat_eye("eyeQ", (.10, .045, .02), .55, .9, (.05, .03, .02)); es = (.02, .05, .035)
        s.eyes = []
        for y in (1, -1):
            n = Node(s.head, ears); n.rest.y *= y; n.loc.y *= y; me = blob([ball((0, es[1] * .7 * y, .02), es, E(25 * y, 0, -25 * y))], es[0] * .5, 2); s.put(n, me, (lambda P, N: brown * 1.3) if b else (lambda P, N: tan), 900, .012 * (1 if b else 2), rad=rd * .7)
            s.eyes.append(eye(s.head, (eyL[0], eyL[1] * y, eyL[2]), eyR, mm, 68, (.12, .06, .03) if b else (.36, .21, .10)))
        hoof = mat("hoof", (.03, .022, .018), .4)
        for fx in (1, -1):
            for y in (1, -1):
                a = Node(s.body, (bl * fx * .92, w * y, -.06 if b else -.12)); l = Node(a, (0, 0, -UL)); r = (.075, .033, .026, .016) if b else (.17, .085, .075, .058)
                if fx < 0: r = (r[0] * 1.25, *r[1:])
                sock = (lambda P, N: lerp(brown, wht, npsm(-.1, .5, -N[:, 1] * y)[:, None])) if b else (lambda P, N: tan)
                s.put(a, blob(limb([(0, 0, .02), (0, 0, -UL * .5), (0, 0, -UL)], [r[0], lerp(r[0], r[1], .7), r[1]]), r[1] * .35), sock, 3500, .016 if b else .04, **kw)
                s.put(l, blob([*limb([(0, 0, 0), (0, 0, -LL * .5), (0, 0, -LL * .93)], [r[2], r[3], r[3] * .9]), ball((0, 0, -LL * .9), r[3] * 1.25)], r[3] * .42), sock, 2500, .012 if b else .03, **kw)
                l.add(obj("hoof", tube([(0, 0, -LL * .92), (r[3] * .4, 0, -LL)], [r[3] * 1.1, r[3] * (1.5 if b else 1.9)], 12), hoof)); s.legs.append((a, l, fx, y))
        s.tailn = Node(s.body, (-.46, 0, .12) if b else (-.88, 0, .15)); s.put(s.tailn, blob(limb([(0, 0, 0), (-.07, 0, -.12)] if b else [(0, 0, 0), (-.12, 0, -.45)], [.028, .014] if b else [.05, .03]), .009 if b else .02, 3), (lambda P, N: brown) if b else (lambda P, N: tan * .7), 1500, .05 if b else .1, comb=(-.3, 0, -1), rad=rd)
    def put(s, node, me, col, n, ln, **k): paint(me, col); node.add(obj("skin", me, mat_attr()), fur(me, n, ln, col, **k))
    def gallop(s, ph, amp=1., z=0.):
        """ph in cycles. Rotary gallop: hind pair pushes, then front pair."""
        w = 2 * pi * ph; s.body.loc = s.body.rest + V(0, 0, z + (.075 if s.kind == "buck" else .10) * math.sin(w * 1) * amp); s.body.rot = E(0, -7.5 * math.sin(w + 1.1) * amp, 0)
        for a, l, fx, y in s.legs:
            p = w + (0 if fx > 0 else 2.5) + (.45 if y > 0 else 0); sw = math.sin(p); up = max(0, math.cos(p))
            a.rot = E(0, -(44 * sw + (4 if fx > 0 else -8)) * amp, 0); k = (12 + 82 * up ** 1.3) * amp + 6; l.rot = E(0, k, 0) if fx > 0 else E(0, k * .9, 0)
        s.neck.rot = E(0, 9 * math.sin(w + 2.0) * amp + (14 if s.kind == "buck" else 6), 0); s.neck2.rot = E(0, 6 * math.sin(w + 1.6) * amp, 0); s.head.rot = E(0, -9 * math.sin(w + 1.5) * amp - (12 if s.kind == "buck" else 0), 0)
        s.tailn.rot = E(0, 40 + 18 * math.sin(w * 2), 14 * math.sin(w * 1.5)); s.look()
    def leap(s, k):
        """k 0 take-off .. 1 landing"""
        s.body.loc = s.body.rest.copy(); s.body.rot = E(0, lerp(-24, 20, k), 0)
        for a, l, fx, y in s.legs:
            if fx > 0: a.rot = E(0, lerp(-78, -48, smooth(.4, 1, k)) + 6 * y, 0); l.rot = E(0, lerp(118, 6, smooth(.3, .95, k)), 0)
            else: a.rot = E(0, lerp(52, 40, k) + 6 * y, 0); l.rot = E(0, lerp(4, 60, smooth(.3, 1, k)), 0)
        s.neck.rot = E(0, lerp(4, 22, k), 0); s.neck2.rot = E(0, 0, 0); s.head.rot = E(0, lerp(8, -18, k), 0); s.tailn.rot = E(0, 70, 0); s.look()
    def look(s, lid=.1, wide=0.):
        for i, e in enumerate(s.eyes): y = 1 if i == 0 else -1; e["n"].rot = E(0, 0, e["yaw"] * y); e["n"].sc = 1 + wide; e["lid"].rot = E(0, lerp(-55, 26, lid), 0); e["lo"].rot = E(180, 0, 0) @ E(0, -62, 0)

def sack_mesh(seed=0, r=.36, h=.62):
    n, m = 40, 28; th = np.linspace(0, 2 * pi, n); u = np.linspace(0, 1, m); TH, U = np.meshgrid(th, u, indexing="ij")
    prof = np.interp(U, [0, .04, .2, .5, .74, .83, .88, 1], [.0, .72, 1, 1.04, .72, .26, .24, .46]); z = np.interp(U, [0, .04, 1], [0, .0, 1]) * h
    w = 1 + .07 * np.sin(TH * 3 + seed) + .05 * np.sin(TH * 5 + U * 7 + seed) + .07 * np.sin(TH * 11) * (U > .7); x = np.cos(TH) * prof * r * w; y = np.sin(TH) * prof * r * w * .86
    me = grid_mesh("sack", x, y, z + .02 * np.sin(TH * 4 + seed) * (U > .1) * h); rope = tube([(math.cos(a) * r * .30, math.sin(a) * r * .27, h * .855) for a in np.linspace(0, 2 * pi, 20)[:-1]], r * .05, 8, True)
    return me, rope
def sack(parent, loc, rot=None, seed=0, sc=1., red=True):
    n = Node(parent, loc, rot, sc); a, b = sack_mesh(seed); m = mat("burlap", (.42, .27, .13), .95, bump=.8, scale=70, vary=.35); n.add(obj("sack", a, m), obj("rope", b, mat("rope2", (.18, .11, .05), .9, bump=.6, scale=60)))
    if red: n.add(obj("chil", mesh_np("c", ball((0, 0, .60), (.13, .12, .07)), _if_()), mat("chilli", tuple(CRIM), .95, bump=.8, scale=60, vary=.4)))
    return n
class Cart:
    """Deck top at z=1.0, deck x -1.5..1.5, y -.85..85. Box sits at the front right."""
    def __init__(s, sacks=True, broken=False):
        s.rails = []; s.root = Node(); s.body = Node(s.root); w = mat("wood", (.23, .115, .05), .75, bump=.9, scale=7, stretch=(1, 9, 9), vary=.65); w2 = mat("wood2", (.13, .06, .028), .7, bump=.8, scale=8, stretch=(1, 7, 7), vary=.5); iron = mat("iron", (.06, .055, .05), .5, .8, bump=.3)
        P = [box((3.0 + .04 * math.sin(i * 3), .165, .06), .012, (.02 * math.sin(i * 5), -.77 + i * .171, .97 + .004 * math.sin(i * 7))) for i in range(10)]; Q = [box((.12, 1.75, .12), .015, (x, 0, .88)) for x in (-1.2, 0, 1.2)] + [box((3.1, .1, .12), .015, (0, y, .80)) for y in (-.5, .5)]
        for y in (-.88, .88):
            for x in (-1.4, -.47, .47, 1.4): Q.append(box((.09, .08, .62), .012, (x, y, 1.24)))
            for z in (1.22, 1.46):
                if not (broken and y < 0): P.append(box((2.95, .045, .12), .012, (0, y * 1.02, z)))
                else:
                    for x, a in ((-1.475, -1), (1.475, 1)): n = Node(s.body, (x, y * 1.02, z)); n.add(obj("rail", box((1.47, .045, .12), .012, (-a * .735, 0, 0)), w)); s.rails.append((n, a))
        P += [box((.045, 1.7, .13), .012, (1.44, 0, z)) for z in (1.2, 1.42)]; s.body.add(obj("planks", join(P), w), obj("frame", join(Q), w2))
        s.body.add(obj("shaft", join([tube([(1.4, y, .85), (2.6, y * .9, .95), (4.2, y * .75, 1.28)], [.055, .05, .035], 10) for y in (-.62, .62)]), w2))
        s.seat = Node(s.body, (.98, 0, 1.0)); s.body.add(obj("seat", join([box((.55, 1.5, .08), .015, (.98, 0, 1.30)), box((.06, 1.4, .30), .01, (1.18, 0, 1.13)), box((.06, 1.4, .30), .01, (.78, 0, 1.13))]), w))
        s.wheels = []; R = .74; s.R = R
        for y in (-1.08, 1.08):
            n = Node(s.root, (-.15, y, R)); rim = tube([(math.cos(a) * (R - .05), 0, math.sin(a) * (R - .05)) for a in np.linspace(0, 2 * pi, 49)[:-1]], .055, 10, True)
            sp = [tube([(math.cos(a) * .08, 0, math.sin(a) * .08), (math.cos(a) * (R - .06), 0, math.sin(a) * (R - .06))], [.036, .027], 8) for a in np.linspace(0, 2 * pi, 13)[:-1]]; hub = tube([(0, -.13, 0), (0, .13, 0)], [.12, .12], 16)
            tyre = tube([(math.cos(a) * (R - .004), 0, math.sin(a) * (R - .004)) for a in np.linspace(0, 2 * pi, 49)[:-1]], .02, 6, True, flat=3.0); n.add(obj("wheel", join([rim, hub] + sp), w2), obj("tyre", tyre, iron)); s.wheels.append(n)
        s.root.add(obj("axle", tube([(-.15, -1.1, R), (-.15, 1.1, R)], .05, 10), iron)); s.sacks = []
        if sacks:
            for i, (x, y, z, sc) in enumerate([(-1.05, .45, 1.0, 1.0), (-1.05, -.42, 1.0, .95), (-.35, .52, 1.0, 1.02), (-.70, .05, 1.0, .9)]): s.sacks.append(sack(s.body, (x, y, z), E(5 * math.sin(i * 9), 6 * math.cos(i * 5), i * 70), i, sc))
        s.box = Box(s.body, (.18, -.32, 1.0), E(0, 0, 0))
    def drive(s, x, t, bump=1.):
        s.root.loc = V(x, 0, 0); s.body.loc = V(0, 0, .035 * bump * (math.sin(t * 23) * .6 + math.sin(t * 37) * .4)); s.body.rot = E(1.3 * bump * math.sin(t * 19), 1.1 * bump * math.sin(t * 27 + 1), 0)
        for w in s.wheels: w.rot = E(0, math.degrees(x / s.R), 0)
class Box:
    def __init__(s, parent, loc, rot=None):
        s.n = Node(parent, loc, rot); w = mat("boxwood", (.20, .075, .03), .55, bump=.7, scale=9, stretch=(1, 7, 7), vary=.5, coat=.2); iron = mat("iron", (.06, .055, .05), .5, .8, bump=.3); br = mat("brass", (.8, .5, .16), .28, 1); X, Y, Hh = .52, .40, .28
        s.n.add(obj("b", join([box((X, .035, Hh), .006, (0, y * (Y / 2 - .017), Hh / 2)) for y in (1, -1)] + [box((.035, Y - .07, Hh), .006, (x * (X / 2 - .017), 0, Hh / 2)) for x in (1, -1)] + [box((X, Y, .03), .006, (0, 0, .015))]), w))
        s.n.add(obj("bi", join([box((.045, Y + .02, Hh + .01), .004, (x, 0, Hh / 2 - .002)) for x in ()] + [box((.05, .012, Hh), .003, (x, y * (Y / 2 + .004), Hh / 2)) for x in (-.18, .18) for y in (1, -1)] + [box((.012, .05, Hh), .003, (x * (X / 2 + .004), y, Hh / 2)) for x in (1, -1) for y in (-.12, .12)]), iron))
        s.lid = Node(s.n, (-X / 2, 0, Hh)); L = [box((X, Y, .035), .006, (X / 2, 0, .018))]; s.lid.add(obj("l", join(L), w), obj("li", join([box((X + .015, .05, .045), .004, (X / 2, y, .02)) for y in (-.12, .12)]), iron), obj("lk", box((.02, .08, .10), .006, (X + .006, 0, -.02)), br))
        rng = np.random.default_rng(3); st = []
        for i in range(420):
            a = rng.uniform(0, 6.28); p = np.array([rng.uniform(-.22, .22), rng.uniform(-.16, .16), rng.uniform(.07, .125)]); d = np.array([math.cos(a), math.sin(a), rng.uniform(-.25, .35)]) * .055
            q = p + d; q[0] = np.clip(q[0], -.235, .235); q[1] = np.clip(q[1], -.175, .175); st.append(tube([p - d * .5, p + d * .2 + [0, 0, .012], q], .0028, 5))
        s.n.add(obj("straw", join(st), mat("straw", (.62, .42, .14), .7, vary=.3, scale=8)), obj("sb", box((.47, .35, .08), 0, (0, 0, .06)), mat("strawb", (.22, .13, .04), .9)))
        s.glow = Node(s.n, (0, 0, .20))
def mango_pts(v):
    v = np.array(v, float); x = v[:, 0].copy(); v[:, 0] *= 1.28; v[:, 1] *= .90; v[:, 2] = v[:, 2] * (1.0 - .10 * x) + .16 * x * x * np.sign(.4) - .10; v[:, 2] += .10 * np.exp(-((x + .8) ** 2) / .06); return v
class Mango:
    def __init__(s, parent, loc, r=.088, split=False):
        s.n = Node(parent, loc); g = mat("gold", (1.0, .50, .06), .27, 1, bump=.05, scale=14, emit=.10); v, f = _sph(); v = np.array(v); s.r = r
        if not split:
            s.n.add(obj("mango", mesh_np("m", mango_pts(v) * r, f), g)); s.halves = []
        else:
            s.halves = []
            for up in (1, -1):
                bm = bmesh.new(); bm.from_mesh(mesh_np("m", v, f))
                bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
                for q in bm.verts: q.co.normalize()
                zig = lambda a: .16 + .15 * (abs((a * 9 / (2 * pi)) % 1 - .5) * 4 - 1)
                bmesh.ops.delete(bm, geom=[p for p in bm.faces if (p.calc_center_median().z - zig(math.atan2(p.calc_center_median().y, p.calc_center_median().x))) * up < 0], context="FACES")
                me = bpy.data.meshes.new("h"); bm.to_mesh(me); bm.free(); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); me.vertices.foreach_set("co", (mango_pts(co.reshape(-1, 3)) * r).ravel()); me.update()
                o = obj("tmp", me); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = r * .06; me = evaluated(o); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); h = Node(s.n); h.add(obj("half", me, g)); s.halves.append(h)
        s.st = obj("stem", tube([(-r * 1.15, 0, r * .30), (-r * 1.25, 0, r * .45), (-r * 1.22, 0, r * .62)], [r * .07, r * .055, r * .06], 8), mat("stem", (.16, .09, .03), .8)); (s.halves[0] if s.halves else s.n).add(s.st)
class Chick:
    """Fluffy gold chick with a peacock crest. About .1 tall."""
    def __init__(s, parent, loc):
        s.n = Node(parent, loc); G = np.array([[.95, .42, .045]]); c = lambda P, N: G * (1 + .3 * noise(P[:, 0] * 60, P[:, 1] * 60, P[:, 2] * 60)[:, None]); B = blob([ball((0, 0, .02), (.050, .046, .046))], .006, 2); paint(B, c); s.n.add(obj("cb", B, mat_attr()), fur(B, 9000, .020, c, comb=(-.3, 0, -.3), lift=.9, rad=.0008))
        s.head = Node(s.n, (.012, 0, .070)); Hh = blob([ball((0, 0, .02), (.040, .040, .038))], .005, 2); paint(Hh, c); ey = np.array([(.027, .021, .027), (.027, -.021, .027)])
        s.head.add(obj("ch", Hh, mat_attr()), fur(Hh, 8000, .013, c, comb=(-.7, 0, .1), lift=.7, rad=.0007, mask=lambda P, N: np.linalg.norm(P[:, None] - ey[None], axis=2).min(1) > .015))
        em = mat_eye("eyeC", (.05, .03, .02), .7, .95, (.03, .02, .015)); s.eyes = [eye(s.head, (.023, .019 * y, .027), .0145, em, 32, (.8, .45, .1)) for y in (1, -1)]
        bk = mat("beak", (.85, .30, .05), .35); s.b1 = Node(s.head, (.034, 0, .014)); s.b1.add(obj("bk", tube([(0, 0, .002), (.012, 0, .001), (.024, 0, -.004)], [.009, .006, .0008], 8), bk)); s.b2 = Node(s.head, (.034, 0, .011)); s.b2.add(obj("bk", tube([(0, 0, -.001), (.010, 0, -.002), (.018, 0, -.003)], [.007, .0045, .0006], 8), bk))
        teal = mat("crest", (.02, .28, .34), .3, .5); s.crest = Node(s.head, (-.004, 0, .055))
        for i in range(5): a = math.radians((i - 2) * 17); q = V(-.02, math.sin(a) * .05, math.cos(a) * .05); s.crest.add(obj("cr", tube([(0, 0, -.004), q * .5 + V(.004, 0, 0), q], .0011, 6), mat("stem2", (.5, .3, .06), .5)), obj("cd", mesh_np("d", ball(q, (.004, .0085, .0105), E(-(i - 2) * 17, 0, 0)), _if_()), teal))
    def look(s, lid=0.):
        for i, e in enumerate(s.eyes): y = 1 if i == 0 else -1; e["n"].rot = E(0, 0, e["yaw"] * y); e["lid"].rot = E(0, lerp(-70, 26, lid), 0); e["lo"].rot = E(180, 0, 0) @ E(0, -75, 0)
