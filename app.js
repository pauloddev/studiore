(() => {
  const $ = (s, c = document) => c.querySelector(s), $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* intro */
  const intro = $('#intro'), hero = $('#inicio');
  let aberto = false;
  const abrir = () => {
    if (aberto) return; aberto = true;
    intro.classList.add('abre');
    setTimeout(() => hero.classList.add('pronto'), calmo ? 0 : 450);
    setTimeout(() => intro.remove(), 1300);
  };
  if (calmo || location.hash) { intro.remove(); hero.classList.add('pronto'); }
  else { setTimeout(abrir, 2700); $('#skip').addEventListener('click', abrir); intro.addEventListener('click', abrir); }

  /* revelações de textos, imagens e vídeos */
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    const irmaos = $$(':scope > .rv', e.target.parentElement);
    e.target.style.transitionDelay = (irmaos.indexOf(e.target) % 5) * 80 + 'ms';
    e.target.classList.add('vis'); io.unobserve(e.target);
    setTimeout(() => (e.target.style.transitionDelay = ''), 1600);
  }), { threshold: .08 });
  $$('.rv').forEach(el => io.observe(el));

  /* fio champanhe se desenha quando a seção chega */
  const chega = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('chegou'); chega.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
  $$('main > .sec, footer').forEach(s => chega.observe(s));

  /* vídeos tocam sem som somente quando visíveis */
  const economia = navigator.connection && navigator.connection.saveData;
  if (!calmo && !economia) {
    const vo = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting && !$('#zoom').open) e.target.play().catch(() => {}); else e.target.pause();
    }), { threshold: .5 });
    $$('video[data-auto]:not(.slide video)').forEach(v => vo.observe(v));
  }

  /* topo, progresso, parallax e menu ativo */
  const topo = $('#topo'), barra = $('#progress');
  let pend = false;
  const rolar = () => {
    pend = false;
    const y = scrollY, h = innerHeight;
    topo.classList.toggle('solido', y > 30);
    barra.style.transform = `scaleX(${y / Math.max(1, document.body.scrollHeight - h)})`;
    if (!calmo) {
      if (y < h) hero.style.setProperty('--s', y / h);
    }
    let atual = 'inicio';
    $$('[data-wa]').forEach(s => { if (s.getBoundingClientRect().top < h * .55) atual = s.id || s.dataset.wa; });
    $$('#menu a:not(.btn)').forEach(a => a.getAttribute('href') === '#' + atual ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
  };
  addEventListener('scroll', () => { if (!pend) { pend = true; requestAnimationFrame(rolar); } }, { passive: true });
  addEventListener('resize', rolar); rolar();

  /* menu */
  const burger = $('#burger');
  const menu = abre => {
    topo.classList.toggle('aberto', abre); burger.setAttribute('aria-expanded', abre); $('.rot', burger).textContent = abre ? 'Fechar' : 'Menu';
    document.documentElement.classList.toggle('travado', abre);
    $$('main, footer').forEach(e => (e.inert = abre));
  };
  burger.addEventListener('click', () => menu(!topo.classList.contains('aberto')));
  $$('#menu a').forEach(a => a.addEventListener('click', () => menu(false)));
  addEventListener('keydown', e => { if (e.key === 'Escape' && topo.classList.contains('aberto')) { menu(false); burger.focus(); } });
  matchMedia('(min-width:1181px)').addEventListener('change', () => menu(false));

  /* abas do catálogo */
  const tabs = $$('[role=tab]');
  const ativar = t => tabs.forEach(b => {
    const on = b === t; b.setAttribute('aria-selected', on); b.tabIndex = on ? 0 : -1;
    $('#' + b.getAttribute('aria-controls')).hidden = !on;
  });
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => ativar(t));
    t.addEventListener('keydown', e => {
      const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return;
      const n = tabs[(i + d + tabs.length) % tabs.length]; ativar(n); n.focus();
    });
  });
  ativar(tabs[0]);

  /* carrossel de vídeos: só o da vez fica nítido e tocando */
  const trilho = $('#trilho'), slides = $$('.slide', trilho);
  let vez = 0, noQuadro = false, espera = false, pausado = calmo || !!economia;
  const tocar = () => slides.forEach((s, i) => {
    const v = $('video', s);
    if (i === vez && noQuadro && !pausado && !$('#zoom').open) v.play().catch(() => {}); else v.pause();
  });
  const marcar = n => {
    vez = n;
    slides.forEach((s, i) => { s.classList.toggle('ativo', i === n); s.setAttribute('aria-current', i === n); s.tabIndex = i === n ? 0 : -1; });
    $('#v-num').textContent = `${n + 1} de ${slides.length}`; tocar();
  };
  const centro = i => slides[i].offsetLeft - (trilho.clientWidth - slides[i].offsetWidth) / 2;
  const ir = n => { n = (n + slides.length) % slides.length; marcar(n); alvo = n; trilho.scrollTo({ left: centro(n), behavior: calmo ? 'auto' : 'smooth' }); };
  let alvo = null, fim;
  trilho.addEventListener('scroll', () => {
    clearTimeout(fim); fim = setTimeout(() => (alvo = null), 140);
    if (espera || alvo !== null) return; espera = true;
    requestAnimationFrame(() => {
      espera = false; if (alvo !== null) return;
      const dist = i => Math.abs(centro(i) - trilho.scrollLeft);
      const n = slides.reduce((m, _, i) => (dist(i) < dist(m) ? i : m), 0);
      if (n !== vez) marcar(n);
    });
  }, { passive: true });
  ['pointerdown', 'wheel'].forEach(t => trilho.addEventListener(t, () => (alvo = null), { passive: true }));
  slides.forEach((s, i) => s.addEventListener('click', e => { if (i !== vez) { e.stopPropagation(); ir(i); } }));
  const pausa = $('#v-pausa');
  const rotulo = () => { pausa.textContent = pausado ? 'Reproduzir' : 'Pausar'; pausa.setAttribute('aria-pressed', pausado); };
  pausa.addEventListener('click', () => { pausado = !pausado; rotulo(); tocar(); }); rotulo();
  $('#v-ant').addEventListener('click', () => ir(vez - 1));
  $('#v-prox').addEventListener('click', () => ir(vez + 1));
  $('.carro').addEventListener('keydown', e => {
    const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!d) return;
    e.preventDefault(); const dentro = trilho.contains(document.activeElement); ir(vez + d); if (dentro) slides[vez].focus({ preventScroll: true });
  });
  new IntersectionObserver(es => { noQuadro = es[0].isIntersecting; tocar(); }, { threshold: .5 }).observe(trilho);
  addEventListener('resize', () => trilho.scrollTo({ left: centro(vez) }));
  marcar(0); trilho.scrollLeft = centro(0);

  /* movimento sutil: títulos palavra por palavra, textos em sequência e fotos com leve profundidade */
  if (!calmo) {
    $$('main h2, main h3.sub').forEach(t => {
      let i = 0;
      const partir = no => [...no.childNodes].forEach(c => {
        if (c.nodeType !== 3) return partir(c);
        c.replaceWith(...c.textContent.split(/(\s+)/).filter(Boolean).map(p => {
          if (!p.trim()) return document.createTextNode(p);
          const s = document.createElement('span'); s.className = 'w'; s.style.setProperty('--i', i++); s.textContent = p; return s;
        }));
      });
      partir(t); t.classList.add('tit');
    });
    const alvos = $$(['main .sec h3:not(.sub)', 'main .sec h4:not(.item h4)', 'main .sec p', 'main .sec li', 'main .sec tr', 'main .sec .cta', 'main .sec .tabs', '#form label', '#form button', '.faixa li', 'footer .f-grid > *'].join(','))
      .filter(e => !e.classList.contains('rv') && !e.closest('dialog, .depo, .vitrine, .ctrl'));
    const so = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      const el = e.target; so.unobserve(el);
      el.style.setProperty('--d', ([...el.parentElement.children].indexOf(el) % 6) * 70 + 'ms'); el.classList.add('in');
      setTimeout(() => el.classList.remove('sv', 'in'), 1600);
    }), { threshold: .1 });
    alvos.forEach(e => { e.classList.add('sv'); so.observe(e); });
    const to = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); to.unobserve(e.target); } }), { threshold: .4 });
    $$('.tit').forEach(t => to.observe(t));

    const fotos = new Set();
    const fo = new IntersectionObserver(es => es.forEach(e => fotos[e.isIntersecting ? 'add' : 'delete'](e.target)));
    $$('main .ph').forEach(f => { f.classList.add('fundo'); fo.observe(f); });
    let q = false;
    const mover = () => { q = false; fotos.forEach(f => { const r = f.getBoundingClientRect(); f.style.setProperty('--p', Math.max(-1, Math.min(1, (r.top + r.height / 2 - innerHeight / 2) / innerHeight)).toFixed(3)); }); };
    addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(mover); } }, { passive: true });
    setTimeout(mover, 200);
  }

  /* vitrine: lista + destaque no computador, abre e fecha no celular */
  const largo = matchMedia('(min-width:1181px)');
  const vitrines = $$('.vitrine').map(v => {
    const bts = $$('.vt-btn', v);
    let atual = 0;
    const mostrar = n => { atual = n; bts.forEach((b, i) => { const on = i === n; b.setAttribute('aria-expanded', on); $('#' + b.getAttribute('aria-controls')).hidden = !on; }); };
    bts.forEach((b, i) => {
      b.addEventListener('click', () => {
        const fechar = !largo.matches && atual === i; mostrar(fechar ? -1 : i);
        if (!largo.matches && !fechar && b.getBoundingClientRect().top < 80) b.closest('h4').scrollIntoView({ block: 'start' });
      });
      b.addEventListener('keydown', e => {
        const d = e.key === 'ArrowDown' ? 1 : e.key === 'ArrowUp' ? -1 : 0; if (!d) return;
        e.preventDefault(); const n = (i + d + bts.length) % bts.length; bts[n].focus(); if (largo.matches) mostrar(n);
      });
    });
    mostrar(0);
    return () => { if (largo.matches && atual < 0) mostrar(0); };
  });
  largo.addEventListener('change', () => vitrines.forEach(f => f()));

  /* ampliar fotos e vídeos */
  const zoom = $('#zoom'), palco = $('.palco', zoom);
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-zoom],[data-video]'); if (!b) return;
    $$('video[data-auto]').forEach(v => v.pause());
    const el = document.createElement(b.dataset.video ? 'video' : 'img');
    el.src = b.dataset.video || b.dataset.zoom;
    if (b.dataset.video) Object.assign(el, { controls: true, autoplay: true, playsInline: true });
    else el.alt = b.getAttribute('aria-label').replace(/^Ampliar( feedback)?: /, '');
    palco.replaceChildren(el); zoom.showModal();
  });
  zoom.addEventListener('close', () => { palco.replaceChildren(); tocar(); rolar(); });
  $$('dialog').forEach(d => {
    $('.fechar', d).addEventListener('click', () => d.close());
    d.addEventListener('click', e => { if (e.target === d || e.target === palco) d.close(); });
  });

  /* agendamento */
  const form = $('#form'), F = form.elements, erro = $('#erro');
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  F.data.min = iso(new Date());
  F.cpf.addEventListener('input', () => {
    F.cpf.value = F.cpf.value.replace(/\D/g, '').slice(0, 11).replace(/(\d{3})(\d)/, '$1.$2').replace(/(\d{3})(\d)/, '$1.$2').replace(/(\d{3})(\d{1,2})$/, '$1-$2');
  });
  F.tel.addEventListener('input', () => {
    const n = F.tel.value.replace(/\D/g, '').slice(0, 11);
    F.tel.value = n.length > 2 ? `(${n.slice(0, 2)}) ${n.slice(2).replace(/(\d{4,5})(\d{4})$/, '$1-$2')}` : n;
  });
  const cpfOk = v => {
    const n = v.replace(/\D/g, ''); if (n.length !== 11 || /^(\d)\1+$/.test(n)) return false;
    return [9, 10].every(t => { let s = 0; for (let i = 0; i < t; i++) s += n[i] * (t + 1 - i); return (s * 10) % 11 % 10 === +n[t]; });
  };
  document.addEventListener('click', e => {
    const a = e.target.closest('[data-proc]'); if (a) F.proc.value = a.dataset.proc;
  });
  const SITE = window.SITE || {};
  const base = 'https://api.whatsapp.com/send?phone=' + (SITE.fone || '5561999530968');
  const regras = [
    ['nome', v => v.trim().split(/\s+/).length >= 2, 'Digite seu nome completo (nome e sobrenome).'],
    ['cpf', cpfOk, 'CPF inválido. Confira os 11 números.'],
    ['tel', v => v.replace(/\D/g, '').length >= 10, 'Digite o telefone com DDD.'],
    ['email', v => /^\S+@\S+\.\S{2,}$/.test(v.trim()), 'Digite um e-mail válido.'],
    ['proc', v => v, 'Escolha o procedimento desejado.'],
    ['data', v => v && v >= F.data.min, 'Escolha uma data a partir de hoje.'],
    ['data', v => new Date(v + 'T12:00').getDay() !== 0, 'Domingo o studio está fechado. Escolha outra data.'],
    ['hora', v => v, 'Escolha manhã ou tarde.'],
    ['hora', v => v !== (SITE.manha || 'Manhã') || F.data.value !== iso(new Date()) || new Date().getHours() < 12, 'A manhã de hoje já passou. Escolha a tarde ou outro dia.'],
  ];
  form.addEventListener('submit', e => {
    e.preventDefault(); erro.textContent = '';
    $$('[aria-invalid]', form).forEach(x => x.removeAttribute('aria-invalid'));
    const falha = regras.find(([c, ok]) => !ok(F[c].value));
    const alvo = falha ? F[falha[0]] : !F.ok.checked ? F.ok : null;
    if (alvo) { alvo.setAttribute('aria-invalid', 'true'); erro.textContent = falha ? falha[2] : 'Marque a autorização para continuar.'; alvo.focus(); return; }
    const dados = [
      ['Nome completo', F.nome.value.trim()], ['CPF', F.cpf.value], ['E-mail', F.email.value.trim()], ['Telefone', F.tel.value],
      ['Procedimento', F.proc.value], ['Data', F.data.value.split('-').reverse().join('/')], ['Período', F.hora.value],
    ];
    $('#r-dados').replaceChildren(...dados.map(([k, v]) => {
      const d = document.createElement('div'), t = document.createElement('dt'), x = document.createElement('dd');
      t.textContent = k; x.textContent = v; d.append(t, x); return d;
    }));
    const msg = (SITE.abertura || 'Olá, Reyla! Vim pelo site do Studio Rê e quero agendar um serviço. 💜') + '\n\n*Solicitação de agendamento*\n' +
      dados.map(([k, v]) => `*${k}:* ${v}`).join('\n') + '\n\n' + (SITE.fechamento || 'Aguardo a confirmação do horário exato.');
    $('#r-wa').href = base + '&text=' + encodeURIComponent(msg);
    $('#resumo').showModal();
  });

  /* depoimentos: avança uma página por vez, a última sempre completa */
  const quadro = $('#depos'), cartas = $$('.depo', quadro);
  let pag = 0;
  const mural = () => {
    const n = +getComputedStyle(quadro).getPropertyValue('--n') || 1, total = Math.ceil(cartas.length / n);
    pag = Math.max(0, Math.min(pag, total - 1));
    const ini = Math.min(pag * n, cartas.length - n);
    quadro.style.setProperty('--i', ini);
    cartas.forEach((c, k) => (c.inert = k < ini || k >= ini + n));
    $('#d-num').textContent = `${pag + 1} de ${total}`;
    $('#d-ant').disabled = pag === 0; $('#d-prox').disabled = pag === total - 1;
  };
  $('#d-ant').addEventListener('click', () => { pag--; mural(); });
  $('#d-prox').addEventListener('click', () => { pag++; mural(); });
  $('#mural').addEventListener('keydown', e => { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); pag += e.key === 'ArrowLeft' ? -1 : 1; mural(); } });
  let porVez = 0;
  addEventListener('resize', () => {
    const n = +getComputedStyle(quadro).getPropertyValue('--n');
    if (n !== porVez) { pag = 0; porVez = n; mural(); }
  });
  porVez = +getComputedStyle(quadro).getPropertyValue('--n'); mural();
})();
