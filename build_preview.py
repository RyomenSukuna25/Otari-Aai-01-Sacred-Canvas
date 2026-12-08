from pathlib import Path
import base64,re,json
p=Path(__file__).resolve().parent
html=(p/'index.html').read_text(); css=(p/'style.css').read_text(); js=(p/'script.js').read_text()
def embed(m):
 return 'data:image/webp;base64,'+base64.b64encode((p/m.group(0)).read_bytes()).decode()
css=re.sub(r'images/[a-z]+\.webp',embed,css); html=re.sub(r'images/[a-z]+\.webp',embed,html)
assets={n.name:'data:image/webp;base64,'+base64.b64encode(n.read_bytes()).decode() for n in (p/'images').glob('*.webp')}
js=js.replace("'images/'+works[art][1]",json.dumps(assets)+'[works[art][1]]')
html=html.replace('<link rel="stylesheet" href="style.css">','<style>'+css+'</style>').replace('<script src="script.js"></script>','<script>'+js+'</script>')
(p/'preview.html').write_text(html)
