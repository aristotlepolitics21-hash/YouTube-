"""Retarget CMU mocap onto the MPFB default rig, with analytic arm IK on top."""
import numpy as np, math
from mathutils import Vector as V, Quaternion as Q, Matrix as M
CL = {}
def clip(n):
    if n not in CL:
        d = np.load(f'/root/dl/mocap/{n}.npz'); CL[n] = {k: d[k] for k in d.files}; CL[n]['ix'] = {str(x): i for i, x in enumerate(d['names'])}
    return CL[n]
MAP = {'root': 'root', 'spine05': 'lowerback', 'spine04': 'lowerback', 'spine03': 'upperback', 'spine02': 'upperback', 'spine01': 'thorax',
       'neck01': 'lowerneck', 'neck02': 'upperneck', 'neck03': 'upperneck', 'head': 'head'}
for s, c in (('L', 'l'), ('R', 'r')):
    MAP.update({f'clavicle.{s}': c + 'clavicle', f'shoulder01.{s}': c + 'clavicle', f'upperarm01.{s}': c + 'humerus', f'upperarm02.{s}': c + 'humerus',
                f'lowerarm01.{s}': c + 'radius', f'lowerarm02.{s}': c + 'radius', f'wrist.{s}': c + 'wrist',
                f'upperleg01.{s}': c + 'femur', f'upperleg02.{s}': c + 'femur', f'lowerleg01.{s}': c + 'tibia', f'lowerleg02.{s}': c + 'tibia', f'foot.{s}': c + 'foot'})
LIMB = {}
for s, c in (('L', 'l'), ('R', 'r')):
    for b in ('upperarm01', 'upperarm02'): LIMB[f'{b}.{s}'] = (f'upperarm01.{s}', f'lowerarm01.{s}', c + 'humerus', c + 'radius')
    for b in ('lowerarm01', 'lowerarm02', 'wrist'): LIMB[f'{b}.{s}'] = (f'lowerarm01.{s}', f'wrist.{s}', c + 'radius', c + 'wrist')
    for b in ('upperleg01', 'upperleg02'): LIMB[f'{b}.{s}'] = (f'upperleg01.{s}', f'lowerleg01.{s}', c + 'femur', c + 'tibia')
    for b in ('lowerleg01', 'lowerleg02'): LIMB[f'{b}.{s}'] = (f'lowerleg01.{s}', f'foot.{s}', c + 'tibia', c + 'foot')

class Actor:
    def __init__(s, arm):
        s.arm = arm; s.B = arm.data.bones; s.order = [b.name for b in s.B]  # parents come first
        s.rest = {b.name: b.matrix_local.to_quaternion() for b in s.B}; s.head = {b.name: b.head_local.copy() for b in s.B}
        s.par = {b.name: b.parent.name if b.parent else None for b in s.B}
        s.hip0 = (s.head['upperleg01.L'] + s.head['upperleg01.R']) / 2
        s.leg = (s.head['upperleg01.L'] - s.head['foot.L']).length
        s.headup = .24; s.D = {}
        for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
        s.last = {}
    def align(s, c, b):
        if b not in LIMB: return Q()
        a0, a1, s0, s1 = LIMB[b]
        d = (s.head[a1] - s.head[a0]).normalized(); e = (V(c['rp'][c['ix'][s1]]) - V(c['rp'][c['ix'][s0]])).normalized()
        return d.rotation_difference(e)
    def sample(s, name, t, yaw=None, origin=None, face=None):
        """pose dict: world rotation deltas per bone (armature space) plus hip position. t seconds."""
        c = clip(name); n = len(c['q']); x = min(max(t * 60, 0), n - 1.001); i = int(x); f = x - i
        key = name
        if key not in s.D: s.D[key] = {b: s.align(c, b) for b in MAP}
        A = s.D[key]; R = {}
        for b, k in MAP.items():
            j = c['ix'][k]; q = Q(c['q'][i][j]).slerp(Q(c['q'][i + 1][j]), f)
            R[b] = q @ Q(c['rq'][j]).inverted() @ A[b]
        hm = lambda P: (V(P[c['ix']['lfemur']]) + V(P[c['ix']['rfemur']])) / 2
        h = hm(c['p'][i]).lerp(hm(c['p'][i + 1]), f)
        leg = sum((V(c['rp'][c['ix'][a]]) - V(c['rp'][c['ix'][b]])).length for a, b in (('lfemur', 'ltibia'), ('ltibia', 'lfoot')))
        k = s.leg / leg
        return R, h * k
    def norm(s, R, h, yaw, org):
        """rotate the whole pose by yaw about z around org, then drop org's xy to the origin"""
        q = Q((0, 0, 1), yaw); return {b: q @ r for b, r in R.items()}, q @ (h - V((org.x, org.y, 0)))
    def heading(s, name, t):
        R, h = s.sample(name, t); d = R['root'] @ V((0, -1, 0)); return math.atan2(d.x, -d.y), h
    def play(s, name, t0, t, face0=True, travel=None, loop=None):
        """clip pose at time t, normalised so that at t0 the actor stands at the origin facing -Y (or travels to -Y)"""
        yaw, org = s.heading(name, t0)
        if travel:
            R, h1 = s.sample(name, travel); d = h1 - org; yaw = math.atan2(d.x, -d.y)
        if loop:   # loop=(a,b): repeat a stretch, accumulating travel
            a, b = loop; n = int((t - a) // (b - a)); tt = a + (t - a) % (b - a)
            R, h = s.sample(name, tt); _, ha = s.sample(name, a); _, hb = s.sample(name, b); h = h + (hb - ha) * n
            w = .18; r = (b - tt)
            if r < w:      # cross-fade into the next cycle
                R2, h2 = s.sample(name, a - r); f = .5 - .5 * math.cos(math.pi * (1 - r / w)); 
                R = {k: R[k].slerp(R2[k], f) for k in R}; h = h.lerp(h2 + (hb - ha) * (n + 1), f)
        else: R, h = s.sample(name, t)
        R, h = s.norm(R, h, -yaw, org)
        for sd in 'LR': R[f'shoulder01.{sd}'] = R[f'clavicle.{sd}'].slerp(R[f'upperarm01.{sd}'], .42)   # deltoid follows the arm
        for b, w in (('neck01', .3), ('neck02', .6), ('neck03', .8), ('head', 1)): R[b] = R[b] @ Q((1, 0, 0), -s.headup * w)
        return R, h
    @staticmethod
    def mix(p, q, f): return {k: p[0][k].slerp(q[0][k], f) for k in p[0]}, p[1].lerp(q[1], f)
    def fk(s, R, h):
        """armature-space head positions and rotations of all bones"""
        W, P = {}, {}
        for b in s.order:
            p = s.par[b]
            if p is None:
                W[b] = R[b] @ s.rest[b]; P[b] = h + R[b] @ (s.head[b] - s.hip0)
            else:
                d = W[p] @ s.rest[p].inverted()
                P[b] = P[p] + d @ (s.head[b] - s.head[p])
                W[b] = R[b] @ s.rest[b] if b in R else d @ s.rest[b]
        return W, P
    def reach(s, R, h, side, target, elbow=V((0, 0, -1)), hand=None, w=1.0):
        """bend one arm so that the wrist sits at target (armature space). elbow = hint direction. hand=(dir, palm)"""
        W, P = s.fk(R, h); S = P[f'upperarm01.{side}']
        l1 = (s.head[f'lowerarm01.{side}'] - s.head[f'upperarm01.{side}']).length; l2 = (s.head[f'wrist.{side}'] - s.head[f'lowerarm01.{side}']).length
        d = target - S; L = min(d.length, (l1 + l2) * .995); u = d.normalized()
        ca = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L); ca = max(-1, min(1, ca)); e = elbow - u * elbow.dot(u); e.normalize()
        E = S + u * l1 * ca + e * l1 * math.sqrt(1 - ca * ca); T = S + u * L
        for bs, a, b in ((('upperarm01', 'upperarm02'), S, E), (('lowerarm01', 'lowerarm02', 'wrist'), E, T)):
            r0, r1 = LIMB[f'{bs[0]}.{side}'][:2]; q0 = R[f'{bs[0]}.{side}']; cur = q0 @ (s.head[r1] - s.head[r0]).normalized()
            q = cur.rotation_difference((b - a).normalized()) @ q0
            for x in bs: R[f'{x}.{side}'] = R[f'{x}.{side}'].slerp(q, w)
        if hand:
            d, palm = hand; b = f'wrist.{side}'
            f0 = (s.head[f'finger3-1.{side}'] - s.head[b]).normalized()
            sd = s.head[f'finger2-1.{side}'] - s.head[f'finger5-1.{side}']; n0 = f0.cross(sd).normalized() * (-1 if side == 'R' else 1)   # palm normal
            fr = lambda a, n: M((a, (n - a * n.dot(a)).normalized(), a.cross((n - a * n.dot(a)).normalized()))).transposed().to_quaternion()
            R[b] = R[b].slerp(fr(d.normalized(), palm) @ fr(f0, n0).inverted(), w)
        return R, h
    def key(s, frame, pose, floor=0.0, curl=.25):
        R, h = pose; h = h + V((0, 0, floor)); W, P = s.fk(R, h)
        for b in s.order:
            if b not in R: continue
            pb = s.arm.pose.bones[b]; p = s.par[b]
            base = s.rest[b] if p is None else W[p] @ s.rest[p].inverted() @ s.rest[b]
            q = base.inverted() @ W[b]
            if b in s.last and s.last[b].dot(q) < 0: q.negate()
            s.last[b] = q.copy(); pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=frame)
            if p is None:
                pb.location = s.rest[b].inverted() @ (P[b] - s.head[b]); pb.keyframe_insert('location', frame=frame)
        return W, P
    def curl(s, amount=.3, sides='LR'):
        """relax the fingers (static)"""
        for sd in sides:
            f = s.head
            for i in range(2, 6):
                for j in (1, 2, 3):
                    b = f'finger{i}-{j}.{sd}'; ax = (f[f'finger2-1.{sd}'] - f[f'finger5-1.{sd}']).normalized() * (-1 if sd == 'L' else 1)
                    q = s.rest[b]; s.arm.pose.bones[b].rotation_quaternion = q.inverted() @ Q(ax, amount * (1.2 if j == 1 else 1)) @ q
    def sole(s, pose):
        """lowest foot joint height above where it stands at rest"""
        W, P = s.fk(*pose)
        lo = 9
        for sd in 'LR':
            for b in (f'foot.{sd}', f'toe1-1.{sd}'): lo = min(lo, P[b].z - s.head[b].z)
        return lo
