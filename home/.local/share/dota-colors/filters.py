"""Independent screen-space effects, inspired by common Freestyle controls.

No NVIDIA algorithms or RTX/depth effects are claimed. Zero controls are neutral.
"""
# id: (label, [(parameter, label, min, max, default)])
FILTERS = {
 'color': ('Колір / Color', [('tint','Колір відтінку',0,100,0),('intensity','Інтенсивність відтінку',0,100,0),('temperature','Температура',-100,100,0),('vibrance','Соковитість / Vibrance',-100,100,0)]),
 'light': ('Яскравість / Контраст', [('exposure','Експозиція',-100,100,0),('contrast','Контраст',-100,100,0),('highlights','Світлі ділянки',-100,100,0),('shadows','Тіні',-100,100,0),('gamma','Гамма',-100,100,0)]),
 'details': ('Деталі / Details', [('sharpen','Різкість',0,100,0),('clarity','Чіткість / Clarity',-100,100,0),('hdr','HDR Toning (імітація SDR)',-100,100,0),('bloom','Світіння / Bloom',0,100,0)]),
 'sharpen': ('Різкість / Sharpen', [('amount','Інтенсивність',0,100,0),('ignore','Ігнорувати дрібний шум',0,100,0)]),
 'bw': ('Чорно-білий', [('amount','Інтенсивність',0,100,100)]),
 'sepia': ('Сепія', [('amount','Інтенсивність',0,100,70)]),
 'vignette': ('Віньєтка', [('amount','Інтенсивність',0,100,30),('radius','Радіус',0,100,55)]),
 'grain': ('Зернистість / Film Grain', [('amount','Інтенсивність',0,100,15),('size','Розмір зерна',1,8,1)]),
 'night': ('Нічний режим', [('amount','Зменшення синього',0,100,30)]),
 'letterbox': ('Кінематографічні смуги', [('size','Розмір смуг',0,40,10)]),
 'duotone': ('Двотоновий', [('hue','Колір',0,100,55),('amount','Інтенсивність',0,100,60)]),
 'posterize': ('Постеризація', [('levels','Кількість рівнів',2,32,8),('amount','Інтенсивність',0,100,100)]),
 'halftone': ('Напівтонові крапки', [('size','Розмір крапок',2,16,5),('amount','Інтенсивність',0,100,60)]),
 'special': ('Спецефекти / Special FX', [('invert','Інверсія',0,100,0),('hue','Зсув кольору',-100,100,0),('pixel','Пікселізація',1,24,1)]),
 'colorblind': ('Корекція кольоросприйняття', [('mode','Тип: 0 протан · 1 дейтеран · 2 тритан',0,2,0),('amount','Інтенсивність',0,100,100)]),
}


def new_filter(kind):
    return {'kind': kind, 'enabled': True,
            'values': {p: default for p, _, _, _, default in FILTERS[kind][1]}}


def clean_filter(item):
    if not isinstance(item, dict) or item.get('kind') not in FILTERS:
        return None
    result = new_filter(item['kind'])
    result['enabled'] = bool(item.get('enabled', True))
    values = item.get('values', {})
    if isinstance(values, dict):
        for p, _, low, high, default in FILTERS[result['kind']][1]:
            try:
                result['values'][p] = max(low, min(high, int(values.get(p, default))))
            except (ValueError, TypeError, OverflowError):
                pass
    return result


HEADER = '''#version 320 es
precision highp float;
in vec2 v_texcoord;
out vec4 fragColor;
uniform sampler2D tex;
float lum(vec3 c) { return dot(c,vec3(.2126,.7152,.0722)); }
vec3 hue(float h) { return clamp(abs(fract(vec3(h)+vec3(0.,.6666667,.3333333))*6.-3.)-1.,0.,1.); }
vec3 sat(vec3 c,float s) { return mix(vec3(lum(c)),c,s); }
vec3 turn(vec3 c,float a) {
 vec3 k=normalize(vec3(1.));
 return c*cos(a)+cross(k,c)*sin(a)+k*dot(k,c)*(1.-cos(a));
}
vec3 stage0(vec2 uv) { return texture(tex,uv).rgb; }
'''


def shader_source(stack, enabled=True):
    source = HEADER
    previous = 'stage0'
    for i, item in enumerate(stack if enabled else [], 1):
        item = clean_filter(item)
        if item is None or not item['enabled']:
            continue
        kind, v = item['kind'], item['values']
        f = lambda key: format(v[key]/100, '.6f')
        body = ''
        if kind == 'color':
            t = v['temperature']/100
            body = f'''c*=vec3({1-max(-t,0)*.22:.6f},{1-abs(t)*.06:.6f},{1-max(t,0)*.28:.6f});
             vec3 tint=hue({f('tint')});
             c=mix(c,c*tint*2.,{f('intensity')});
             float chroma=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b));
             c=sat(c,1.+{f('vibrance')}*(1.-clamp(chroma,0.,1.)));'''
        elif kind == 'light':
            body = f'''c*=exp2({v['exposure']/50:.6f});
             c=(c-.5)*exp2({v['contrast']/100:.6f})+.5;
             float l=clamp(lum(c),0.,1.);
             c+= {f('shadows')}*.45*pow(1.-l,2.)+{f('highlights')}*.45*l*l;
             c=pow(max(c,vec3(0.)),vec3(exp2(-({f('gamma')}))));'''
        elif kind in ('details', 'sharpen'):
            # Sampling the previous stage preserves the order of the stack.
            amount = v.get('sharpen', v.get('amount',0))/100
            body = f'''vec2 px=1./vec2(textureSize(tex,0));
             vec3 near=({previous}(uv+vec2(px.x,0.))+{previous}(uv-vec2(px.x,0.))+
                        {previous}(uv+vec2(0.,px.y))+{previous}(uv-vec2(0.,px.y)))*.25;
             vec3 detail=c-near;
             c+=detail*{amount*1.5:.6f}'''
            if kind == 'sharpen':
                body += f'*smoothstep({v["ignore"]/100*.04:.6f}, {v["ignore"]/100*.04+.01:.6f},length(detail));'
            else:
                body += ';'
                body += f'''vec2 wide=px*6.;
                 vec3 blur=({previous}(uv+vec2(wide.x,0.))+{previous}(uv-vec2(wide.x,0.))+
                            {previous}(uv+vec2(0.,wide.y))+{previous}(uv-vec2(0.,wide.y)))*.25;
                 float mid=4.*clamp(lum(c),0.,1.)*(1.-clamp(lum(c),0.,1.));
                 c+=(c-blur)*{f('clarity')}*mid;
                 float l=clamp(lum(c),0.,1.);
                 c+={f('hdr')}*.35*(.5-l);
                 c+=max(blur-.65,vec3(0.))*{f('bloom')};'''
        elif kind == 'bw':
            body = f'c=mix(c,vec3(lum(c)),{f("amount")});'
        elif kind == 'sepia':
            body = f'''vec3 s=vec3(dot(c,vec3(.393,.769,.189)),dot(c,vec3(.349,.686,.168)),dot(c,vec3(.272,.534,.131)));
             c=mix(c,s,{f('amount')});'''
        elif kind == 'vignette':
            radius = .15+v['radius']/100*.5
            body = f'c*=1.-{f("amount")}*smoothstep({radius:.6f},{radius+.35:.6f},length(uv-.5));'
        elif kind == 'grain':
            body = f'''vec2 p=floor(uv*vec2(textureSize(tex,0))/{v['size']:.1f});
             float n=fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453)-.5;
             c+=n*{f('amount')}*.3;'''
        elif kind == 'night':
            body = f'c*=vec3(1.,1.-{f("amount")}*.12,1.-{f("amount")}*.55);'
        elif kind == 'letterbox':
            body = f'if(uv.y<{f("size")}||uv.y>1.-{f("size")}) c=vec3(0.);'
        elif kind == 'duotone':
            body = f'c=mix(c,mix(hue({f("hue")})*.15,vec3(1.),clamp(lum(c),0.,1.)),{f("amount")});'
        elif kind == 'posterize':
            body = f'c=mix(c,floor(clamp(c,0.,1.)*{v["levels"]-1:.1f}+.5)/{v["levels"]-1:.1f},{f("amount")});'
        elif kind == 'halftone':
            body = f'''vec2 p=fract(uv*vec2(textureSize(tex,0))/{v['size']:.1f})-.5;
             float ink=1.-smoothstep(.0,.04,length(p)-sqrt(clamp(1.-lum(c),0.,1.))*.7);
             c=mix(c,vec3(1.-ink),{f('amount')});'''
        elif kind == 'special':
            body = f'''c=mix(c,1.-c,{f('invert')}); c=turn(c,{v['hue']/100*3.14159265:.6f});'''
        elif kind == 'colorblind':
            # Approximate daltonization, not a diagnostic or colour-accuracy tool.
            matrices = [
                'vec3(.567*c.r+.433*c.g,.558*c.r+.442*c.g,.242*c.g+.758*c.b)',
                'vec3(.625*c.r+.375*c.g,.7*c.r+.3*c.g,.3*c.g+.7*c.b)',
                'vec3(.95*c.r+.05*c.g,.433*c.g+.567*c.b,.475*c.g+.525*c.b)']
            body = f'vec3 error=c-({matrices[v["mode"]]}); c+={f("amount")}*vec3(0.,error.g+.7*error.r,error.b+.7*error.r);'
        stage = f'stage{i}'
        uv = 'uv'
        if kind == 'special' and v['pixel'] > 1:
            uv = f'(floor(uv*vec2(textureSize(tex,0))/{v["pixel"]:.1f})+.5)*{v["pixel"]:.1f}/vec2(textureSize(tex,0))'
        source += f'\nvec3 {stage}(vec2 uv) {{ vec3 c={previous}({uv});\n{body}\nreturn clamp(c,0.,1.); }}\n'
        previous = stage
    source += f'\nvoid main() {{ fragColor=vec4({previous}(v_texcoord),texture(tex,v_texcoord).a); }}\n'
    return source
