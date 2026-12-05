// Service worker do Lâmina: app disponível offline.
const VERSAO = "lamina-v7";
const ARQUIVOS = [
  "./", "index.html", "css/app.css",
  "js/app.js", "js/engine.js", "js/store.js", "js/firebase-config.js",
  "data/banco.json", "manifest.webmanifest",
  "fonts/bricolage.woff2", "fonts/atkinson-400.woff2", "fonts/atkinson-700.woff2", "fonts/atkinson-400i.woff2",
  "icons/icon-192.png", "icons/icon-512.png",
  "img/coracao.svg", "img/circulacao.svg", "img/vias-aereas.svg", "img/alveolo.svg", "img/ventilacao.svg",
  "img/ciclo-ascaris.svg", "img/ciclo-schistosoma.svg", "img/ciclo-tenia.svg",
  "img/celula-animal.svg", "img/celula-vegetal.svg", "img/mito-cloro.svg",
  "img/aminoacido.svg", "img/graficos-enzima.svg", "img/energia-ativacao.svg", "img/inibicao.svg",
  "img/pulso-reflexao.svg", "img/cordas-juncao.svg", "img/doppler-frentes.svg", "img/refracao-luz.svg", "img/onda-medidas.svg",
  "img/pulsos-superposicao.svg", "img/difracao-fendas.svg", "img/ressonancia-curva.svg", "img/onda-estacionaria.svg",
  "img/ima-linhas.svg", "img/ima-partido.svg", "img/terra-campo.svg", "img/fio-pontos.svg", "img/fio-plano.svg",
  "img/espira.svg", "img/solenoide.svg", "img/forca-carga.svg", "img/forca-fio.svg", "img/fios-paralelos.svg",
];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(VERSAO).then((c) => c.addAll(ARQUIVOS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== VERSAO).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET") return;
  // SDK do Firebase (versão fixa): cache primeiro, para o app abrir sem internet.
  if (url.host === "www.gstatic.com" && url.pathname.startsWith("/firebasejs/")) {
    e.respondWith(caches.match(e.request).then((r) => r || fetch(e.request).then((resp) => {
      const copia = resp.clone(); caches.open(VERSAO).then((c) => c.put(e.request, copia)); return resp;
    })));
    return;
  }
  if (url.origin !== location.origin) return; // demais serviços do Google passam direto
  // Rede primeiro (pega atualizações de código e questões); cache se estiver offline.
  e.respondWith(
    fetch(e.request)
      .then((resp) => {
        if (resp.ok) { const copia = resp.clone(); caches.open(VERSAO).then((c) => c.put(e.request, copia)); }
        return resp;
      })
      .catch(() => caches.match(e.request, { ignoreSearch: true }))
  );
});
