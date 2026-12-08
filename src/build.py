# Gera index.html a partir dos arquivos em content/*.json (editados pelo painel Pages CMS).
# Rode localmente com: python3 src/build.py   (a Vercel roda isso a cada alteração salva no painel)
import json, html, os, re, struct
from urllib.parse import quote

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def load(n):
    with open(os.path.join(ROOT, 'content', n + '.json'), encoding='utf-8') as f: return json.load(f)

G, MS = load('geral'), load('mensagens')
HOME, SOB, CEO, ADR = load('inicio'), load('sobre'), load('ceo'), load('adriana')
DIF, EXP, CAT = load('diferenciais'), load('experiencia'), load('catalogo')
CIL, SBR, MAN = load('cilios'), load('sobrancelhas'), load('manutencoes')
MAP, IMP, RES, VID = load('mapping'), load('importante'), load('resultados'), load('videos')
FBK, CUR, AGE, LOC, ROD = load('feedbacks'), load('curso'), load('agendamento'), load('local'), load('rodape')

def on(d): return d.get('mostrar', True) is not False
def esc(s): return html.escape(str(s or ''), quote=True)
def P(p): return str(p or '').lstrip('/')

BANDEIRAS = '<svg class="bandeira" viewBox="0 0 30 21" role="img" aria-label="Brasil"><path fill="#009b3a" d="M0 0h30v21H0z"/><path fill="#fedf00" d="M15 2.5 27.5 10.500 15 18.500 2.500 10.500z"/><circle cx="15" cy="10.500" r="4.3" fill="#002776"/></svg><svg class="bandeira" viewBox="0 0 30 21" role="img" aria-label="Rússia"><path fill="#fff" d="M0 0h30v7H0z"/><path fill="#0039a6" d="M0 7h30v7H0z"/><path fill="#d52b1e" d="M0 14h30v7H0z"/></svg><svg class="bandeira" viewBox="0 0 30 21" role="img" aria-label="Estados Unidos"><path fill="#fff" d="M0 0h30v21H0z"/><path fill="#b22234" d="M0 0h30v1.62H0z"/><path fill="#b22234" d="M0 3h30v1.62H0z"/><path fill="#b22234" d="M0 6h30v1.62H0z"/><path fill="#b22234" d="M0 9h30v1.62H0z"/><path fill="#b22234" d="M0 12h30v1.62H0z"/><path fill="#b22234" d="M0 15h30v1.62H0z"/><path fill="#b22234" d="M0 18h30v1.62H0z"/><path fill="#3c3b6e" d="M0 0h13v11H0z"/><circle cx="2" cy="2.0" r=".7" fill="#fff"/><circle cx="2" cy="5.4" r=".7" fill="#fff"/><circle cx="2" cy="8.8" r=".7" fill="#fff"/><circle cx="5" cy="2.0" r=".7" fill="#fff"/><circle cx="5" cy="5.4" r=".7" fill="#fff"/><circle cx="5" cy="8.8" r=".7" fill="#fff"/><circle cx="8" cy="2.0" r=".7" fill="#fff"/><circle cx="8" cy="5.4" r=".7" fill="#fff"/><circle cx="8" cy="8.8" r=".7" fill="#fff"/><circle cx="11" cy="2.0" r=".7" fill="#fff"/><circle cx="11" cy="5.4" r=".7" fill="#fff"/><circle cx="11" cy="8.8" r=".7" fill="#fff"/></svg>'

def fmt(s):
    """texto simples -> HTML: *destaque* vira itálico dourado, linha nova vira quebra, {bandeiras} vira as bandeiras."""
    out = esc(s)
    out = re.sub(r'\*(.+?)\*', r'<em>\1</em>', out, flags=re.S)
    out = out.replace('\n', '<br>').replace('{bandeiras}', BANDEIRAS)
    return out
def plain(s): return re.sub(r'\s+', ' ', re.sub(r'\*', '', str(s or ''))).replace('{bandeiras}', '').strip()
def linhas(s): return [x.strip() for x in str(s or '').split('\n') if x.strip()]

def exists(p): return os.path.isfile(os.path.join(ROOT, P(p)))
def png_size(p):
    try:
        with open(os.path.join(ROOT, P(p)), 'rb') as f: h = f.read(24)
        if h[:8] == b'\x89PNG\r\n\x1a\n': return struct.unpack('>II', h[16:24])
    except Exception: pass
    return None
def img(path, alt, cls='', sizes='(max-width:800px) 92vw, 40vw', lazy=True):
    src = P(path); small = re.sub(r'\.webp$', '-s.webp', src)
    ss = f' srcset="{esc(small)} 540w, {esc(src)} 1080w" sizes="{sizes}"' if src.endswith('.webp') and small != src and exists(small) else ''
    return (f'<img class="{cls}" src="{esc(src)}"{ss} width="800" height="1000" alt="{esc(alt)}" ' + ('loading="lazy" decoding="async"' if lazy else 'fetchpriority="high"') + '>')
def logo(path, alt, cls='', lazy=False):
    d = png_size(path); wh = f' width="{d[0]}" height="{d[1]}"' if d else ''
    return f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{esc(P(path))}"{wh} alt="{esc(alt)}"' + (' loading="lazy"' if lazy else '') + '>'

FONE = re.sub(r'\D', '', G['whatsapp'])
INSTA = G['instagram_url']; DRIVE = G['pdf_url']; APPLE = LOC['apple_maps_url']
URL = G['dominio'] if G['dominio'].endswith('/') else G['dominio'] + '/'
M = G['marca']
def wa(k, txt=None): return f'https://api.whatsapp.com/send?phone={FONE}&text={quote(txt if txt is not None else MS["prefixo"] + MS[k])}'
def ext(url, label, cls='btn', extra=''): return f'<a class="{cls}" href="{esc(url)}" target="_blank" rel="noopener" {extra}>{label}</a>'

# ---------- procedimentos ----------
def agendar(nome): return f'<a class="btn" href="#agendar" data-proc="{esc(nome)}">{esc(CAT["botao_agendar"])}<span class="sr"> procedimento: {esc(nome)}</span></a>'
def duvida(nome): return ext(wa(None, MS['prefixo'] + MS['duvida_procedimento'].replace('{nome}', nome)), f'{esc(CAT["botao_duvida"])}<span class="sr"> sobre {esc(nome)}</span>', 'lnk')
SIMBOLO = f'<img class="selo" src="{esc(P(M["simbolo_claro"]))}" alt="" loading="lazy">'
def vitrine(grupo, rotulo, itens, cilios=False):
    out = []
    for k, it in enumerate(itens):
        ident, nome, preco, foto = f'{grupo}{k}', it.get('nome', ''), (it.get('preco') or '').strip(), it.get('foto')
        valor = esc(preco) if preco else f'<small>{esc(CAT["sem_valor"])}</small>'
        alt = it.get('alt') or (('Resultado de ' + nome) if cilios else nome)
        midia = (f'<figure class="vt-foto">{img(foto, alt, sizes="(max-width:1000px) 92vw, 30vw")}</figure>' if foto
                 else f'<div class="vt-foto vt-selo" aria-hidden="true">{SIMBOLO}</div>')
        texto = ''.join(f'<p>{esc(d)}</p>' for d in linhas(it.get('descricao'))) or f'<p>{esc(CAT["sem_descricao"])}</p>'
        ficha = f'<p class="ficha">{esc(it["ficha"])}</p>' if it.get('ficha') else ''
        out.append(f'''<div class="item" style="--i:{k+1}">
<h4><button type="button" class="vt-btn" id="b-{ident}" aria-controls="p-{ident}" aria-expanded="true"><span class="vt-nome">{esc(nome)}</span><span class="vt-preco">{valor}</span></button></h4>
<div class="vt-painel" id="p-{ident}" role="region" aria-labelledby="b-{ident}">{midia}<div class="vt-info"><p class="vt-titulo" aria-hidden="true">{esc(nome)}</p>{ficha}{texto}<p class="preco">{valor}</p><div class="acts">{agendar(nome)}{duvida(nome)}</div></div></div></div>''')
    return f'<div class="vitrine" style="--n:{len(itens)}" aria-label="{rotulo}" role="group">{"".join(out)}</div>'

procs_c = [i['nome'] for i in CIL['itens']]; procs_s = [i['nome'] for i in SBR['itens']]
procs_m = ['Manutenção ' + i['nome'] for i in MAN['itens']]
def opts(label, l): return f'<optgroup label="{esc(label)}">' + ''.join(f'<option>{esc(x)}</option>' for x in l) + '</optgroup>'

# ---------- menu ----------
MENU = G['menu']
NAV = [('sobre', on(SOB)), ('ceo', on(CEO)), ('adriana', on(ADR)), ('catalogo', True), ('resultados', on(RES)), ('feedbacks', on(FBK)), ('curso', on(CUR)), ('local', on(LOC))]
nav = ''.join(f'<a href="#{a}">{esc(MENU[a])}</a>' for a, v in NAV if v)

# ---------- mídia ----------
def video(src, poster, label, auto=True, tag=''):
    po = f' poster="{esc(P(poster))}"' if poster else ''
    return (f'<button type="button" class="vd mask rv" data-video="{esc(P(src))}" aria-label="{esc(tag or VID["selo_padrao"])}: {esc(label)}">'
            f'<video muted loop playsinline preload="{"none" if poster else "metadata"}"{po} {"data-auto" if auto else ""} src="{esc(P(src))}" tabindex="-1" aria-hidden="true"></video>'
            f'<span class="play" aria-hidden="true">{esc(tag or VID["selo_padrao"])}</span></button>')
def foto_botao(f, sizes='(max-width:900px) 48vw, 24vw'):
    return f'<button type="button" class="ph mask rv" data-zoom="{esc(P(f["foto"]))}" aria-label="Ampliar: {esc(f.get("alt"))}">{img(f["foto"], f.get("alt"), sizes=sizes)}</button>'

gal = ''.join(foto_botao(f) for f in RES['fotos'])
vids = ''.join(video(v['arquivo'], v.get('poster'), v.get('legenda', 'vídeo do studio'), v.get('autoplay', True), v.get('selo', '')) for v in VID['videos'])
fbs = ''.join(f'''<figure class="depo{' longo' if len(d['texto'])>180 else ''}"><img src="{esc(P(M['simbolo_escuro']))}" alt="" width="30" height="48" loading="lazy"><blockquote><p>{esc(d['texto'])}</p></blockquote><figcaption>{esc(d.get('autor') or 'Cliente')}</figcaption></figure>''' for d in FBK['depoimentos'])

ADRI_WA = f'https://api.whatsapp.com/send?phone={re.sub(chr(92)+"D", "", ADR["whatsapp"])}&text=' + quote(ADR['mensagem'])
adri_f = ''.join(foto_botao(f) for f in ADR['fotos'])
adri_b = ''.join(f'<figure class="ph mask rv">{img(f["foto"], f.get("alt"), sizes="(max-width:900px) 92vw, 30vw")}</figure>' for f in ADR['bastidores'])
adri_v = ''.join(video(v['arquivo'], v.get('poster'), v.get('legenda', 'vídeo de trabalho'), v.get('autoplay', True), v.get('selo', '')) for v in ADR['videos'])

# ---------- SEO e cores ----------
OG = URL + P(M['imagem_compartilhamento']) + '?v=2'
title, desc = G['seo_titulo'], G['seo_descricao']
ld = {"url": URL, "image": OG, "@context": "https://schema.org", "@type": "BeautySalon", "name": G['nome'], "slogan": G['slogan'], "telephone": "+" + FONE,
 "founder": {"@type": "Person", "name": G['ceo_nome'], "jobTitle": G['ceo_cargo']}, "taxID": G['cnpj'],
 "address": {"@type": "PostalAddress", "streetAddress": G['endereco_rua'], "addressLocality": G['endereco_cidade'], "addressRegion": G['endereco_uf'], "postalCode": G['endereco_cep'], "addressCountry": "BR"},
 "areaServed": G['area_atendida'], "sameAs": [INSTA], "priceRange": G['faixa_preco']}
if on(ADR): ld["employee"] = {"@type": "Person", "name": plain(ADR['titulo']), "jobTitle": ADR['cargo_schema'], "sameAs": [ADR['instagram_url']]}
cores = ''.join(f'--{k}:{v};' for k, v in G['cores'].items() if re.fullmatch(r'#[0-9a-fA-F]{3,8}', str(v).strip()))
tema = f'<style>:root{{{cores}}}</style>' if cores else ''
SITE = {"fone": FONE, "abertura": MS['formulario_abertura'], "fechamento": MS['formulario_fechamento'], "manha": AGE['periodos'][0] if AGE['periodos'] else 'Manhã'}
Q = quote(G['endereco_busca']); QP = quote(LOC['busca_mapa'])
END_LINHAS = G['endereco'].replace('\n', '<br>')
def sec_dados(): return ''

# ---------- seções ----------
S = {}
S['sobre'] = f'''<section id="sobre" class="sec split" data-wa="sobre">
 <figure class="ph mask rv">{img(SOB['foto'], SOB['foto_alt'])}</figure>
 <div class="rv txt">
  <h2>{fmt(SOB['titulo'])}</h2>
  <p class="big">{esc(SOB['destaque'])}</p>
  {''.join(f'<p>{esc(p)}</p>' for p in SOB['paragrafos'])}
  <p class="bem">{esc(SOB['boas_vindas'])}</p>
  <div class="cta">{ext(wa('sobre'), esc(SOB['botao']))}{ext(INSTA, esc(G['instagram_nome']), 'lnk')}</div>
 </div>
</section>''' if on(SOB) else ''
S['ceo'] = f'''<section id="ceo" class="sec ceo dark curva" data-wa="ceo">
 <div class="rv txt">
  <p class="cargo">{esc(CEO['cargo'])}</p>
  <h2>{fmt(CEO['titulo'])}</h2>
  <ul class="cred">{''.join(f'<li>{fmt(c)}</li>' for c in CEO['credenciais'])}</ul>
  <div class="cta">{ext(wa('ceo'), esc(CEO['botao']), 'btn light')}<a class="lnk" href="#curso">{esc(CEO['link'])}</a></div>
 </div>
 <figure class="ph mask rv moldura">{img(CEO['foto'], CEO['foto_alt'])}</figure>
</section>''' if on(CEO) else ''
S['adriana'] = f'''<section id="adriana" class="sec plum curva adriana" data-wa="adriana">
 <div class="adr-topo">
  <figure class="ph mask rv moldura">{img(ADR['foto'], ADR['foto_alt'])}</figure>
  <div class="rv txt">
   <div class="adr-selo">{logo(ADR['logo'], ADR['logo_alt'], 'adr-logo', True)}</div>
   <h2>{fmt(ADR['titulo'])}</h2>
   <ul class="cred">{''.join(f'<li>{fmt(c)}</li>' for c in ADR['credenciais'])}</ul>
   <div class="cta">{ext(ADRI_WA, esc(ADR['botao']), 'btn light')}{ext(ADR['instagram_url'], esc(ADR['instagram_nome']), 'lnk')}</div>
  </div>
 </div>
 <header class="cab rv"><h2>{fmt(ADR['titulo_galeria'])}</h2><p>{esc(ADR['texto_galeria'])}</p></header>
 <div class="adr-grade">{adri_f}</div>
 <div class="adr-grade adr-vid">{adri_v}</div>
 <header class="cab rv"><h2>{fmt(ADR['titulo_bastidores'])}</h2></header>
 <div class="adr-grade tres">{adri_b}</div>
 <div class="cta meio">{ext(ADRI_WA, esc(ADR['botao_final']), 'btn light')}</div>
</section>''' if on(ADR) else ''
S['diferenciais'] = f'''<section id="diferenciais" class="sec dark" data-wa="diferenciais">
 <h2 class="rv">{fmt(DIF['titulo'])}</h2>
 <div class="difs">
  {''.join(f'<article class="rv"><h3>{esc(a["titulo"])}</h3><p>{fmt(a["texto"])}</p></article>' for a in DIF['itens'])}
 </div>
</section>''' if on(DIF) else ''
S['experiencia'] = f'''<section id="experiencia" class="sec curva" data-wa="experiencia">
 <div class="duo">
  {''.join(f'<article class="rv"><figure class="ph mask">{img(c["foto"], c.get("alt"))}</figure><h2>{esc(c["titulo"])}</h2><p>{esc(c["texto"])}</p></article>' for c in EXP['cartoes'])}
 </div>
</section>''' if on(EXP) else ''
manut = ''.join(f'<article><h4>{esc(i["nome"])}</h4><dl>' + ''.join(f'<div><dt>{esc(l["prazo"])}</dt><dd>{esc(l["preco"])}</dd></div>' for l in i['linhas']) + f'</dl>{agendar("Manutenção " + i["nome"])}</article>' for i in MAN['itens'])
S['catalogo'] = f'''<section id="catalogo" class="sec dark" data-wa="catalogo">
 <header class="cab rv"><p class="olho">{esc(CAT['etiqueta'])}</p><h2>{fmt(CAT['titulo'])}</h2><p>{esc(CAT['texto'])}</p></header>
 <div class="tempos rv">{''.join(f'<p><strong>{esc(t["tempo"])}</strong>{esc(t["texto"])}</p>' for t in CAT['tempos'])}</div>
 <div class="tabs" role="tablist" aria-label="Categorias de procedimentos">
  <button type="button" role="tab" id="t-c" aria-controls="a-c" aria-selected="true">{esc(CAT['aba_cilios'])}</button>
  <button type="button" role="tab" id="t-s" aria-controls="a-s" aria-selected="false" tabindex="-1">{esc(CAT['aba_sobrancelhas'])}</button>
  <button type="button" role="tab" id="t-m" aria-controls="a-m" aria-selected="false" tabindex="-1">{esc(CAT['aba_manutencoes'])}</button>
 </div>
 <div role="tabpanel" id="a-c" aria-labelledby="t-c">
  <h3 class="sr">Extensão e outros procedimentos para cílios</h3>
  {vitrine('c', 'Procedimentos para cílios', CIL['itens'], True)}
 </div>
 <div role="tabpanel" id="a-s" aria-labelledby="t-s">
  <h3 class="sr">{esc(CAT['aba_sobrancelhas'])}</h3>
  {vitrine('s', 'Procedimentos para sobrancelhas', SBR['itens'])}
 </div>
 <div role="tabpanel" id="a-m" aria-labelledby="t-m">
  <h3 class="sub">{esc(CAT['titulo_manutencoes'])}</h3>
  <div class="manut">{manut}</div>
 </div>
 <p class="pdf">{ext(DRIVE, esc(CAT['botao_pdf']), 'lnk')}</p>
</section>'''
S['mapping'] = f'''<section id="mapping" class="sec perola curva" data-wa="mapping">
 <header class="cab rv"><h2>{fmt(MAP['titulo'])}</h2><p>{esc(MAP['texto'])}</p></header>
 <div class="cards tres maps">
  {''.join(f'<article class="rv"><figure class="ph mask">{img(c["foto"], c.get("alt"))}</figure><h3>{esc(c["titulo"])}</h3><p>{esc(c["texto"])}</p></article>' for c in MAP['cartoes'])}
 </div>
 <div class="cta meio">{ext(wa('mapping'), esc(MAP['botao']))}</div>
</section>''' if on(MAP) else ''
S['importante'] = f'''<section id="importante" class="sec split inv plum" data-wa="importante">
 <div class="rv txt"><h2>{fmt(IMP['titulo'])}</h2>
  <ol class="regras">{''.join(f'<li>{esc(r)}</li>' for r in IMP['regras'])}</ol>
  <div class="cta">{ext(wa('importante'), esc(IMP['botao']))}</div></div>
 <figure class="ph mask rv">{img(IMP['foto'], IMP['foto_alt'])}</figure>
</section>''' if on(IMP) else ''
S['resultados'] = f'''<section id="resultados" class="sec dark curva" data-wa="resultados">
 <header class="cab rv"><h2>{fmt(RES['titulo'])}</h2><p>{esc(RES['texto'])}</p></header>
 <div class="galeria">{gal}</div>
 <div class="cta meio">{ext(wa('resultados'), esc(RES['botao']), 'btn light')}</div>
</section>''' if on(RES) else ''
SETA_E = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 4 7 12l8 8"/></svg>'; SETA_D = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 4 8 8-8 8"/></svg>'
S['videos'] = f'''<section id="videos" class="sec ameixa dark" data-wa="videos">
 <header class="cab rv"><h2>{fmt(VID['titulo'])}</h2><p>{esc(VID['texto'])}</p></header>
 <div class="carro" role="group" aria-roledescription="carrossel" aria-label="Vídeos do studio">
  <div class="trilho" id="trilho">{vids.replace('class="vd mask rv"', 'class="vd slide"')}</div>
  <div class="ctrl"><button type="button" id="v-ant" aria-label="Vídeo anterior">{SETA_E}</button><p id="v-num" aria-live="polite">1 de {len(VID['videos'])}</p><button type="button" id="v-prox" aria-label="Próximo vídeo">{SETA_D}</button><button type="button" id="v-pausa" aria-pressed="false">Pausar</button></div>
 </div>
 <div class="cta meio">{ext(wa('videos'), esc(VID['botao']))}</div>
</section>''' if on(VID) else ''
S['feedbacks'] = f'''<section id="feedbacks" class="sec perola curva" data-wa="feedbacks">
 <header class="cab rv"><h2>{fmt(FBK['titulo'])}</h2><p>{esc(FBK['texto'])}</p></header>
 <div class="mural rv" id="mural" role="group" aria-roledescription="carrossel" aria-label="Depoimentos de clientes">
  <div class="janela"><div class="depos" id="depos">{fbs}</div></div>
  <div class="ctrl claro" id="d-ctrl"><button type="button" id="d-ant" aria-label="Depoimentos anteriores">{SETA_E}</button><p id="d-num" aria-live="polite"></p><button type="button" id="d-prox" aria-label="Próximos depoimentos">{SETA_D}</button></div>
 </div>
 <div class="cta meio">{ext(wa('feedbacks'), esc(FBK['botao']))}</div>
</section>''' if on(FBK) else ''
S['curso'] = f'''<section id="curso" class="sec split plum curva" data-wa="curso">
 <figure class="ph mask rv">{img(CUR['foto'], CUR['foto_alt'])}</figure>
 <div class="rv txt"><h2>{fmt(CUR['titulo'])}</h2><p class="big">{esc(CUR['destaque'])}</p>
  <ul class="cred">{''.join(f'<li>{esc(x)}</li>' for x in CUR['lista'])}</ul>
  <div class="cta">{ext(wa('curso'), esc(CUR['botao']), 'btn light')}</div></div>
</section>''' if on(CUR) else ''
S['agendar'] = f'''<section id="agendar" class="sec agenda" data-wa="agendar">
 <div class="ag-info rv"><h2>{fmt(AGE['titulo'])}</h2>
  <p>{esc(AGE['texto'])}</p>
  <p><strong>{esc(AGE['aviso_destaque'])}</strong><br>{esc(AGE['aviso_linha'])}</p>
  <p>{esc(AGE['conversar'])}</p>{ext(wa('agendar'), esc(AGE['botao_whatsapp']), 'lnk')}
 </div>
 <form id="form" class="rv" novalidate>
  <label class="full">{esc(AGE['campo_nome'])}<input name="nome" autocomplete="name" required></label>
  <label>{esc(AGE['campo_cpf'])}<input name="cpf" inputmode="numeric" placeholder="000.000.000-00" maxlength="14" required></label>
  <label>{esc(AGE['campo_telefone'])}<input name="tel" type="tel" autocomplete="tel-national" placeholder="(61) 90000-0000" maxlength="15" required></label>
  <label class="full">{esc(AGE['campo_email'])}<input name="email" type="email" autocomplete="email" required></label>
  <label class="full">{esc(AGE['campo_procedimento'])}<select name="proc" required><option value="">{esc(AGE['selecione'])}</option>{opts(CAT['aba_cilios'], procs_c)}{opts(CAT['aba_sobrancelhas'], procs_s)}{opts(CAT['aba_manutencoes'], procs_m)}</select></label>
  <label>{esc(AGE['campo_data'])}<input name="data" type="date" required></label>
  <label>{esc(AGE['campo_horario'])}<select name="hora" required aria-describedby="hora-dica"><option value="">{esc(AGE['selecione'])}</option>{''.join(f'<option>{esc(p)}</option>' for p in AGE['periodos'])}</select><small id="hora-dica">{esc(AGE['dica_horario'])}</small></label>
  <label class="check full"><input type="checkbox" name="ok" required><span>{esc(AGE['autorizacao'])}</span></label>
  <p id="erro" class="full" role="alert"></p>
  <button class="btn full" type="submit">{esc(AGE['botao_enviar'])}</button>
 </form>
</section>'''
S['local'] = f'''<section id="local" class="sec dark curva local" data-wa="local">
 <div class="rv txt"><h2>{fmt(LOC['titulo'])}</h2>
  <address>{END_LINHAS}</address>
  <table><caption>{esc(LOC['atendimento_titulo'])}</caption>{''.join(f'<tr><th>{esc(h["dia"])}</th><td>{esc(h["info"])}</td></tr>' for h in LOC['horarios'])}</table>
  <div class="cta">{ext('https://www.google.com/maps/search/?api=1&query=' + QP + '&query_place_id=' + esc(LOC['google_place_id']), esc(LOC['botao_google']))}{ext(APPLE, esc(LOC['botao_apple']), 'lnk')}</div>
 </div>
 <div class="mapa rv"><iframe title="Mapa: {esc(G['endereco_busca'])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q={QP}&amp;z=17&amp;hl=pt-BR&amp;output=embed"></iframe></div>
</section>''' if on(LOC) else ''

page = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">
<meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:site_name" content="{esc(G['nome'])}"><meta property="og:url" content="{esc(URL)}"><link rel="canonical" href="{esc(URL)}">
<meta property="og:image" content="{esc(OG)}"><meta property="og:image:secure_url" content="{esc(OG)}"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(M['logo_alt'])}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{esc(OG)}">
<meta name="theme-color" content="{esc(G['cores'].get('obs', '#141116'))}">
<link rel="icon" href="{esc(P(M['icone']))}"><link rel="apple-touch-icon" href="{esc(P(M['icone_apple']))}">
<link rel="preload" href="assets/font/cg-300-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">{tema}
<script>document.documentElement.classList.add('js');window.SITE={json.dumps(SITE, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<div id="intro" aria-hidden="true">
 <div class="lid top"></div><div class="lid bot"></div>
 <div class="intro-logo"><img class="i-sym" src="{esc(P(M['simbolo_claro']))}" alt=""><img class="i-nome" src="{esc(P(M['nome_claro']))}" alt=""><img class="i-ass" src="{esc(P(M['assinatura']))}" alt=""></div>
 <button type="button" id="skip" tabindex="-1">pular</button>
</div>
<a class="skiplink" href="#conteudo">Ir para o conteúdo</a>
<div id="progress" aria-hidden="true"></div>
<header id="topo">
 <a class="brand" href="#inicio" aria-label="{esc(G['nome'])}, início"><img class="b-sym" src="{esc(P(M['simbolo_claro']))}" alt=""><img class="b-nome" src="{esc(P(M['nome_claro']))}" alt="{esc(G['nome'])}"></a>
 <nav id="menu" aria-label="Principal">{nav}<a class="btn light" href="#agendar">{esc(MENU['botao'])}</a></nav>
 <button type="button" id="burger" aria-expanded="false" aria-controls="menu"><span class="tr" aria-hidden="true"></span><span class="rot">Menu</span></button>
</header>
<main id="conteudo">

<section id="inicio" class="hero dark" data-wa="inicio">
 <div class="hero-txt">
  {logo(M['logo'], M['logo_alt'], 'hero-logo h1')}
  <h1 class="h2">{fmt(HOME['titulo'])}</h1>
  <p class="lead h3">{esc(HOME['texto'])}</p>
  <div class="cta h4"><a class="btn light" href="#agendar">{esc(HOME['botao_principal'])}</a><a class="btn ghost" href="#catalogo">{esc(HOME['botao_secundario'])}</a></div>
 </div>
 <div class="hero-vis">
  <div class="hero-foto">{img(HOME['foto'], HOME['foto_alt'], sizes='(max-width:900px) 90vw, 40vw', lazy=False)}</div>
  <p class="hero-tag">{esc(HOME['frase'])}</p>
 </div>
</section>

<div class="faixa" aria-label="Credenciais"><ul>{''.join(f'<li>{esc(c)}</li>' for c in HOME['credenciais'])}</ul></div>

{S['sobre']}

{S['ceo']}

{S['adriana']}

{S['diferenciais']}

{S['experiencia']}

{S['catalogo']}

{S['mapping']}

{S['importante']}

{S['resultados']}

{S['videos']}

{S['feedbacks']}

{S['curso']}

{S['agendar']}

{S['local']}
</main>

<footer class="dark" data-wa="rodape">
 <p class="obrigada rv">{esc(ROD['agradecimento'])}<br><span>{esc(ROD['agradecimento_texto'])}</span></p>
 <div class="f-grid">
  <div>{logo(M['logo'], M['logo_alt'], '', True)}</div>
  <nav aria-label="Rodapé"><h2>{esc(ROD['titulo_navegacao'])}</h2>{nav}<a href="#agendar">{esc(MENU['rodape_agendamento'])}</a></nav>
  <nav aria-label="Links úteis"><h2>{esc(ROD['titulo_links'])}</h2>{ext(wa('rodape'), esc(ROD['link_whatsapp'].replace('{numero}', G['whatsapp_exibicao'])), '')}{ext(INSTA, esc(ROD['link_instagram']), '')}{ext(APPLE, esc(ROD['link_local']), '')}{ext(DRIVE, esc(ROD['link_pdf']), '')}</nav>
  <div><h2>{esc(ROD['titulo_studio'])}</h2><p>CEO: {esc(G['ceo_nome'])}<br>CNPJ {esc(G['cnpj'])}</p><p>{END_LINHAS}</p></div>
 </div>
 <p class="topo-volta"><a class="btn ghost" href="#inicio">{esc(ROD['botao_topo'])}</a></p>
 <p class="copy">{esc(ROD['copyright'])}</p>
</footer>

<dialog id="zoom" aria-label="Visualização ampliada"><button type="button" class="fechar">Fechar</button><div class="palco"></div></dialog>
<dialog id="resumo" aria-labelledby="r-t"><h2 id="r-t">Confira seu agendamento</h2><dl id="r-dados"></dl><a id="r-wa" class="btn" target="_blank" rel="noopener">Confirmar no WhatsApp</a><button type="button" class="lnk fechar">Corrigir dados</button></dialog>
<script src="app.js" defer></script>
</body></html>'''
with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f: f.write(page)
print('index.html gerado:', len(page), 'caracteres')
