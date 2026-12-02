#version 320 es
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

vec3 stage1(vec2 uv) { vec3 c=stage0(uv);
c*=vec3(1.000000,1.000000,1.000000);
             vec3 tint=hue(0.000000);
             c=mix(c,c*tint*2.,0.000000);
             float chroma=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b));
             c=sat(c,1.+0.900000*(1.-clamp(chroma,0.,1.)));
return clamp(c,0.,1.); }

void main() { fragColor=vec4(stage1(v_texcoord),texture(tex,v_texcoord).a); }
