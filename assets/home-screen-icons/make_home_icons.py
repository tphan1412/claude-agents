# Image Studio request (Dec 31, 2026): requester=claude-agents (suite), kind=icon_set, purpose="matching home screen icons for House Inventory, Family Hub and Financial Planner", variations=1.
# House style: indigo tile like the page headers, one white 2px-style line glyph (drawn on the 24 grid, scaled), a warm accent dot. No text, no logos.
import cairosvg,os
G={
 "house-inventory":('<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>','<circle cx="20" cy="4.5" r="1.6"/>',"#12B8A6"),
 "family-hub":('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="M12 18c-2.2-1.6-3.6-2.7-3.6-4.1a1.8 1.8 0 0 1 3.6-.6 1.8 1.8 0 0 1 3.6.6c0 1.4-1.4 2.5-3.6 4.1z"/>','<circle cx="18.5" cy="14" r="1.4"/>',"#FF5A5F"),
 "financial-planner":('<path d="M6 19v-5M10.5 19v-8M15 19v-6M19.5 19v-11"/><path d="M3.5 21h17"/>','<circle cx="19.5" cy="4.5" r="1.6"/>',"#FFB020"),
}
os.makedirs("out",exist_ok=True)
for k,(glyph,dot,acc) in G.items():
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4527E6"/><stop offset="1" stop-color="#2E14C9"/></linearGradient>
<radialGradient id="r" cx="1" cy="0" r=".9"><stop offset="0" stop-color="{acc}" stop-opacity=".45"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></radialGradient></defs>
<rect width="1024" height="1024" fill="url(#g)"/><rect width="1024" height="1024" fill="url(#r)"/>
<g transform="translate(212 212) scale(25)" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{glyph}</g>
<g transform="translate(212 212) scale(25)" fill="{acc}">{dot}</g></svg>'''
    open(f"out/{k}.svg","w").write(svg)
    cairosvg.svg2png(bytestring=svg.encode(),write_to=f"out/{k}.png",output_width=1024)
print("ok")
