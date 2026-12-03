"""Reusable loading and cursor effects for the Streamlit interface."""
from __future__ import annotations

from contextlib import contextmanager
from html import escape
import streamlit as st
import streamlit.components.v1 as components


@contextmanager
def worm_loader(message: str, *, overlay: bool = False):
    """Render the reusable circular blue worm loader around a slow operation."""
    dark = st.session_state.get("pivot_theme", "dark") == "dark"
    mode = "dark" if dark else "light"
    wrapper = "pivot-worm-overlay" if overlay else "pivot-worm-inline"
    placeholder = st.empty()
    with placeholder.container():
        st.markdown(
            f'''<div class="{wrapper} {mode}" role="status" aria-live="polite">
<svg class="pivot-worm-svg" viewBox="0 0 52 52" aria-hidden="true">
  <circle class="pivot-worm-track" cx="26" cy="26" r="19" fill="none" stroke-width="5"/>
  <circle class="pivot-worm-trail" cx="26" cy="26" r="19" fill="none" stroke-width="5" stroke-linecap="round"/>
</svg><span class="pivot-worm-label">{escape(message)}</span></div>''',
            unsafe_allow_html=True,
        )
    try:
        yield
    finally:
        placeholder.empty()


_SMOKE_SCRIPT = r"""<!doctype html><html><head><meta charset="utf-8"></head><body>
<script>
(() => {
  let doc, win;
  try { win = window.parent; doc = win.document; } catch (_) { return; }
  if (!doc || win === window) return;
  // Keep CSS animation phases stable when Streamlit replaces markup on reruns.
  doc.documentElement.style.setProperty("--pivot-animation-clock", `${-win.performance.now()/1000}s`);
  if (win.__pivotSmokeCursor) return;
  const reduced = win.matchMedia && win.matchMedia("(prefers-reduced-motion: reduce)");
  if (reduced && reduced.matches) return;

  // Each small canvas lives inside decorative artwork, behind its SVG shapes.
  // This keeps smoke away from fields, tables, charts, and student records.
  const layer = doc.createElement("canvas");
  const layerCtx = layer.getContext("2d", { alpha: true });
  let surfaces = [];
  let W = 0, H = 0, sx = 1, sy = 1, count = 0, frame = 0, lastFrame = 0;
  let u, v, u0, v0, pressure, pressure0, div, curl, red, green, blue;
  let pointer = null, colorStep = 0, disposed = false;
  const colors = [
    [0.08, 0.46, 1.00], [0.02, 0.87, 0.95], [0.31, 1.00, 0.38],
    [0.48, 0.22, 1.00], [1.00, 0.12, 0.72], [0.08, 0.46, 1.00]
  ];
  const clamp = (n, lo, hi) => Math.max(lo, Math.min(hi, n));
  const at = (x, y) => y * W + x;
  function syncSurfaces() {
    const elements=[...doc.querySelectorAll(".pivot-auth-art, .pivot-hero-art")];
    surfaces=elements.map(el=>{
      let canvas=el.querySelector(":scope > canvas.pivot-fluid-canvas");
      if (!canvas) {
        canvas=doc.createElement("canvas"); canvas.className="pivot-fluid-canvas";
        canvas.setAttribute("aria-hidden","true");
        el.insertBefore(canvas,el.firstChild);
      }
      const r=el.getBoundingClientRect();
      const dpr=Math.min(win.devicePixelRatio||1,(win.innerWidth<700?1:1.25));
      const cw=Math.max(1,Math.round(r.width*dpr)), ch=Math.max(1,Math.round(r.height*dpr));
      if (canvas.width!==cw || canvas.height!==ch) { canvas.width=cw; canvas.height=ch; }
      return {el,canvas,ctx:canvas.getContext("2d",{alpha:true,desynchronized:true}),rect:r,dpr};
    }).filter(s=>s.ctx && s.rect.width>30 && s.rect.height>30);
  }
  const safeZones = () => [...doc.querySelectorAll(".pivot-auth-art, .pivot-hero-art")]
    .map(el => el.getBoundingClientRect())
    .filter(r => r.width > 30 && r.height > 30);
  const insideZone = (x, y, zones) => zones.some(r => x >= r.left && x <= r.right && y >= r.top && y <= r.bottom);

  function resize() {
    const vw = win.innerWidth, vh = win.innerHeight;
    const mobile = vw < 700 || (win.navigator.hardwareConcurrency || 8) <= 4;
    const scale = mobile ? 0.22 : 0.34;
    W = Math.max(96, Math.min(500, Math.floor(vw * scale)));
    H = Math.max(72, Math.min(360, Math.floor(vh * scale)));
    sx = W / vw; sy = H / vh;
    layer.width = W; layer.height = H;
    count = W * H;
    u = new Float32Array(count); v = new Float32Array(count);
    u0 = new Float32Array(count); v0 = new Float32Array(count);
    pressure = new Float32Array(count); pressure0 = new Float32Array(count);
    div = new Float32Array(count); curl = new Float32Array(count);
    red = new Float32Array(count); green = new Float32Array(count); blue = new Float32Array(count);
    syncSurfaces();
  }

  function sample(field, x, y) {
    x = clamp(x, 0, W - 1.001); y = clamp(y, 0, H - 1.001);
    const x0 = x | 0, y0 = y | 0, x1 = x0 + 1, y1 = y0 + 1;
    const tx = x - x0, ty = y - y0;
    const a = field[at(x0,y0)] * (1-tx) + field[at(x1,y0)] * tx;
    const b = field[at(x0,y1)] * (1-tx) + field[at(x1,y1)] * tx;
    return a * (1-ty) + b * ty;
  }

  function splat(x, y, dx, dy, speed) {
    const gx = x * sx, gy = y * sy;
    const radius = clamp(6 + speed * 0.075, 7, 17);
    const rx = radius * sx, ry = radius * sy;
    const ix0 = Math.max(1, Math.floor(gx - rx*3)), ix1 = Math.min(W-2, Math.ceil(gx + rx*3));
    const iy0 = Math.max(1, Math.floor(gy - ry*3)), iy1 = Math.min(H-2, Math.ceil(gy + ry*3));
    colorStep = (colorStep + 0.025 + Math.min(speed / 1800, 0.12)) % (colors.length - 1);
    const colorIndex = Math.floor(colorStep), blend = colorStep - colorIndex;
    const a = colors[colorIndex], b = colors[colorIndex + 1];
    const color = [a[0]+(b[0]-a[0])*blend,a[1]+(b[1]-a[1])*blend,a[2]+(b[2]-a[2])*blend];
    const boost = clamp(0.5 + speed / 80, 0.55, 1.65);
    for (let y0=iy0; y0<=iy1; y0++) for (let x0=ix0; x0<=ix1; x0++) {
      const qx=(x0-gx)/Math.max(rx,1), qy=(y0-gy)/Math.max(ry,1);
      const d2=qx*qx+qy*qy;
      if (d2>9) continue;
      const f=Math.exp(-d2*0.72)*boost, i=at(x0,y0);
      const swirl=0.24*f;
      u[i] += (dx*0.028 - qy*swirl) * f;
      v[i] += (dy*0.028 + qx*swirl) * f;
      red[i]=Math.min(1.7,red[i]+color[0]*f*0.66);
      green[i]=Math.min(1.7,green[i]+color[1]*f*0.66);
      blue[i]=Math.min(1.7,blue[i]+color[2]*f*0.66);
    }
  }

  function step(dt) {
    const stepScale = dt * 30;
    // Advect the velocity field through itself with bilinear backtracing.
    for (let y=1; y<H-1; y++) for (let x=1; x<W-1; x++) {
      const i=at(x,y), px=x-u[i]*stepScale, py=y-v[i]*stepScale;
      u0[i]=sample(u,px,py)*0.992; v0[i]=sample(v,px,py)*0.992;
    }
    [u,u0]=[u0,u]; [v,v0]=[v0,v];

    // Vorticity confinement keeps the smoke curling instead of diffusing into dots.
    for (let y=1; y<H-1; y++) for (let x=1; x<W-1; x++) {
      const i=at(x,y);
      curl[i]=(v[at(x+1,y)]-v[at(x-1,y)]-u[at(x,y+1)]+u[at(x,y-1)])*0.5;
    }
    for (let y=2; y<H-2; y++) for (let x=2; x<W-2; x++) {
      const i=at(x,y), gx=Math.abs(curl[at(x+1,y)])-Math.abs(curl[at(x-1,y)]);
      const gy=Math.abs(curl[at(x,y+1)])-Math.abs(curl[at(x,y-1)]);
      const len=Math.hypot(gx,gy)+1e-5, force=curl[i]*0.012*stepScale/len;
      u[i]+=gy*force; v[i]-=gx*force;
    }

    // Projection: solve pressure with a short Jacobi pass, then remove divergence.
    for (let y=1; y<H-1; y++) for (let x=1; x<W-1; x++) {
      const i=at(x,y);
      div[i]=-0.5*((u[at(x+1,y)]-u[at(x-1,y)])+(v[at(x,y+1)]-v[at(x,y-1)]));
      pressure[i]=0;
    }
    for (let k=0;k<7;k++) {
      for (let y=1;y<H-1;y++) for (let x=1;x<W-1;x++) {
        const i=at(x,y);
        pressure0[i]=(div[i]+pressure[at(x-1,y)]+pressure[at(x+1,y)]+pressure[at(x,y-1)]+pressure[at(x,y+1)])*0.25;
      }
      [pressure,pressure0]=[pressure0,pressure];
    }
    for (let y=1;y<H-1;y++) for (let x=1;x<W-1;x++) {
      const i=at(x,y);
      u[i]-=0.5*(pressure[at(x+1,y)]-pressure[at(x-1,y)]);
      v[i]-=0.5*(pressure[at(x,y+1)]-pressure[at(x,y-1)]);
    }

    // Advect colored dye in the projected fluid velocity and dissipate it gently.
    for (let y=1;y<H-1;y++) for (let x=1;x<W-1;x++) {
      const i=at(x,y), px=x-u[i]*stepScale, py=y-v[i]*stepScale;
      u0[i]=sample(red,px,py)*0.987;
      v0[i]=sample(green,px,py)*0.987;
      pressure0[i]=sample(blue,px,py)*0.987;
    }
    [red,u0]=[u0,red]; [green,v0]=[v0,green]; [blue,pressure0]=[pressure0,blue];
  }

  function draw() {
    if (disposed) return;
    frame=win.requestAnimationFrame(draw);
    const now=win.performance.now();
    if (now-lastFrame<30) return;
    syncSurfaces();
    if (!surfaces.length) { pointer=null; lastFrame=now; return; }
    const dt=lastFrame ? clamp((now-lastFrame)/1000,0.016,0.05) : 0.03;
    lastFrame=now;
    if (pointer) { const p=pointer; pointer=null; splat(p.x,p.y,p.dx,p.dy,p.speed); }
    step(dt);
    const image=layerCtx.createImageData(W,H), px=image.data;
    for (let i=0,j=0;i<count;i++,j+=4) {
      const density=Math.max(red[i],green[i],blue[i]);
      const alpha=clamp((density-0.018)*175,0,118);
      if (alpha<1) { px[j+3]=0; continue; }
      const norm=1/(density+1e-5);
      px[j]=Math.round(clamp(red[i]*norm*0.75+0.12,0,1)*255);
      px[j+1]=Math.round(clamp(green[i]*norm*0.75+0.12,0,1)*255);
      px[j+2]=Math.round(clamp(blue[i]*norm*0.75+0.12,0,1)*255);
      px[j+3]=alpha;
    }
    layerCtx.putImageData(image,0,0);
    for (const s of surfaces) {
      const r=s.rect, c=s.ctx;
      c.setTransform(s.dpr,0,0,s.dpr,0,0); c.clearRect(0,0,r.width,r.height);
      c.globalCompositeOperation="screen";
      c.filter=`blur(${Math.max(7,14/sx)}px) saturate(1.45)`;
      c.globalAlpha=0.42;
      c.drawImage(layer,r.left*sx,r.top*sy,r.width*sx,r.height*sy,0,0,r.width,r.height);
      c.filter=`blur(${Math.max(2,4/sx)}px) saturate(1.2)`;
      c.globalAlpha=0.54;
      c.drawImage(layer,r.left*sx,r.top*sy,r.width*sx,r.height*sy,0,0,r.width,r.height);
      c.globalAlpha=1; c.filter="none"; c.globalCompositeOperation="source-over";
    }
  }

  function move(e) {
    if (disposed || (e.pointerType === "mouse" && e.buttons)) return;
    const zones=safeZones();
    if (!insideZone(e.clientX,e.clientY,zones)) { move.prev=null; pointer=null; return; }
    const prev=move.prev, dx=prev?e.clientX-prev.x:0, dy=prev?e.clientY-prev.y:0;
    move.prev={x:e.clientX,y:e.clientY};
    const speed=Math.hypot(dx,dy);
    if (speed<0.2) return;
    pointer={x:e.clientX,y:e.clientY,dx,dy,speed};
  }
  function dispose() {
    if (disposed) return;
    disposed=true; win.cancelAnimationFrame(frame);
    doc.removeEventListener("pointermove",move,true);
    win.removeEventListener("resize",resize);
    surfaces.forEach(s=>s.canvas.remove()); surfaces=[];
    if (reduced && reducedListener) reduced.removeEventListener("change",reducedListener);
    win.removeEventListener("pagehide",dispose);
    delete win.__pivotSmokeCursor;
  }
  let reducedListener=null;
  win.__pivotSmokeCursor={dispose};
  win.addEventListener("pointermove",move,true);
  win.addEventListener("resize",resize,{passive:true});
  win.addEventListener("pagehide",dispose,{once:true});
  if (reduced) { reducedListener=e=>{if(e.matches)dispose();}; reduced.addEventListener("change",reducedListener); }
  resize(); frame=win.requestAnimationFrame(draw);
})();
</script></body></html>"""


def inject_smokey_cursor() -> None:
    """Mount a lightweight parent-page canvas effect, clipped to hero artwork."""
    components.html(_SMOKE_SCRIPT, width=1, height=1, scrolling=False, tab_index=-1)
