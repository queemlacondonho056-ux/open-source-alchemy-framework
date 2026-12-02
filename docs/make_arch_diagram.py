import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

W, H = 16, 11.6
fig, ax = plt.subplots(figsize=(W, H), dpi=170)
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
fig.patch.set_facecolor('#FFFFFF')

def box(x, y, w, h, fill, edge, lw=1.6, r=0.16, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
        boxstyle='round,pad=0.02,rounding_size=%s' % r,
        linewidth=lw, edgecolor=edge, facecolor=fill, zorder=z))

def arrow(p, q, color='#2F855A', lw=1.7, ms=13):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='<|-|>', mutation_scale=ms,
        linewidth=lw, color=color, zorder=1, shrinkA=1, shrinkB=1))

ax.text(W/2, 11.15, 'Open Source Alchemy Framework — The Soul and its Modules',
        ha='center', va='center', fontsize=19, fontweight='bold', color='#1A202C')
ax.text(W/2, 10.75, 'the Soul drives every module; each module answers with structured context',
        ha='center', va='center', fontsize=10.3, color='#718096', style='italic')

plugins = [
 dict(x=0.75, y=8.15, w=4.45, h=2.05, fill='#FFF7E8', edge='#B7791F',
      title='Personality module',
      rows=[('Soul ->', 'contribute_context(session, text)'),
            ('<- returns', '{"personality": {...}}')],
      foot='lifecycle: on_start / on_stop'),
 dict(x=10.80, y=8.15, w=4.45, h=2.05, fill='#FFF7E8', edge='#B7791F',
      title='Memory module',
      rows=[('Soul ->', 'contribute_context(session, text)'),
            ('<- returns', '{"memories": [...]}')],
      foot='also on_event() when a memory is stored'),
 dict(x=0.75, y=5.05, w=4.45, h=2.05, fill='#FFF7E8', edge='#B7791F',
      title='Wishes module',
      rows=[('Soul ->', 'contribute_context(session, text)'),
            ('<- returns', '{"wishes": [...]}')],
      foot='also on_event() for wish feedback'),
 dict(x=10.80, y=5.05, w=4.45, h=2.05, fill='#EAF2FB', edge='#2B6CB0',
      title='Environment adapters',
      rows=[('Soul ->', 'deliver(intent) -> send(intent)'),
            ('<- event', 'receive(event) -> receive_event()')],
      foot='LocalChat · DesktopPet · Mock'),
]
for p in plugins:
    box(p['x'], p['y'], p['w'], p['h'], p['fill'], p['edge'])
    ax.text(p['x']+0.24, p['y']+p['h']-0.32, p['title'], ha='left', va='center',
            fontsize=11.5, fontweight='bold', color=p['edge'], zorder=4)
    ry = p['y'] + p['h'] - 0.78
    for tag, call in p['rows']:
        ax.text(p['x']+0.24, ry, tag, ha='left', va='center', fontsize=8.6,
                color=p['edge'], fontweight='bold', zorder=4)
        ax.text(p['x']+1.28, ry, call, ha='left', va='center', fontsize=8.5,
                color='#2D3748', family='monospace', zorder=4)
        ry -= 0.42
    ax.text(p['x']+0.24, p['y']+0.26, p['foot'], ha='left', va='center', fontsize=8.2,
            color='#5A6472', style='italic', zorder=4)

SX, SY, SW, SH = 5.55, 5.75, 4.9, 3.35
box(SX-0.10, SY-0.10, SW+0.20, SH+0.20, '#FFFFFF', '#2F855A', lw=1.2, r=0.20, z=2)
box(SX, SY, SW, SH, '#2F855A', '#276749', lw=2.0, r=0.18, z=3)
ax.text(SX+SW/2, SY+SH-0.42, 'SOUL CORE', ha='center', va='center',
        fontsize=15.5, fontweight='bold', color='white', zorder=5)
ax.text(SX+SW/2, SY+SH-0.82, 'SoulCore (ABC) · MockSoulCore', ha='center', va='center',
        fontsize=10.0, color='#E6FFFA', zorder=5)
inner = ['lifecycle  ·  coordination  ·  event processing',
         'build_context()  merges every module contribution',
         'deliver()  applies SafetyPolicy before sending',
         'register_module()  ·  tick()  ·  shutdown()']
yy = SY + SH - 1.30
for line in inner:
    ax.text(SX+SW/2, yy, line, ha='center', va='center', fontsize=8.7,
            color='#F0FFF4', family='monospace', zorder=5)
    yy -= 0.40

arrow((SX, SY+SH-0.55), (5.20, 8.95))
arrow((SX+SW, SY+SH-0.55), (10.80, 8.95))
arrow((SX, SY+0.55), (5.20, 6.05))
arrow((SX+SW, SY+0.55), (10.80, 6.05))

box(1.35, 3.35, 13.3, 0.95, '#F4ECFB', '#6B46C1')
ax.text(1.60, 4.02, 'Protocol layer', ha='left', va='center', fontsize=11.2,
        fontweight='bold', color='#6B46C1', zorder=4)
ax.text(1.60, 3.60, 'dataclasses used as the argument/return type of every call above  ·  protocols/*.schema.json (14 schemas)',
        ha='left', va='center', fontsize=8.5, color='#4A5568', zorder=4)

box(1.35, 2.25, 13.3, 0.85, '#F2F4F6', '#4A5568')
ax.text(1.60, 2.86, 'Resource layer', ha='left', va='center', fontsize=11.2,
        fontweight='bold', color='#4A5568', zorder=4)
ax.text(1.60, 2.48, 'schemas and the blank personality template that the modules load at start-up',
        ha='left', va='center', fontsize=8.5, color='#4A5568', zorder=4)

arrow((W/2, SY), (W/2, 4.32), '#6B46C1')
ax.text(W/2+0.15, 4.95, 'types used by every call', ha='left', fontsize=8.4, color='#6B46C1')
arrow((W/2, 3.35), (W/2, 3.12), '#4A5568', ms=10)

ax.text(W/2, 1.62, 'The Soul is not one module among others: it is the mechanism through which every module, adapter, protocol and resource operates.',
        ha='center', va='center', fontsize=9.6, color='#2D3748', fontweight='bold')
ax.text(W/2, 1.22, 'Arrows are bidirectional: the Soul pulls structured context in, and sends expression intents out.',
        ha='center', va='center', fontsize=8.9, color='#4A5568')
ax.text(W/2, 0.86, 'Mock implementations only. Nothing here claims consciousness; no private persona, memory or asset is included.',
        ha='center', va='center', fontsize=8.7, color='#718096')

fig.tight_layout(pad=0.15)
fig.savefig(r'D:\\DSH\\open-source-alchemy-framework\\docs\\ARCHITECTURE_LAYERS.png', dpi=170, facecolor='#FFFFFF', bbox_inches='tight')
fig.savefig(r'D:\\DSH\\open-source-alchemy-framework\\docs\\ARCHITECTURE_LAYERS.svg', facecolor='#FFFFFF', bbox_inches='tight')
print('SAVED')