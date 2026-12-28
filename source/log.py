"""Builds the Log node group: a length of wood with bark, two ends, and optional splitting and burning. Imported by the other scripts."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi = g, 0, None; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = v
        else: self.L(v, s)
    def m(self, op, *a):
        n = self.N('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): self.put(v, n.inputs[i])
        return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        n = self.N('ShaderNodeCombineXYZ'); [self.put(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def sep(self, v): n = self.N('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs[:3]
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def build():
    g, I, S = group('Log')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .45, .03, 30, 'DISTANCE'); S(p, 'Thickness', 'Float', .11, .004, 3, 'DISTANCE', 'Across the middle, including the bark'); S(p, 'Taper', 'Float', .08, 0, .9, 'FACTOR', 'How much thinner the +X end is')
    p = I.new_panel('Shape'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different log for each number'); S(p, 'Bend', 'Float', .03, -1, 1, tip='A steady curve, as a share of the length'); S(p, 'Crookedness', 'Float', .3, 0, 1, 'FACTOR', 'Wanders from side to side, like a branch'); S(p, 'Unevenness', 'Float', .5, 0, 1, 'FACTOR', 'Out of round, with swellings'); S(p, 'Knots', 'Float', .5, 0, 1, 'FACTOR', 'Swollen stubs where branches were')
    split = S(p, 'Split', 'Menu', tip='Whole, or split along the grain')
    p = I.new_panel('Bark'); S(p, 'Bark thickness', 'Float', .05, 0, .2, 'FACTOR', 'As a share of the thickness'); S(p, 'Bark depth', 'Float', .5, 0, 1, 'FACTOR', 'How deep its furrows are'); S(p, 'Bark missing', 'Float', .1, 0, 1, 'FACTOR', 'Patches where bare wood shows'); S(p, 'Bark picture', 'Float', .9, .05, 10, 'DISTANCE', 'The width of your bark texture, so it wraps round without a seam')
    p = I.new_panel('Ends'); e1 = S(p, 'Thick end', 'Menu', tip='The end towards -X'); e2 = S(p, 'Thin end', 'Menu', tip='The end towards +X')
    p = I.new_panel('Burning'); S(p, 'Burnt', 'Float', 0., 0, 1, 'FACTOR', 'How much of the log is charred, starting from the thin end'); S(p, 'Burnt away', 'Float', .5, 0, 1, 'FACTOR', 'How much thinner the charred part gets')
    p = I.new_panel('Materials')
    for n, tip in (('Bark', ''), ('Wood', 'Split faces, broken ends and bare patches'), ('End grain', 'Sawn and chopped ends'), ('Charred wood', '')): S(p, n, 'Material', tip=tip)
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, sw, pick, ease, gauss, noise, gt, lt = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.sw, q.pick, q.ease, q.gauss, q.noise, q.gt, q.lt
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = pick(lvl, 1., 0., 0.); mid = pick(lvl, 1., 1., 0.); Ln, D = gi['Length'], gi['Thickness']; R = mul(D, .5); half = mul(Ln, .5); fine = mx(.0009, mul(D, .0062))
    how = q.choose('Split', ('Whole', 'Half', 'Quarter')); is_half, is_quarter = m('COMPARE', how, 1., .1), m('COMPARE', how, 2., .1); is_split = gt(how, .5)
    kinds = [q.choose(n, ('Sawn', 'Chopped', 'Broken')) for n in ('Thick end', 'Thin end')]
    whole = lambda v: m('ROUND', v)
    cy = q.N('GeometryNodeMeshCylinder', fill_type='TRIANGLE_FAN'); cy.inputs['Radius'].default_value = 1.; cy.inputs['Depth'].default_value = 1.
    q.L(pick(lvl, cl(whole(div(mul(D, math.pi), fine)), 48., 720.), 28., 8.), cy.inputs['Vertices']); q.L(pick(lvl, cl(whole(div(Ln, fine)), 40., 1400.), cl(whole(div(Ln, mul(D, .28))), 8., 60.), cl(whole(div(Ln, mul(D, 1.5))), 2., 12.)), cy.inputs['Side Segments']); q.L(pick(lvl, cl(whole(div(R, fine)), 12., 110.), 4., 1.), cy.inputs['Fill Segments'])
    sel = {o.name: o for o in cy.outputs}; uvs = q.sep(next(o for o in cy.outputs if o.name == 'UV Map'))
    ax, ay, az = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); rho = mn(m('SQRT', add(mul(ax, ax), mul(ay, ay))), 1.); geo, C = q.keep(cy.outputs['Mesh'], dict(a=ax, b=ay, t=add(az, .5), rho=rho, cap=gt(ab(az), .49999))); geo, U0 = q.keep(geo, dict(u=uvs[0], v=uvs[1]), 'CORNER'); geo, T0 = q.keep(geo, dict(top=sel['Top'], bottom=sel['Bottom']), 'FACE')
    t, rho = C['t'], C['rho']; ln = mx(m('SQRT', add(mul(C['a'], C['a']), mul(C['b'], C['b']))), 1e-6); ca, sa = div(C['a'], ln), div(C['b'], ln); x0 = mul(sub(t, .5), Ln)
    # ---- the outline across the log, seen from a point inside it: the middle, or further down for split pieces
    cz = mul(-.42, is_split); cyy = mul(-.42, is_quarter); far = 9.
    circ = lambda c_y, c_z, dy, dz, r: sub(m('SQRT', mx(sub(mul(r, r), sub(add(mul(c_y, c_y), mul(c_z, c_z)), m('POWER', add(mul(c_y, dy), mul(c_z, dz)), 2.))), 0.)), add(mul(c_y, dy), mul(c_z, dz)))
    r1 = circ(cyy, cz, ca, sa, 1.); plane_z = sw(mul(is_split, gt(sa, 1e-4)), far, div(mul(cz, -1.), mx(sa, 1e-4))); plane_y = sw(mul(is_quarter, gt(ca, 1e-4)), far, div(mul(cyy, -1.), mx(ca, 1e-4))); flat = mn(plane_z, plane_y); open_ = lt(flat, r1)   # 1 where a split face shows
    yy, zz = add(cyy, mul(ca, mn(r1, flat))), add(cz, mul(sa, mn(r1, flat))); pol = mx(m('SQRT', add(mul(yy, yy), mul(zz, zz))), 1e-5); oy, oz = div(yy, pol), div(zz, pol)   # direction from the pith
    rim = (x0, mul(oy, R), mul(oz, R)); rel = (div(x0, D), mul(oy, .5), mul(oz, .5))
    # ---- swellings, knots, bark and charring, all as changes to the radius
    swell = mul(noise((mul(rel[0], .35), rel[1], rel[2]), 1.5, 2., 3.), .09, gi['Unevenness']); knot = 0.; dent = 0.
    for i in range(5):
        kx = q.rnd(200 + i * 3, -.42, .42); ka = q.rnd(201 + i * 3, 0., 6.2832); ks = q.rnd(202 + i * 3, .13, .24); dx = div(sub(x0, mul(kx, Ln)), D); near = m('SQRT', add(mul(dx, dx, .45), mul(sub(1., add(mul(oy, m('COSINE', ka)), mul(oz, m('SINE', ka)))), .5))); on = lt(div(i, 5.), sub(mul(gi['Knots'], 1.1), .05))
        knot = add(knot, mul(gauss(div(near, ks)), on, .13)); dent = add(dent, mul(gauss(div(near, mul(ks, .33))), on, .07))
    around = tuple(mul(c, .5) for c in (oy, oz)); w1 = mul(noise((mul(rel[0], 1.2), *around), 2.2, 2., 11.), .13)
    vo = q.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value = 1.; q.L(q.xyz(add(mul(rel[0], 1.5), q.rnd(31, 0., 40.)), add(mul(add(around[0], w1), 7.5), 3.), add(mul(add(around[1], w1), 7.5), 7.)), vo.inputs['Vector'])
    furrow = sub(1., ease(vo.outputs[0], .0, .16)); deep = mul(gi['Bark depth'], gi['Bark thickness'], mid)
    burn_at = sub(1., mul(gi['Burnt'], 1.12)); wob = mul(noise((mul(rel[0], .8), *around), 3., 3., 71.), .045); burning = gt(gi['Burnt'], .001); burnt = mul(ease(add(t, wob), burn_at, add(burn_at, .07)), burning); scorch = mul(ease(add(t, wob), sub(burn_at, .22), add(burn_at, .02)), burning)
    bare = mul(gt(sub(mul(gi['Bark missing'], 2.3), 1.15), noise((mul(rel[0], .45), *around), 2.4, 3., 47.)), gt(gi['Bark missing'], .001)); no_bark = mx(mx(bare, gt(burnt, .45)), lt(gi['Bark thickness'], .001))
    fibre = noise((mul(x0, 3.), mul(oy, R, 60.), mul(oz, R, 60.)), 6., 3., 17.); rough = mul(noise(rim, 170., 3., 29.), .0004, mid)
    # burnt wood shrinks and cracks into blocks
    # charcoal: long cracks along the grain, with shorter ones across, staggered from strip to strip
    cell = mx(mul(D, .13), .003); cwob = lambda k, f: noise((mul(rel[0], f), mul(yy, rho, .5), mul(zz, rho, .5)), 3., 3., k)
    strips = mx(whole(div(mul(D, math.pi), mul(cell, .95))), 5.); turn = add(mul(add(div(m('ARCTAN2', oz, oy), 6.283185), .5), strips), mul(cwob(61., .5), .75)); strip = m('FLOOR', turn); wrap = m('FLOORED_MODULO', strip, strips)
    wn = q.N('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); q.L(q.xyz(wrap, q.rnd(35, 0., 90.), 0.), wn.inputs['Vector']); wc = q.sep(wn.outputs['Color']); along_ = add(div(x0, mul(cell, add(.9, mul(wc[0], .8)))), mul(wc[1], 7.), mul(cwob(67., 1.6), .5), 500.)
    edge_of = lambda v: mn(m('FRACT', v), sub(1., m('FRACT', v))); wide = add(.075, mul(cwob(73., 1.), .06)); long_ = sub(1., ease(edge_of(turn), .0, mx(wide, .02))); cross = mul(sub(1., ease(edge_of(along_), .0, mx(mul(wide, .8), .02))), gt(add(wc[2], cwob(79., 2.)), .12)); fine_ = mul(gt(cwob(89., 6.), .24), .35)
    gap = mul(cl(mx(mx(mul(long_, sub(1., mul(open_, .6))), cross), fine_)), burnt, mid); eaten = mul(burnt, gi['Burnt away'], add(.03, mul(ease(t, burn_at, 1.05), .50), mul(noise((mul(rel[0], .7), *around), 2.6, 2., 83.), .12)))
    size = mul(R, sub(1., mul(gi['Taper'], sub(t, .5))), add(1., swell, knot, mul(dent, -1.)), sub(1., cl(eaten, 0., .8)))
    skin = mul(D, sub(mul(gi['Bark thickness'], no_bark, -1.), mul(furrow, deep, sub(1., no_bark), .85))); skin = add(skin, rough, mul(gap, cell, -.24), mul(fibre, .0007, no_bark, sub(1., burnt), mid))
    # split faces are torn along the grain
    tear = add(mul(noise((mul(x0, 2.2), mul(yy, R, 45.), mul(zz, R, 45.)), 5., 4., 53.), .010), mul(noise((mul(rel[0], .5), yy, zz), 1.6, 2., 57.), .035)); r_in = mul(mn(r1, flat), rho); outer = mul(open_, add(1., tear)); outer = add(outer, sub(1., open_))
    Y = add(mul(cyy, size), mul(ca, add(mul(r_in, size, sw(mid, 1., outer)), mul(skin, rho, sub(1., open_))), 1.), 0.); Z = add(mul(cz, size), mul(sa, add(mul(r_in, size, sw(mid, 1., outer)), mul(skin, rho, sub(1., open_)))), mul(gap, cell, -.2, open_, sa))
    # ---- the ends, as how far each point sits back from the full length
    def end(kind, k):
        ny, nz = div(Y, R), div(Z, R); ang = q.rnd(300 + k, 0., 6.2832); cut = -9.
        for i, (tilt, off) in enumerate(((1.15, .0), (.95, .05), (.5, -.2), (.55, -.24), (.3, -.1))):   # axe strokes, from both sides
            an = add(ang, (0, math.pi, 1.2, 4.4, 2.6)[i], q.rnd(310 + k * 10 + i, -.35, .35)); cut = mx(cut, add(mul(add(mul(ny, m('COSINE', an)), mul(nz, m('SINE', an))), tilt, q.rnd(330 + k * 10 + i, .8, 1.15)), off))
        chopped = mul(add(cut, .12, mul(noise((ny, nz, 0.), 2.5, 2., 91. + k), .05)), R)
        grain = mx(.0016, mul(D, .022)); an = q.rnd(360 + k, 0., 6.2832); along = add(mul(ny, m('COSINE', an)), mul(nz, m('SINE', an))); across = sub(mul(nz, m('COSINE', an)), mul(ny, m('SINE', an)))
        def flakes(size, seed, flat):   # random steps in cells that are wider one way, like torn growth rings
            v = q.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = 1.; q.L(q.xyz(div(mul(along, R), size), div(mul(across, R), mul(size, flat)), seed + k), v.inputs['Vector']); return q.sep(v.outputs['Color'])
        big, small = flakes(mul(D, .13), 3., 3.2), flakes(grain, 7., 2.); spike = mul(gt(small[1], .9), small[0], .55)
        broken = mul(add(.42, mul(along, .34), mul(noise((ny, nz, 0.), 1.4, 3., 95. + k), .6), mul(sub(big[0], .5), .42), mul(sub(small[0], .5), .16, mid), mul(spike, -1., mid)), D, .8)
        sawn = add(mul(noise((mul(ny, .4), mul(nz, 14.), 0.), 2., 2., 99. + k), .0005, mid), mul(add(ny, nz), R, .03))
        return mx(add(pick(kind, sawn, chopped, broken), mul(ease(rho, .9, 1.), R, .04)), 0.)
    back1, back2 = end(kinds[0], 0), end(kinds[1], 1); round_ = mul(burnt, R, add(mul(rho, rho, .5), 0.)); zone = mn(mul(D, 2.6), mul(Ln, .45)); fit = lambda b: mn(b, mul(zone, .48)); reach = lambda d, b: mul(fit(b), m('POWER', cl(sub(1., div(d, zone))), 2.)); X = sub(add(x0, reach(mul(t, Ln), back1)), reach(mul(sub(1., t), Ln), add(back2, round_)))
    s = div(X, half); wander = [mul(noise((div(X, mx(mul(D, 6.), mul(Ln, .3))), 0., 0.), 1.1, 2., 121. + i * 9), gi['Crookedness'], mn(mul(Ln, .06), mul(D, 1.2))) for i in range(2)]
    pos = q.xyz(X, add(Y, wander[0]), add(Z, wander[1], mul(gi['Bend'], Ln, sub(mul(s, s), .33)))); cap = C['cap']
    ck = add(mul(T0['bottom'], kinds[0]), mul(T0['top'], kinds[1])); on_cap = add(T0['bottom'], T0['top'])
    geo, E = q.keep(geo, dict(x=X, y=Y, z=Z, burnt=burnt, scorch=scorch, gap=gap, furrow=mul(furrow, sub(1., no_bark), sub(1., open_), ease(rho, .93, 1.), mid), bare=no_bark, open=open_, rho=rho, oy=oy, oz=oz, edge=ease(rho, .8, 1.), rim=sub(1., div(mul(gi['Bark thickness'], 2.), add(1., 0.))))); geo = q.move(geo, pos)
    # ---- UVs: bark goes round a whole number of times, wood runs along the grain, ends keep the rings in the middle
    girth = mul(D, math.pi); turns = mx(whole(div(girth, gi['Bark picture'])), 1.); grow = div(mul(turns, gi['Bark picture']), girth); lone = add(div(m('ARCTAN2', E['y'], mul(E['z'], -1.)), 6.283185), .5); shift = [q.rnd(400 + i, 0., 3.) for i in range(2)]
    bark_uv = (mul(E['x'], grow), mul(sw(is_split, U0['u'], lone), turns, gi['Bark picture'])); wood_uv = (E['x'], add(mul(E['y'], .8), mul(E['z'], .75))); fopen, fbare = gt(q.on_face(E['open']), .5), gt(q.on_face(E['bare']), .5); wood_side = mx(fopen, fbare); torn = mul(on_cap, gt(ck, 1.5)); woody = mx(mul(wood_side, sub(1., on_cap)), torn); ends = mul(on_cap, sub(1., torn)); in_bark = mul(on_cap, gt(q.on_face(E['rho']), q.on_face(E['rim'])), sub(1., fopen), sub(1., fbare)); shrink = mn(1., div(.14, R))
    U = add(mul(add(bark_uv[0], shift[0]), sub(1., woody), sub(1., ends)), mul(add(wood_uv[0], shift[0]), woody), mul(add(.225, mul(E['y'], shrink)), ends)); V = add(mul(add(bark_uv[1], shift[1]), sub(1., woody), sub(1., ends)), mul(add(wood_uv[1], shift[1]), woody), mul(add(.225, mul(E['z'], shrink)), ends))
    for n, val, ty, dom in (('UVMap', q.xyz(U, V, 0.), 'FLOAT2', 'CORNER'), ('cavity', cl(add(mul(E['furrow'], .9), E['gap'])), 'FLOAT', 'POINT'), ('wear', mul(E['edge'], mid, .5), 'FLOAT', 'POINT'), ('soot', E['scorch'], 'FLOAT', 'POINT'), ('burnt', E['burnt'], 'FLOAT', 'POINT')): geo = q.store(geo, n, val, ty, dom)
    geo = q.paint(geo, 'Bark'); geo = q.paint(geo, 'Wood', woody); geo = q.paint(geo, 'End grain', mul(ends, sub(1., in_bark))); geo = q.paint(geo, 'Charred wood', gt(q.on_face(E['burnt']), .5)); q.finish(geo, gt(mid, -1.), .9)
    menu.default_value = 'Hero'; split.default_value = 'Whole'; e1.default_value = 'Chopped'; e2.default_value = 'Broken'; return g
