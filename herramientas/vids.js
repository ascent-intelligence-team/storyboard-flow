/* Ayudante de Google Vids (21-12). Claude lo pega ENTERO con javascript_tool en la pestaña de Vids (docs.google.com/videos)
   con el panel «Vídeo de IA → Animar» abierto. Anda con Vids en español y en inglés. Ver recetas/vids.md.

   VIDS.cargador()        crea el cargador de archivos (aria-label «cargador-local»): ahí se suben vids.json y las imágenes
   VIDS.cargado()         cuántos clips y cuántas imágenes entraron
   await VIDS.enviar(id)  carga imagen + prompt + segundos, COMPRUEBA y manda a generar. Devuelve «enviado …» o «NO ENVIADO …»
   VIDS.estado()          cuenta abierta, enviados, listos, lo que sigue generando y avisos de límite
   await VIDS.bajar()     baja todo clip terminado que falte, como VIDS-<clave>-<id>.mp4 (a Descargas). No baja los clips
                          que ya estaban en la pestaña cuando se pegó el ayudante (de un trabajo anterior)
   Nada de esto escribe claves ni cambia de cuenta. */
(() => {
  const zz = ms => new Promise(r => setTimeout(r, ms));
  const vis = e => !!e && e.getBoundingClientRect().width > 0;
  const els = sel => [...document.querySelectorAll(sel)].filter(vis);
  const lab = e => (e.getAttribute('aria-label') || '').trim();
  const txt = e => (e.innerText || e.textContent || '').trim();
  const T = {
    generar: /^(Generate|Generar)$/i, borrar: /^(Clear|Borrar)$/i, ampliar: /^(Expand|Ampliar|Expandir)$/i,
    animar: /^(Animate|Animar)$/i, agregar: /(Add image|Añadir imagen|Agregar imagen)/i, subir: /(Upload|Subir)$/i,
    duracion: /Video duration|Duración del v[ií]deo/i, ajustes: /^(Generation settings|Configuración de la generación)/i,
    caja: /describe|imagen|añade|prompt/i, limite: /(l[ií]mite[^\n]{0,70}|limit[^\n]{0,70}|\b0 ?s (left|restantes)[^\n]{0,30}|No se ha podido[^\n]{0,70}|goes against[^\n]{0,70}|infringe[^\n]{0,70})/gi,
  };
  const B = re => els('button,[role=button],[role=menuitem]').find(b => re.test(lab(b)) || re.test(txt(b)));
  const caja = () => els('[contenteditable=true],textarea').find(e => T.caja.test(lab(e) || e.placeholder || '')) || els('[contenteditable=true],textarea')[0];
  const ajustes = () => els('button').find(b => T.ajustes.test(lab(b)));
  const miniaturas = () => els('img').filter(e => /^blob:/.test(e.src)).length;

  const nuevo = !window.VIDS;
  const V = window.VIDS = window.VIDS || { datos: null, archivos: {}, enviados: [], bajados: {}, FI: null, viejos: [] };
  // Los clips que YA estaban en la pestaña al pegar el ayudante son de un trabajo anterior: no se vuelven a bajar
  // (22-12: al repetir un trabajo en la misma pestaña bajaba también los viejos, que tienen el mismo nombre).
  if (nuevo) V.viejos = [...document.querySelectorAll('video')].map(v => v.currentSrc || v.src).filter(Boolean);

  if (!window.__vidsClick) {   // Vids abre el selector de archivos con input.click(): se lo guarda en vez de abrirlo
    window.__vidsClick = HTMLInputElement.prototype.click;
    HTMLInputElement.prototype.click = function () { if (this.type === 'file' && lab(this) !== 'cargador-local') { V.FI = this; return; } return window.__vidsClick.call(this); };
  }

  V.cargador = () => {
    let j = document.querySelector('input[aria-label="cargador-local"]');
    if (!j) {
      j = document.createElement('input'); j.type = 'file'; j.multiple = true; j.setAttribute('aria-label', 'cargador-local');
      j.style.cssText = 'position:fixed;top:0;left:300px;z-index:99999;background:#fff';
      j.onchange = async () => {
        for (const f of [...j.files]) {
          if (f.name === 'vids.json') { const d = JSON.parse(await f.text()); V.datos = V.datos ? Object.assign(V.datos, d, { clips: Object.assign(V.datos.clips || {}, d.clips) }) : d; }
          else V.archivos[f.name] = f;
        }
        j.value = '';
      };
      document.body.appendChild(j);
    }
    return 'ok: subir vids.json y las imágenes al input «cargador-local»';
  };
  V.cargado = () => ({ clips: V.datos ? Object.keys(V.datos.clips).length : 0, imagenes: Object.keys(V.archivos).length,
    sinImagen: V.datos ? Object.entries(V.datos.clips).filter(([, c]) => !V.archivos[c.img]).map(([k]) => k) : [] });

  V.enviar = async (id, op = {}) => {
    const no = m => 'NO ENVIADO ' + id + ': ' + m;
    const c = V.datos && V.datos.clips[id]; if (!c) return no('ese id no está en vids.json');
    const f = V.archivos[c.img]; if (!f) return no('no se subió la imagen ' + c.img + ' al cargador');
    if (!caja()) return no('no veo el cuadro del prompt: abrir el panel Vídeo de IA → Animar y hacer clic en el cuadro');
    caja().focus(); await zz(400);
    if (B(T.ampliar)) { B(T.ampliar).click(); await zz(700); }
    if (B(T.borrar)) { B(T.borrar).click(); await zz(1100); }           // saca la imagen y el texto del clip anterior
    if (!B(T.agregar) && B(T.animar)) { B(T.animar).click(); await zz(1200); }
    const antes = miniaturas();
    let inp = [...document.querySelectorAll('input[type=file]')].filter(i => lab(i) !== 'cargador-local' && /image/.test(i.accept || '')).pop();
    if (!inp) {                                                          // se abre «Añadir imagen → Subir» para que aparezca
      for (let k = 0; k < 3 && !inp; k++) {
        B(T.agregar)?.click(); await zz(1100); V.FI = null;
        const up = els('button,[role=button],[role=menuitem]').find(b => T.subir.test(txt(b)) && txt(b).length < 30 && !/^Upscale/i.test(txt(b)));
        up?.click(); await zz(700);
        inp = V.FI || [...document.querySelectorAll('input[type=file]')].filter(i => lab(i) !== 'cargador-local').pop();
      }
    }
    if (!inp) return no('no encontré dónde subir la imagen (Añadir imagen → Subir)');
    const dt = new DataTransfer(); dt.items.add(f); inp.files = dt.files; inp.dispatchEvent(new Event('change', { bubbles: true }));
    for (let k = 0; k < 12 && miniaturas() <= antes; k++) await zz(500);
    document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
    if (miniaturas() <= antes && !op.sinComprobarImagen) return no('no veo la imagen cargada. Mirar con una captura; si SÍ está, repetir con VIDS.enviar("' + id + '",{sinComprobarImagen:true})');
    const e = caja(); e.focus();
    if ('value' in e && e.tagName === 'TEXTAREA') { Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(e, c.texto); e.dispatchEvent(new Event('input', { bubbles: true })); }
    else { document.execCommand('selectAll'); document.execCommand('insertText', false, c.texto); }
    await zz(600);
    const n = (e.value || e.innerText || '').length;
    if (n < c.texto.length * 0.9) return no('el prompt quedó cortado (' + n + ' de ' + c.texto.length + ' letras)');
    let d = document.querySelector('input[aria-label="Video duration"],input[aria-label="Duración del vídeo"],input[aria-label="Duración del video"]');
    if (!d && ajustes()) { ajustes().click(); await zz(800); d = [...document.querySelectorAll('input')].find(i => T.duracion.test(lab(i))); }
    if (!d) return no('no encontré la duración (botón de ajustes de la generación)');
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(d, String(c.seg));
    d.dispatchEvent(new Event('input', { bubbles: true })); d.dispatchEvent(new Event('change', { bubbles: true })); await zz(400);
    if (ajustes()) { ajustes().click(); await zz(500); }
    const como = ajustes() ? lab(ajustes()) : '';
    if (!new RegExp('\\b' + c.seg + '\\s*(segundos|seconds|s\\b|seg|sec)').test(como)) return no('la duración no quedó en ' + c.seg + ' s (dice: ' + como + ')');
    if (/1080|4K/i.test(como) && !op.cualquierCalidad) return no('está en ' + como + ': tiene que ser 720p');
    const g = B(T.generar); if (!g || g.disabled) return no('el botón Generar está apagado');
    g.click(); await zz(3000);
    if (!V.enviados.includes(id)) V.enviados.push(id);
    return 'enviado ' + id + ' · ' + c.seg + ' s · ' + como;
  };

  const idDe = v => {   // el id está en la primera línea del prompt («ESCENA <id>»), que Vids muestra junto al clip
    if (!V.datos) return null;
    const ids = Object.keys(V.datos.clips).sort((a, b) => b.length - a.length).map(s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
    const re = new RegExp('ESCENA\\s+(' + ids.join('|') + ')(?![\\w-])', 'g');
    for (let p = v, k = 0; k < 12 && p; k++) { p = p.parentElement; const m = p && p.innerText && [...p.innerText.matchAll(re)]; if (m && new Set(m.map(x => x[1])).size === 1) return m[0][1]; }
    return null;
  };
  const generando = () => (document.body.innerText.match(/\b\d{1,3} ?%/g) || []);

  V.estado = () => {
    const listos = [...new Set([...document.querySelectorAll('video')].filter(v => (v.currentSrc || v.src) && !V.viejos.includes(v.currentSrc || v.src)).map(idDe).filter(Boolean))];
    return { cuenta: (document.querySelector('[aria-label*="@"]') || {}).ariaLabel || '?', enviados: V.enviados, listos,
      bajados: Object.keys(V.bajados), sinBajar: listos.filter(i => !V.bajados[i]), generando: generando(),
      yaEstaban: V.viejos.length + ' clips de antes en la pestaña (no se bajan; si son de este trabajo: VIDS.bajar({todos:true}))',
      avisos: [...new Set(document.body.innerText.match(T.limite) || [])].slice(0, 5) };
  };

  V.bajar = async (op = {}) => {
    const res = [];
    for (const v of document.querySelectorAll('video')) {
      const src = v.currentSrc || v.src; if (!src) continue;
      if (V.viejos.includes(src) && !op.todos) continue;
      const id = idDe(v); if (!id) continue;
      V.srcs = V.srcs || []; if (V.srcs.includes(src)) continue;                               // una toma nueva del mismo clip sí se baja
      try {
        const b = await (await fetch(src, { credentials: 'include' })).blob();
        if (b.size < 100000) continue;
        const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'VIDS-' + V.datos.clave + '-' + id + '.mp4';
        document.body.appendChild(a); a.click(); a.remove(); V.bajados[id] = src; V.srcs.push(src); res.push(id + ' ' + Math.round(b.size / 1024) + ' KB'); await zz(700);
      } catch (e) { res.push(id + ' ERROR ' + e.message); }
    }
    const faltan = V.enviados.filter(i => !V.bajados[i]);
    return { bajadosAhora: res, faltanBajar: faltan, generando: generando(), cerrarPestana: faltan.length ? 'NO' : 'recién cuando vids.py recoger diga TODO BAJADO' };
  };
  return 'VIDS listo';
})()
