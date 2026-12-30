"""Brand CSS."""
CSS = """<style>
.block-container{padding-top:3.5rem;max-width:1300px}
[data-testid="stSidebar"]{border-right:1px solid #B4957F}
h1,h2,h3{color:#630008;font-family:Georgia,serif}
.hero{background:#630008;color:#EBDAC7;border-radius:14px;padding:20px 28px;margin-bottom:18px}
.hero h1{color:#EBDAC7;margin:0;padding:0;font-size:1.9rem}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:18px}
.card{background:#F9F4EC;border:1px solid #D2BBA5;border-top:4px solid #630008;border-radius:10px;padding:14px;transition:transform .2s}
.card:hover{transform:translateY(-3px)}
.card b{display:block;font-size:1.55rem;color:#630008}
.card small{color:#5B4636}
[data-testid="stImage"] img{border-radius:10px}
footer{visibility:hidden}
.foot{border-top:1px solid #B4957F;margin-top:30px;padding-top:10px;color:#5B4636;font-size:.85rem}
@media (prefers-reduced-motion:reduce){.card{transition:none}}
</style>"""

def cards(items):
    html = "".join(f'<div class="card">{i} {t}<b>{v}</b><small>{d}</small></div>' for i, t, v, d in items)
    return f'<div class="cards">{html}</div>'
