import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

W, H = 16, 10.6
fig, ax = plt.subplots(figsize=(W, H), dpi=170)
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
fig.patch.set_facecolor('#FFFFFF')

def box(x, y, w, h, fill, edge, lw=1.6, r=0.14, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
        boxstyle='round,pad=0.02,rounding_size=%s' % r,
        linewidth=lw, edgecolor=edge, facecolor=fill, zorder=z))

def arrow(p, q, color='#2F855A', lw=1.6, style='-|>', ls='-', z=1, ms=13):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms,
        linewidth=lw, color=color, linestyle=ls, zorder=z, shrinkA=1, shrinkB=1))

ax.text(W/2, 10.25, 'Open Source Alchemy Framework — Architecture',
        ha='center', va='center', fontsize=18, fontweight='bold', color='#1A202C')
ax.text(W/2, 9.90, 'one soul in two speeds · memory that slowly reshapes personality · three environment layers',
        ha='center', va='center', fontsize=9.8, color='#718096', style='italic')

# core / external divider
ax.plot([11.25, 11.25], [1.15, 9.55], linestyle=(0, (4, 4)), color='#A0AEC0', linewidth=1.2)
ax.text(11.25, 9.68, 'CORE', ha='center', fontsize=8.5, color='#718096', fontweight='bold')
ax.text(13.5, 9.68, 'EXTERNAL', ha='center', fontsize=8.5, color='#718096', fontweight='bold')

# --- soul ---
SX, SY, SW, SH = 4.85, 5.30, 5.50, 2.75
box(SX-0.10, SY-0.10, SW+0.20, SH+0.20, '#FFFFFF', '#2F855A', lw=1.2, r=0.18, z=2)
box(SX, SY, SW, SH, '#2F855A', '#276749', lw=2.0, r=0.16, z=3)
ax.text(SX+SW/2, SY+SH-0.34, 'SOUL', ha='center', va='center', fontsize=14,
        fontweight='bold', color='white', zorder=5)
box(SX+0.26, SY+0.55, 2.35, 1.26, '#276749', '#1C4532', lw=1.2, r=0.10, z=4)
ax.text(SX+0.26+1.175, SY+1.52, 'Fast brain', ha='center', va='center', fontsize=10,
        fontweight='bold', color='#E6FFFA', zorder=5)
ax.text(SX+0.26+1.175, SY+1.20, 'local, always on', ha='center', va='center', fontsize=7.8,
        color='#C6F6D5', zorder=5)
ax.text(SX+0.26+1.175, SY+0.88, 'rhythm · fatigue', ha='center', va='center', fontsize=7.8,
        color='#C6F6D5', zorder=5)
box(SX+2.89, SY+0.55, 2.35, 1.26, '#276749', '#1C4532', lw=1.2, r=0.10, z=4)
ax.text(SX+2.89+1.175, SY+1.52, 'Slow brain', ha='center', va='center', fontsize=10,
        fontweight='bold', color='#E6FFFA', zorder=5)
ax.text(SX+2.89+1.175, SY+1.20, 'LLM, called on demand', ha='center', va='center', fontsize=7.8,
        color='#C6F6D5', zorder=5)
ax.text(SX+2.89+1.175, SY+0.88, 'reasoning · wording', ha='center', va='center', fontsize=7.8,
        color='#C6F6D5', zorder=5)
ax.text(SX+SW/2, SY+0.28, 'lifecycle · coordination · event processing · delivery policy',
        ha='center', va='center', fontsize=7.6, color='#C6F6D5', family='monospace', zorder=5)

# --- personality ---
box(6.30, 8.35, 2.85, 0.95, '#FFF7E8', '#B7791F')
ax.text(7.72, 9.08, 'Personality', ha='center', va='center', fontsize=11,
        fontweight='bold', color='#B7791F', zorder=4)
ax.text(7.72, 8.63, 'initial character sheet', ha='center', va='center', fontsize=8, color='#4A5568', zorder=4)
arrow((7.30, 8.35), (6.95, 8.06), '#B7791F')
ax.text(8.10, 8.22, 'shapes', ha='left', va='center', fontsize=7.8, color='#B7791F')

# --- memory ---
box(0.85, 6.65, 3.05, 1.10, '#FFF7E8', '#B7791F')
ax.text(2.37, 7.48, 'Memory', ha='center', va='center', fontsize=11,
        fontweight='bold', color='#B7791F', zorder=4)
ax.text(2.37, 7.10, 'store + feedback', ha='center', va='center', fontsize=8, color='#4A5568', zorder=4)
ax.text(2.37, 6.83, 'layered · decay', ha='center', va='center', fontsize=7.6, color='#718096', zorder=4)
arrow((3.90, 7.20), (SX, 7.20), '#B7791F')
ax.text(4.35, 7.34, 'context', ha='center', va='center', fontsize=7.6, color='#B7791F')
arrow((2.37, 7.75), (6.30, 8.75), '#B7791F', lw=1.2, ls=(0, (4, 3)), ms=11)
ax.text(4.05, 8.36, 'slow influence', ha='center', va='center', fontsize=7.6, color='#B7791F')

# --- rhythm / fatigue ---
box(0.85, 3.60, 3.05, 1.05, '#EDF2F7', '#4A5568')
ax.text(2.37, 4.38, 'Rhythm · fatigue', ha='center', va='center', fontsize=10.5,
        fontweight='bold', color='#2D3748', zorder=4)
ax.text(2.37, 3.98, 'the internal trigger', ha='center', va='center', fontsize=8, color='#4A5568', zorder=4)
arrow((3.90, 4.15), (SX+0.10, 5.55), '#4A5568', lw=1.2, ls=(0, (4, 3)), ms=11)
ax.text(4.30, 4.72, 'initiates', ha='center', va='center', fontsize=7.6, color='#4A5568')

# --- wishes ---
box(5.60, 2.45, 4.05, 1.00, '#FFF7E8', '#B7791F')
ax.text(7.62, 3.18, 'Wishes', ha='center', va='center', fontsize=11,
        fontweight='bold', color='#B7791F', zorder=4)
ax.text(7.62, 2.76, 'emergent goals, recorded as they form', ha='center', va='center', fontsize=7.9, color='#4A5568', zorder=4)
arrow((7.62, SY), (7.62, 3.45), '#2F855A', style='<|-|>', z=5)

# --- environment interface (3 layers) ---
box(11.60, 5.00, 3.90, 3.30, '#EAF2FB', '#2B6CB0')
ax.text(13.55, 8.05, 'Environment interface', ha='center', va='center', fontsize=11,
        fontweight='bold', color='#2B6CB0', zorder=4)
rows = [('1', 'embodied  ·  robot', 'not implemented'),
        ('2', 'desktop pet  ·  chat', 'virtual body'),
        ('3', 'social platforms', 'rate · approval')]
ry = 7.42
for num, label, note in rows:
    box(11.78, ry-0.52, 3.54, 0.62, '#FFFFFF', '#90CDF4', lw=1.0, r=0.08, z=4)
    ax.text(11.95, ry-0.21, num, ha='center', va='center', fontsize=8.5,
            fontweight='bold', color='#2B6CB0', zorder=5)
    ax.text(12.18, ry-0.13, label, ha='left', va='center', fontsize=8.2, color='#2D3748', zorder=5)
    ax.text(12.18, ry-0.38, note, ha='left', va='center', fontsize=7.2, color='#718096', zorder=5)
    ry -= 0.86

box(11.60, 2.75, 3.90, 0.95, '#F7FAFC', '#A0AEC0')
ax.text(13.55, 3.40, 'External environment', ha='center', va='center', fontsize=10,
        fontweight='bold', color='#4A5568', zorder=4)
ax.text(13.55, 3.05, 'people, platforms, the physical world', ha='center', va='center', fontsize=7.4, color='#718096', zorder=4)
arrow((13.55, 5.00), (13.55, 3.70), '#A0AEC0', style='<|-|>', ms=11)

# soul <-> environment
arrow((10.35, 7.35), (11.60, 7.06), '#2B6CB0', ms=12)
ax.text(11.20, 7.56, 'proactive', ha='right', va='center', fontsize=7.6, color='#2B6CB0')
arrow((11.60, 6.10), (10.35, 6.10), '#2B6CB0', ms=12)
ax.text(11.20, 5.86, 'feedback', ha='right', va='center', fontsize=7.6, color='#2B6CB0')

# --- bottom bands ---
box(0.85, 1.35, 10.20, 0.62, '#F4ECFB', '#6B46C1', lw=1.2, r=0.08)
ax.text(1.05, 1.66, 'Protocol layer', ha='left', va='center', fontsize=9, fontweight='bold', color='#6B46C1', zorder=4)
ax.text(2.95, 1.66, 'dataclasses + 14 JSON Schemas  ·  every call above is typed by them',
        ha='left', va='center', fontsize=7.4, color='#4A5568', zorder=4)
box(0.85, 0.55, 10.20, 0.62, '#F2F4F6', '#4A5568', lw=1.2, r=0.08)
ax.text(1.05, 0.86, 'Resource layer', ha='left', va='center', fontsize=9, fontweight='bold', color='#4A5568', zorder=4)
ax.text(2.95, 0.86, 'oaf.resources  ·  protocols/  ·  templates/blank_personality/',
        ha='left', va='center', fontsize=7.4, color='#4A5568', zorder=4)

ax.text(7.9, 0.18, 'The Soul is the mechanism every module, adapter, protocol and resource operates through. Mock implementations only.',
        ha='center', va='center', fontsize=8.2, color='#718096')

fig.tight_layout(pad=0.2)
fig.savefig(r'D:\\DSH\\open-source-alchemy-framework\\docs\\ARCHITECTURE_LAYERS.png', dpi=170, facecolor='#FFFFFF', bbox_inches='tight')
fig.savefig(r'D:\\DSH\\open-source-alchemy-framework\\docs\\ARCHITECTURE_LAYERS.svg', facecolor='#FFFFFF', bbox_inches='tight')
print('SAVED')