/* PLOSIIVE front-end: bilingual EN/FR, EAT clock, 30-min auto refresh, 3 pages. */
(function () {
  "use strict";

  var I18N = {
    en: {
      brandSub: "3D ASCII MATCH PREDICTION ENGINE",
      navHome: "HOME", navPred: "PREDICTION CENTER", navPerf: "PERFORMANCE",
      clockLabel: "EAT", fresh: "FRESH", freshAgo: "UPDATED", stale: "STALE",
      loading: "LOADING SIGNAL...", loadErr: "DATA FEED UNAVAILABLE. THE ENGINE WILL RETRY ON THE NEXT CYCLE.",
      homeKicker: "FREE • AUTOMATED • EVERY 30 MIN",
      homeTitle: "SAFEST DAILY FOOTBALL PREDICTIONS",
      homeLead: "PLOSIIVE runs a six-family statistical ensemble over every football fixture it can verify for free. Every league. Every goal market. Probabilities in East Africa Time. No subscriptions. No invented data.",
      openPred: "OPEN PREDICTION CENTER", viewPerf: "PERFORMANCE & METHODOLOGY",
      todaySummary: "TODAY'S SUMMARY", fixturesToday: "MATCHES TODAY", upcoming: "UPCOMING FIXTURES", leagues: "LEAGUES IN FEED", matchesHist: "RESULTS IN MEMORY", settled: "SETTLED PICKS", hits: "HITS", misses: "MISSES", hitRate: "HIT RATE",
      safestTitle: "TODAY'S SAFEST PICKS", safestSub: "Highest-probability selection per match, ranked by model confidence. Expand a row to see all markets above 80%.",
      newsTitle: "FOOTBALL WIRE — LIVE HEADLINES", newsSub: "Auto-fetched from free public football RSS feeds. Headlines are data, not tips.",
      pulseTitle: "ENGINE PULSE",
      wfHit: "WALK-FORWARD HIT RATE", wfBrier: "BRIER SCORE", wfLL: "LOG LOSS", wfN: "EVALUATED MATCHES", weights: "ENSEMBLE WEIGHTS", calibration: "CALIBRATION",
      model_dc: "Dixon-Coles Poisson", model_pois: "Independent Poisson", model_biv: "Bivariate Poisson", model_form: "Recent-form Poisson", model_elo: "Elo-to-Poisson", model_ts: "Gaussian skill (TrueSkill-style)",
      fair: "FAIR ODDS (1 / P)", fairNote: "Fair odds = 1 / model probability. The free feed has no bookmaker prices, so no bookmaker margin or value claim is made.",
      topPick: "TOP PICK", xg: "MODEL xG", ko: "EAT", league: "LEAGUE", allMarkets: "ALL MARKETS", over80: "MARKETS ABOVE 80%", modelOnly: "MODELED", notModeled: "NOT MODELED — NO FREE EVENT DATA",
      unavailableNote: "These 1xBet market families need event-level data (cards, shots, fouls, ...). PLOSIIVE does not invent numbers, so they stay empty until a free verified source is added.",
      predKicker: "DAILY SLATE • EAT (UTC+3)",
      predTitle: "PREDICTION CENTER",
      date: "DATE (EAT)", leagueLbl: "LEAGUE / COMPETITION", timelineLbl: "KICK-OFF WINDOW (EAT)", allLeagues: "ALL LEAGUES & COMPETITIONS", allDay: "FULL DAY 00:00–23:59", morning: "MORNING 00:00–11:59", afternoon: "AFTERNOON 12:00–17:59", evening: "EVENING 18:00–23:59",
      boardMarket: "MARKET BOARD", boardAcca: "ACCUMULATOR BOARD", prevDay: "◀ PREV", nextDay: "NEXT ▶", todayBtn: "TODAY",
      slateInfo: "fixtures shown", sourceLive: "LIVE PRE-MATCH SLATE (FROZEN AT FIRST ISSUE)", sourceWF: "WALK-FORWARD SLATE (NO-LOOKAHEAD REPLAY)",
      noFixtures: "No fixtures match these filters. Try another date, league or window.",
      noSlate: "No stored slate for this date yet. The engine adds every new date automatically.",
      accaTitle: "SMART ACCUMULATOR BOARD", accaSub: "Built only from the top pick of each match on the slate. Combined probability is the product of independent leg probabilities. No stake, no odds, no advice.",
      acca3: "SAFE 3 — TOP 3 PICKS", acca5: "SAFE 5 — TOP 5 PICKS", acca80: "ALL PICKS ABOVE 80%", combined: "COMBINED PROBABILITY", legs: "LEGS", accaHist: "ACCUMULATOR RECORD (WALK-FORWARD)", threshold: "THRESHOLD", days: "DAYS", winDays: "WINNING DAYS", dayRate: "DAY WIN RATE", legHR: "LEG HIT RATE",
      perfKicker: "TELEMETRY • AUDITS • TRANSPARENCY",
      perfTitle: "PERFORMANCE & METHODOLOGY",
      liveRecord: "LIVE SETTLED RECORD", liveSub: "Predictions frozen before kick-off in the transparency ledger, settled only from final scores.",
      wfRecord: "WALK-FORWARD BACKTEST", wfSub: "Six bi-weekly blocks. Each block is predicted with a model fitted only on earlier matches.",
      calibTitle: "CONFIDENCE CALIBRATION BANDS", calibSub: "Raw top-pick confidence against actual hit rate. Factors are applied automatically to displayed probabilities.",
      band: "BAND", predicted: "PREDICTED", actual: "ACTUAL HIT", factor: "FACTOR", sample: "SAMPLE",
      modelsTitle: "ENSEMBLE FAMILIES", model: "MODEL", weight: "WEIGHT", mktTitle: "HIT RATE BY MARKET", mktSub: "Settled walk-forward selections per market. Expected column is the average model probability.",
      market: "MARKET", category: "CATEGORY", allCats: "ALL CATEGORIES", n: "N", hits: "HITS", expected: "EXPECTED",
      leagueTitle: "LEAGUE / COMPETITION COVERAGE", leagueSub: "Every competition with at least 3 walk-forward top picks; the live feed covers all leagues listed in the prediction center.",
      ledgerTitle: "TRANSPARENCY LEDGER", ledgerSub: "Latest pre-match picks with final scores. Raw JSON is public.",
      rawSite: "RAW SITE DATA (JSON)", rawLedger: "RAW PREDICTION LEDGER (JSON)", rawHistory: "RAW MATCH HISTORY (JSON)", rawEngine: "ENGINE SOURCE CODE", rawSlates: "SLATE FOLDER",
      methodTitle: "METHODOLOGY",
      gateTitle: "PRODUCTION VALIDATION GATE",
      sourcesTitle: "FREE DATA SOURCES",
      disclaimerTitle: "DISCLAIMER",
      method1: "Data: fixtures, final scores, half-time scores and leagues come from the free public LiveScore feed. Headlines come from BBC Sport and Sky Sports RSS. No API key is used.",
      method2: "Models: six independent families produce a full score matrix each: Dixon-Coles time-weighted Poisson, independent Poisson, bivariate Poisson with a shared scoring component, recent-form Poisson, Elo-to-Poisson, and Gaussian skill ratings (TrueSkill-style mean and uncertainty).",
      method3: "Ensemble: weights are selected on walk-forward log loss across 1X2, Over/Under 2.5 and BTTS, then blended with a fixed prior so every family stays active. Weights update on every automated cycle.",
      method4: "Markets: every goal-derived market is computed from the score matrix. Half-time and second-half distributions assume constant scoring shares. Interval markets use Poisson thinning. Fair odds are 1 / probability and are not bookmaker prices.",
      method5: "Calibration: top-pick confidence bands are compared with realised hit rates using recency-weighted walk-forward picks plus every settled live hit and miss in the ledger. Per-band factors correct over- or under-confidence on each cycle.",
      method6: "Integrity: a prediction is frozen when the fixture first enters a live slate. Later cycles only add new fixtures and settle results.",
      method7: "Limits: no lineups, injuries, transfers or shot-level xG are invented. Cards, fouls, offsides, shots, posts, substitutions, goal kicks, throw-ins and player stats are marked not modeled.",
      disclaimer: "PLOSIIVE forecasts are statistical probabilities, not betting advice and not a promise of results. A 100% hit rate is mathematically impossible in football. Bet only what you can afford to lose, and only where it is legal. Past performance does not guarantee future results.",
      settledMatches: "SETTLED MATCHES", legHits: "LEG HITS", legHitRate: "LEG HIT RATE",
      noData: "NO DATA YET — THE ENGINE IS STILL COLLECTING SETTLED PICKS.",
      wfWait: "Walk-forward data is being generated.",
      updated: "UPDATED", refreshIn: "AUTO-REFRESH IN", autoOn: "AUTO-REFRESH 30 MIN: ON", autoOff: "AUTO-REFRESH 30 MIN: OFF", backTop: "BACK TO TOP ↑",
      footerNote: "PLOSIIVE • free • automated • bilingual • EAT • no subscriptions",
      ticker: "AUTO-REFRESH EVERY 30 MINUTES • WALK-FORWARD AUDITED • CALIBRATED PROBABILITIES • 100% FREE • NO SUBSCRIPTIONS • PROBABILITIES, NOT BETTING ADVICE",
      gates: "GATES",
      gateFetch: "Data fetch succeeded", gateNoErr: "No feed errors in last cycle", gateFixtures: "Upcoming fixtures found", gateWF: "Walk-forward sample ≥ 1,000 matches", gateCalib: "Calibration factors fitted", gateLedger: "Ledger issued & settled", gatePass: "PASS", gateFail: "CHECK", gateInfo: "INFO",
      topN: "TOP", marketAbove: "above 80%", toastLang: "LANGUAGE SWITCHED", toastRefresh: "AUTO-REFRESH ENABLED (30 MIN)", toastRefreshOff: "AUTO-REFRESH PAUSED",
      draw: "draw", homeW: "home", awayW: "away", allLeaguesCount: "leagues",
      match: "MATCH", score: "SCORE", result: "RESULT", hit: "HIT", miss: "MISS", pending: "PENDING", finished: "FINISHED",
      wfTitle: "Walk-forward summary", perMarketNote: "market hit rates use settled walk-forward selections",
      sliderLabel: "Date", dateQuick: "Dates with stored slates", none: "—", day: "best picks per day", calendar: "in calendar"
    },
    fr: {
      brandSub: "MOTEUR DE PRÉDICTION 3D ASCII",
      navHome: "ACCUEIL", navPred: "CENTRE DE PRÉDICTION", navPerf: "PERFORMANCE",
      clockLabel: "EAT", fresh: "À JOUR", freshAgo: "MIS À JOUR", stale: "ANCIEN",
      loading: "CHARGEMENT DU SIGNAL...", loadErr: "FLUX DE DONNÉES INDISPONIBLE. LE MOTEUR RÉESSAIERA AU PROCHAIN CYCLE.",
      homeKicker: "GRATUIT • AUTOMATISÉ • TOUTES LES 30 MIN",
      homeTitle: "PRÉDICTIONS FOOT LES PLUS SÛRES",
      homeLead: "PLOSIIVE fait tourner un ensemble statistique à six familles sur chaque match vérifiable gratuitement. Toutes les ligues. Tous les marchés de buts. Probabilités en heure d'Afrique de l'Est. Sans abonnement. Sans données inventées.",
      openPred: "OUVRIR LE CENTRE DE PRÉDICTION", viewPerf: "PERFORMANCE ET MÉTHODOLOGIE",
      todaySummary: "RÉSUMÉ DU JOUR", fixturesToday: "MATCHS AUJOURD'HUI", upcoming: "MATCHS À VENIR", leagues: "LIGUES SUIVIES", matchesHist: "RÉSULTATS EN MÉMOIRE", settled: "PARIS RÉGLÉS", hits: "RÉUSSITES", misses: "ÉCHECS", hitRate: "TAUX DE RÉUSSITE",
      safestTitle: "PARIS LES PLUS SÛRS DU JOUR", safestSub: "Sélection la plus probable par match, classée par confiance du modèle. Dépliez une ligne pour voir tous les marchés au-dessus de 80 %.",
      newsTitle: "FIL FOOT — TITRES EN DIRECT", newsSub: "Titres récupérés automatiquement depuis des flux RSS publics gratuits. Les titres sont des données, pas des conseils.",
      pulseTitle: "POULS DU MOTEUR",
      wfHit: "TAUX WALK-FORWARD", wfBrier: "SCORE DE BRIER", wfLL: "LOG LOSS", wfN: "MATCHS ÉVALUÉS", weights: "POIDS DE L'ENSEMBLE", calibration: "CALIBRATION",
      model_dc: "Poisson Dixon-Coles", model_pois: "Poisson indépendant", model_biv: "Poisson bivarié", model_form: "Poisson forme récente", model_elo: "Elo vers Poisson", model_ts: "Compétence gaussienne (style TrueSkill)",
      fair: "COTE ÉQUITABLE (1 / P)", fairNote: "Cote équitable = 1 / probabilité du modèle. Le flux gratuit ne contient pas de cotes bookmakers : aucune marge ni valeur de pari n'est revendiquée.",
      topPick: "MEILLEUR CHOIX", xg: "xG DU MODÈLE", ko: "EAT", league: "LIGUE", allMarkets: "TOUS LES MARCHÉS", over80: "MARCHÉS AU-DESSUS DE 80 %", modelOnly: "MODÉLISÉ", notModeled: "NON MODÉLISÉ — PAS DE DONNÉES ÉVÉNEMENTIELLES GRATUITES",
      unavailableNote: "Ces familles de marchés 1xBet exigent des données événementielles (cartons, tirs, fautes...). PLOSIIVE n'invente aucun chiffre : elles restent vides jusqu'à l'ajout d'une source gratuite vérifiée.",
      predKicker: "LISTE DU JOUR • EAT (UTC+3)",
      predTitle: "CENTRE DE PRÉDICTION",
      date: "DATE (EAT)", leagueLbl: "LIGUE / COMPÉTITION", timelineLbl: "PLAGE DE COUP D'ENVOI (EAT)", allLeagues: "TOUTES LES LIGUES ET COMPÉTITIONS", allDay: "JOURNÉE ENTIÈRE 00:00–23:59", morning: "MATIN 00:00–11:59", afternoon: "APRÈS-MIDI 12:00–17:59", evening: "SOIR 18:00–23:59",
      boardMarket: "TABLEAU DES MARCHÉS", boardAcca: "TABLEAU DES COMBINÉS", prevDay: "◀ PRÉC.", nextDay: "SUIV. ▶", todayBtn: "AUJOURD'HUI",
      slateInfo: "matchs affichés", sourceLive: "LISTE EN DIRECT (FIGÉE À LA PREMIÈRE ÉMISSION)", sourceWF: "LISTE WALK-FORWARD (REJEU SANS ANTÉCÉDENT)",
      noFixtures: "Aucun match avec ces filtres. Essayez une autre date, ligue ou plage horaire.",
      noSlate: "Aucune liste enregistrée pour cette date. Le moteur ajoute chaque nouvelle date automatiquement.",
      accaTitle: "TABLEAU DES COMBINÉS INTELLIGENTS", accaSub: "Construit uniquement avec le meilleur choix de chaque match de la liste. La probabilité combinée est le produit des probabilités des jambes. Aucune mise, aucune cote, aucun conseil.",
      acca3: "COMBINÉ SÛR 3 — 3 MEILLEURS CHOIX", acca5: "COMBINÉ SÛR 5 — 5 MEILLEURS CHOIX", acca80: "TOUS LES CHOIX AU-DESSUS DE 80 %", combined: "PROBABILITÉ COMBINÉE", legs: "JAMBES", accaHist: "BILAN DES COMBINÉS (WALK-FORWARD)", threshold: "SEUIL", days: "JOURS", winDays: "JOURS GAGNÉS", dayRate: "TAUX DE JOURS GAGNÉS", legHR: "TAUX PAR JAMBE",
      perfKicker: "TÉLÉMÉTRIE • AUDITS • TRANSPARENCE",
      perfTitle: "PERFORMANCE ET MÉTHODOLOGIE",
      liveRecord: "BILAN RÉGLÉ EN DIRECT", liveSub: "Prédictions figées avant le coup d'envoi dans le registre de transparence, réglées uniquement avec les scores finaux.",
      wfRecord: "BACKTEST WALK-FORWARD", wfSub: "Six blocs de deux semaines. Chaque bloc est prédit avec un modèle ajusté uniquement sur les matchs antérieurs.",
      calibTitle: "BANDES DE CALIBRATION", calibSub: "Confiance brute du meilleur choix comparée au taux de réussite réel. Les facteurs sont appliqués automatiquement aux probabilités affichées.",
      band: "BANDE", predicted: "PRÉDIT", actual: "RÉUSSITE RÉELLE", factor: "FACTEUR", sample: "ÉCHANTILLON",
      modelsTitle: "FAMILLES DE L'ENSEMBLE", model: "MODÈLE", weight: "POIDS", mktTitle: "TAUX DE RÉUSSITE PAR MARCHÉ", mktSub: "Sélections walk-forward réglées par marché. La colonne attendue est la probabilité moyenne du modèle.",
      market: "MARCHÉ", category: "CATÉGORIE", allCats: "TOUTES CATÉGORIES", n: "N", hits: "RÉUSSITES", expected: "ATTENDU",
      leagueTitle: "COUVERTURE DES LIGUES ET COMPÉTITIONS", leagueSub: "Chaque compétition avec au moins 3 meilleurs choix walk-forward ; le flux en direct couvre toutes les ligues du centre de prédiction.",
      ledgerTitle: "REGISTRE DE TRANSPARENCE", ledgerSub: "Derniers choix pré-match avec scores finaux. Les données JSON brutes sont publiques.",
      rawSite: "DONNÉES BRUTES DU SITE (JSON)", rawLedger: "REGISTRE BRUT DES PRÉDICTIONS (JSON)", rawHistory: "HISTORIQUE BRUT DES MATCHS (JSON)", rawEngine: "CODE SOURCE DU MOTEUR", rawSlates: "DOSSIER DES LISTES",
      methodTitle: "MÉTHODOLOGIE",
      gateTitle: "PORTE DE VALIDATION DE PRODUCTION",
      sourcesTitle: "SOURCES DE DONNÉES GRATUITES",
      disclaimerTitle: "AVERTISSEMENT",
      method1: "Données : matchs, scores finaux, scores à la mi-temps et ligues viennent du flux public gratuit LiveScore. Les titres viennent des RSS de BBC Sport et Sky Sports. Aucune clé API.",
      method2: "Modèles : six familles indépendantes produisent chacune une matrice de scores complète : Poisson Dixon-Coles pondéré dans le temps, Poisson indépendant, Poisson bivarié avec composante de buts partagée, Poisson de forme récente, Elo vers espérance de buts, et compétence gaussienne (moyenne et incertitude style TrueSkill).",
      method3: "Ensemble : les poids sont choisis sur la log loss walk-forward pour 1X2, Plus/Moins 2,5 et BTTS, puis mélangés à un a priori fixe pour garder chaque famille active. Les poids se mettent à jour à chaque cycle automatique.",
      method4: "Marchés : chaque marché dérivé des buts est calculé depuis la matrice de scores. Les distributions de mi-temps et de seconde période supposent des parts de buts constantes. Les intervalles utilisent l'amincissement de Poisson. Les cotes équitables valent 1 / probabilité et ne sont pas des cotes bookmakers.",
      method5: "Calibration : les bandes de confiance du meilleur choix sont comparées aux taux réels avec les choix walk-forward pondérés par la récence et chaque réussite ou échec réglé du registre. Des facteurs par bande corrigent la sur- ou sous-confiance à chaque cycle.",
      method6: "Intégrité : une prédiction est figée dès que le match entre dans une liste en direct. Les cycles suivants ajoutent seulement de nouveaux matchs et règlent les résultats.",
      method7: "Limites : aucune composition, blessure, transfert ou xG au niveau du tir n'est inventé. Cartons, fautes, hors-jeu, tirs, poteaux, remplacements, dégagements, touches et statistiques joueurs sont marqués non modélisés.",
      disclaimer: "Les prévisions PLOSIIVE sont des probabilités statistiques, pas des conseils de pari et pas une promesse de résultat. Un taux de réussite de 100 % est mathématiquement impossible au football. Ne pariez que ce que vous pouvez perdre, et seulement là où c'est légal. Les performances passées ne garantissent pas les résultats futurs.",
      settledMatches: "MATCHS RÉGLÉS", legHits: "RÉUSSITES PAR JAMBE", legHitRate: "TAUX PAR JAMBE",
      noData: "PAS ENCORE DE DONNÉES — LE MOTEUR COLLECTE ENCORE LES PARIS RÉGLÉS.",
      wfWait: "Les données walk-forward sont en cours de génération.",
      updated: "MIS À JOUR", refreshIn: "ACTUALISATION AUTO DANS", autoOn: "ACTUALISATION AUTO 30 MIN : OUI", autoOff: "ACTUALISATION AUTO 30 MIN : NON", backTop: "RETOUR EN HAUT ↑",
      footerNote: "PLOSIIVE • gratuit • automatisé • bilingue • EAT • sans abonnement",
      ticker: "ACTUALISATION AUTOMATIQUE TOUTES LES 30 MINUTES • AUDIT WALK-FORWARD • PROBABILITÉS CALIBRÉES • 100 % GRATUIT • SANS ABONNEMENT • PROBABILITÉS, PAS DES CONSEILS DE PARI",
      gates: "PORTES",
      gateFetch: "Récupération des données réussie", gateNoErr: "Aucune erreur de flux au dernier cycle", gateFixtures: "Matchs à venir trouvés", gateWF: "Échantillon walk-forward ≥ 1 000 matchs", gateCalib: "Facteurs de calibration ajustés", gateLedger: "Registre émis et réglé", gatePass: "OK", gateFail: "À VÉRIFIER", gateInfo: "INFO",
      topN: "TOP", marketAbove: "au-dessus de 80 %", toastLang: "LANGUE CHANGÉE", toastRefresh: "ACTUALISATION AUTO ACTIVÉE (30 MIN)", toastRefreshOff: "ACTUALISATION AUTO EN PAUSE",
      draw: "nul", homeW: "domicile", awayW: "extérieur", allLeaguesCount: "ligues",
      match: "MATCH", score: "SCORE", result: "RÉSULTAT", hit: "RÉUSSI", miss: "MANQUÉ", pending: "EN ATTENTE", finished: "TERMINÉ",
      wfTitle: "Résumé walk-forward", perMarketNote: "les taux par marché utilisent les sélections walk-forward réglées",
      sliderLabel: "Date", dateQuick: "Dates disponibles", none: "—", day: "meilleurs choix par jour", calendar: "au calendrier"
    }
  };

  var state = {
    lang: localStorage.getItem("plosiive.lang") || "en",
    site: null,
    slateCache: {},
    date: null,
    league: "ALL",
    timeline: "ALL",
    board: "market",
    mktCat: "ALL",
    auto: localStorage.getItem("plosiive.auto") !== "0",
    lastRefresh: Number(localStorage.getItem("plosiive.lastRefresh") || 0),
    page: document.body.getAttribute("data-page") || "home",
    clockTimer: null,
    histTimer: null
  };
  var REFRESH_MS = 30 * 60 * 1000;
  var EAT_TZ = "Africa/Nairobi";

  function t(k) { return (I18N[state.lang] && I18N[state.lang][k]) || (I18N.en[k] || k); }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function pct(x, d) { return x == null || isNaN(x) ? "—" : (Number(x) * 100).toFixed(d == null ? 1 : d) + "%"; }
  function num(x) { return x == null ? "—" : Number(x).toLocaleString(state.lang === "fr" ? "fr-FR" : "en-GB"); }
  function bar(p, w, cls) {
    w = w || 12;
    var filled = Math.max(0, Math.min(w, Math.round((Number(p) || 0) * w)));
    var on = "", off = "";
    for (var i = 0; i < w; i++) { if (i < filled) on += "█"; else off += "░"; }
    return '<span class="bar" aria-hidden="true"><span class="on ' + (cls || "") + '">' + on + "</span><span class=\"off\">" + off + "</span></span>";
  }
  function barrow(p, w, cls) {
    return '<span class="barrow">' + bar(p, w, cls) + '<span class="pct">' + pct(p) + "</span></span>";
  }
  function eatDate() {
    try {
      return new Intl.DateTimeFormat("en-CA", { timeZone: EAT_TZ, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());
    } catch (e) { return new Date().toISOString().slice(0, 10); }
  }
  function fmtDate(iso) {
    try {
      var d = new Date(iso + "T12:00:00+03:00");
      return new Intl.DateTimeFormat(state.lang === "fr" ? "fr-FR" : "en-GB", { timeZone: EAT_TZ, weekday: "short", day: "2-digit", month: "short", year: "numeric" }).format(d);
    } catch (e) { return iso; }
  }
  function fmtAgo(iso) {
    if (!iso) return "—";
    var s = Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
    if (s < 90) return Math.round(s) + "s";
    if (s < 5400) return Math.round(s / 60) + "m";
    if (s < 172800) return Math.round(s / 3600) + "h";
    return Math.round(s / 86400) + "d";
  }
  function addDays(iso, n) {
    var d = new Date(iso + "T12:00:00Z");
    d.setUTCDate(d.getUTCDate() + n);
    return d.toISOString().slice(0, 10);
  }
  function toast(msg) {
    var el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(el._tm);
    el._tm = setTimeout(function () { el.classList.remove("show"); }, 2200);
  }
  function jget(url) {
    return fetch(url + (url.indexOf("?") >= 0 ? "&" : "?") + "t=" + Date.now(), { cache: "no-store" }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    });
  }

  /* ---------------- chrome ---------------- */
  function renderChrome() {
    var h = document.getElementById("site-header");
    if (h) {
      h.innerHTML =
        '<div class="wrap hdr">' +
          '<a class="brand" href="index.html">' +
            '<span class="cube" aria-hidden="true">▚▞▓</span>' +
            '<span><b>PLOSIIVE</b><small>' + esc(t("brandSub")) + "</small></span>" +
          "</a>" +
          '<nav class="mainnav" aria-label="Main">' +
            '<a href="index.html" class="' + (state.page === "home" ? "active" : "") + '">' + t("navHome") + "</a>" +
            '<a href="prediction-center.html" class="' + (state.page === "prediction" ? "active" : "") + '">' + t("navPred") + "</a>" +
            '<a href="performance.html" class="' + (state.page === "performance" ? "active" : "") + '">' + t("navPerf") + "</a>" +
          "</nav>" +
          '<div class="hdr-tools">' +
            '<span class="chip clock" id="eat-clock" title="East Africa Time">' + t("clockLabel") + " --:--:--</span>" +
            '<span class="chip" id="fresh-badge">' + t("loading") + "</span>" +
            '<button class="lang-toggle" id="lang-toggle" type="button" aria-label="Switch language">' + (state.lang === "en" ? "FR / EN" : "EN / FR") + "</button>" +
          "</div>" +
        "</div>";
      var lt = document.getElementById("lang-toggle");
      if (lt) lt.addEventListener("click", function () {
        state.lang = state.lang === "en" ? "fr" : "en";
        localStorage.setItem("plosiive.lang", state.lang);
        document.documentElement.lang = state.lang;
        renderChrome(); renderPage(); toast(t("toastLang"));
      });
    }
    var f = document.getElementById("site-footer");
    if (f) {
      var tick = t("ticker");
      if (state.site && state.site.news && state.site.news.length) {
        tick = state.site.news.slice(0, 6).map(function (n) { return "<b>▶ " + esc(n.src) + ":</b> " + esc(n.title); }).join("  •  ") + "  •  " + t("ticker");
      }
      f.innerHTML =
        '<div class="marquee" aria-hidden="true"><div class="marquee-track"><span>' + tick + "</span><span>" + tick + "</span></div></div>" +
        '<div class="wrap footer-main">' +
          "<span>" + esc(t("footerNote")) + "</span>" +
          '<div class="footer-tools">' +
            '<button id="auto-toggle" type="button" class="' + (state.auto ? "on" : "") + '" aria-pressed="' + state.auto + '">' + (state.auto ? t("autoOn") : t("autoOff")) + "</button>" +
            '<span class="countdown" id="countdown">' + t("refreshIn") + " --:--</span>" +
            '<button id="toTop" type="button">' + t("backTop") + "</button>" +
          "</div>" +
        "</div>";
      var at = document.getElementById("auto-toggle");
      if (at) at.addEventListener("click", function () {
        state.auto = !state.auto;
        localStorage.setItem("plosiive.auto", state.auto ? "1" : "0");
        if (state.auto) state.lastRefresh = Date.now();
        renderChrome(); tickFooter(); toast(state.auto ? t("toastRefresh") : t("toastRefreshOff"));
      });
      var tt = document.getElementById("toTop");
      if (tt) tt.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: "smooth" }); });
    }
    tickClock();
    tickFooter();
  }

  function tickClock() {
    var el = document.getElementById("eat-clock");
    if (!el) return;
    try {
      var s = new Intl.DateTimeFormat("en-GB", { timeZone: EAT_TZ, hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false }).format(new Date());
      el.textContent = t("clockLabel") + " " + s;
    } catch (e) {
      var d = new Date(Date.now() + 3 * 3600000);
      el.textContent = t("clockLabel") + " " + d.toISOString().slice(11, 19);
    }
  }

  function tickFooter() {
    var cd = document.getElementById("countdown");
    if (cd) {
      if (!state.auto) cd.textContent = t("refreshIn") + " --:--";
      else {
        var left = REFRESH_MS - (Date.now() - state.lastRefresh);
        if (left <= 0) { refreshData(); return; }
        var m = Math.floor(left / 60000), s = Math.floor((left % 60000) / 1000);
        cd.textContent = t("refreshIn") + " " + String(m).padStart(2, "0") + ":" + String(s).padStart(2, "0");
      }
    }
    var fb = document.getElementById("fresh-badge");
    if (fb && state.site) {
      var mins = (Date.now() - new Date(state.site.meta.updated).getTime()) / 60000;
      fb.textContent = (mins < 60 ? "● " + t("fresh") : "▲ " + t("stale")) + " · " + fmtAgo(state.site.meta.updated);
      fb.className = "chip " + (mins < 75 ? "fresh" : "stale");
    }
  }

  function refreshData() {
    state.lastRefresh = Date.now();
    localStorage.setItem("plosiive.lastRefresh", state.lastRefresh);
    location.reload();
  }

  /* ---------------- background video + ASCII drift canvas + hero sphere ---------------- */
  function initVideo() {
    var v = document.getElementById("bg-video");
    var c = document.getElementById("bg-canvas");
    if (v) {
      v.muted = true;
      try { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); } catch (e) {}
    }
    if (c) {
      c.width = window.innerWidth; c.height = window.innerHeight;
      var ctx = c.getContext("2d");
      var glyphs = "0123456789+-*/=<>%^∑∫π√∞≈±×÷ΔθλμσφΩαβγ";
      var cols = ["#b8ff3d", "#3df2ff", "#ff4fd8", "#ffd93d", "#14e0c8", "#a47bff"];
      var parts = [];
      var n = Math.min(46, Math.floor(window.innerWidth / 40));
      for (var i = 0; i < n; i++) {
        parts.push({
          x: Math.random() * c.width, y: Math.random() * c.height,
          vy: (Math.random() * 0.45 + 0.15) * (Math.random() < 0.5 ? 1 : -1),
          vx: (Math.random() - 0.5) * 0.25,
          ch: glyphs[Math.floor(Math.random() * glyphs.length)],
          sz: 10 + Math.floor(Math.random() * 3) * 4,
          col: cols[Math.floor(Math.random() * cols.length)]
        });
      }
      function draw() {
        ctx.clearRect(0, 0, c.width, c.height);
        ctx.textBaseline = "top";
        for (var j = 0; j < parts.length; j++) {
          var p = parts[j];
          p.x += p.vx; p.y += p.vy;
          if (p.y < -30) p.y = c.height + 10;
          if (p.y > c.height + 30) p.y = -10;
          if (p.x < -30) p.x = c.width + 10;
          if (p.x > c.width + 30) p.x = -10;
          ctx.font = p.sz + "px VT323, monospace";
          ctx.fillStyle = p.col;
          ctx.globalAlpha = 0.35;
          ctx.fillText(p.ch, p.x, p.y);
        }
        ctx.globalAlpha = 1;
      }
      setInterval(draw, 80);
    }
  }
  var sphereTimer = null;
  function startSphere() {
    var hero = document.getElementById("ascii-sphere");
    if (!hero) return;
    if (sphereTimer) { clearInterval(sphereTimer); sphereTimer = null; }
    var W = 46, H = 22, chars = " .:-=+*#%@";
    var t0 = 0;
    function spin() {
      var el = document.getElementById("ascii-sphere");
      if (!el) { if (sphereTimer) { clearInterval(sphereTimer); sphereTimer = null; } return; }
      t0 += 0.055;
      var lines = [];
      for (var y = 0; y < H; y++) {
        var row = "";
        var phi = (y / (H - 1) - 0.5) * Math.PI;
        for (var x = 0; x < W; x++) {
          var theta = (x / (W - 1)) * Math.PI * 2 + t0;
          var dy = Math.sin(phi);
          var dz = Math.cos(phi) * Math.sin(theta);
          var band = Math.sin(5 * theta + t0 * 2) * Math.sin(6 * phi);
          if (dz < 0) { row += " "; continue; }
          var shade = (dy * 0.5 + 0.5) * 0.7 + (band > 0.55 ? 0.4 : 0);
          var idx = Math.max(0, Math.min(chars.length - 1, Math.floor(shade * (chars.length - 1))));
          row += chars[idx];
        }
        lines.push(row);
      }
      el.textContent = lines.join("\n");
    }
    spin();
    sphereTimer = setInterval(spin, 110);
  }

  /* ---------------- shared slate helpers ---------------- */
  function loadSlate(date) {
    if (state.slateCache[date]) return Promise.resolve(state.slateCache[date]);
    return jget("data/slates/" + date + ".json").then(function (sl) {
      state.slateCache[date] = sl;
      return sl;
    });
  }
  function itemHit(it) {
    if (it.finished === true && it.topHit !== undefined) return it.topHit;
    return null;
  }
  function actualText(it) {
    if (it.actual && it.actual.hg != null) return it.actual.hg + "–" + it.actual.ag;
    if (it.actual && it.actual.st) return it.actual.st;
    return "";
  }
  function pickName(m) { return state.lang === "fr" ? (m.fr || m.en) : m.en; }
  function catName(k) {
    var c = state.site && state.site.categories ? state.site.categories.filter(function (x) { return x.k === k; })[0] : null;
    if (c) return state.lang === "fr" ? c.fr : c.en;
    return k;
  }
  function topPickHtml(it) {
    var top = it.top || {};
    var hit = itemHit(it);
    var tag = "";
    if (it.finished) tag = hit === true ? '<span class="tag hit">' + t("hit") + "</span>" : (hit === false ? '<span class="tag miss">' + t("miss") + "</span>" : "");
    return '<span class="tag cyan">' + t("topPick") + '</span>' +
      '<span class="pick-label">' + esc(pickName(top)) + "</span>" +
      '<span class="pick-prob">' + pct(top.p) + "</span>" + bar(top.p, 10, "") + tag;
  }
  function metaHtml(it) {
    var bits = [];
    bits.push('<span class="tag">' + esc(it.ko || "--:--") + " " + t("ko") + "</span>");
    bits.push('<span class="match-meta">' + esc(it.lg || "") + "</span>");
    if (it.xg) bits.push('<span class="match-meta">xG ' + it.xg[0].toFixed(2) + " – " + it.xg[1].toFixed(2) + "</span>");
    return bits.join(" ");
  }
  function marketsHtml(it) {
    var out = [];
    var cats = (state.site && state.site.categories) || [];
    var list = (it.markets || []).filter(function (m) { return !m.cat || m.cat !== "int"; });
    var groups = {};
    list.forEach(function (m) {
      var c = m.cat || "rt";
      (groups[c] = groups[c] || []).push(m);
    });
    var hiCount = list.filter(function (m) { return m.p >= 0.8; }).length;
    out.push('<div class="notice cyan small">' + hiCount + " " + t("over80") + " · " + list.length + " " + t("allMarkets") + " · " + t("modelOnly") + "</div>");
    cats.forEach(function (c) {
      var arr = groups[c.k];
      if (!arr || !arr.length) return;
      arr.sort(function (a, b) { return b.p - a.p; });
      out.push('<div class="mkt-cat"><h4>' + esc(state.lang === "fr" ? c.fr : c.en) + " (" + arr.length + ")</h4>");
      arr.forEach(function (m) {
        var hm = "";
        if (m.hit === true) hm = ' <span class="hitmark badge-ok">✔ ' + t("hit") + "</span>";
        else if (m.hit === false) hm = ' <span class="hitmark badge-bad">✘ ' + t("miss") + "</span>";
        var fairO = m.fair != null ? Number(m.fair) : (m.p > 0 ? 1 / m.p : null);
        out.push('<div class="mkt' + (m.p >= 0.8 ? " hi" : "") + '"><span class="n">' + esc(pickName(m)) + hm + '</span><span class="barrow">' + bar(m.p, 8, "cy") + '</span><span class="p">' + pct(m.p) + (fairO != null ? ' <small class="fair" title="' + esc(t("fair")) + '">@' + fairO.toFixed(2) + "</small>" : "") + "</span></div>");
      });
      out.push("</div>");
    });
    var um = (state.site && state.site.unmodeled) || [];
    if (um.length) {
      out.push('<div class="mkt-cat"><h4>' + t("notModeled") + '</h4><div class="unmodeled-grid">');
      um.forEach(function (u) {
        out.push('<div class="unmodeled"><b>' + esc(state.lang === "fr" ? u.fr : u.en) + "</b><small>" + t("notModeled") + "</small></div>");
      });
      out.push('</div><div class="muted small" style="margin-top:8px">' + t("unavailableNote") + "</div></div>");
    }
    return out.join("");
  }
  function matchAccHtml(it, openDefault) {
    var score = actualText(it);
    var top = it.top || {};
    return '<details class="acc"' + (openDefault ? " open" : "") + ">" +
      "<summary>" +
        '<span class="pick-main">' +
          '<span class="match-teams"><b>' + esc(it.h) + "</b> vs <b>" + esc(it.a) + "</b></span>" +
          (score ? '<span class="score-badge">' + esc(score) + "</span>" : "") +
          metaHtml(it) +
        "</span>" +
        topPickHtml(it) +
      "</summary>" +
      '<div class="acc-body">' + marketsHtml(it) + "</div>" +
    "</details>";
  }

  /* ---------------- HOME ---------------- */
  function renderHome() {
    var root = document.getElementById("page-root");
    var s = state.site;
    var sum = s.summary || {};
    var wf = (s.walkforward && s.walkforward.summary) || {};
    var today = s.meta.eatToday;
    root.innerHTML =
      '<section class="hero">' +
        '<div class="hero-body">' +
          '<span class="kicker">' + t("homeKicker") + "</span>" +
          '<h1 class="pixel-title big">PLOSIIVE<br>' + t("homeTitle") + "</h1>" +
          '<p class="lead">' + t("homeLead") + "</p>" +
          '<div class="hero-actions">' +
            '<a class="btn big primary" href="prediction-center.html">' + t("openPred") + "</a>" +
            '<a class="btn big" href="performance.html">' + t("viewPerf") + "</a>" +
          "</div>" +
        "</div>" +
        '<div class="hero-art" aria-hidden="true"><pre id="ascii-sphere"></pre></div>' +
      "</section>" +

      '<section>' +
        '<h2 class="pixel-title">' + t("todaySummary") + "</h2>" +
        '<div class="grid four">' +
          statCard(t("fixturesToday"), num(sum.fixturesToday), fmtDate(today) + " · EAT", "cyan") +
          statCard(t("upcoming"), num(sum.upcomingTotal), t("leagues") + ": " + num(sum.leaguesTotal || (s.leagues ? s.leagues.length : 0)) + " · " + num(s.leagues ? s.leagues.length : 0) + " " + t("calendar") , "") +
          statCard(t("settled"), num(sum.settled), t("hits") + ": " + num(sum.hits) + " · " + t("misses") + ": " + num(sum.misses), "pink") +
          statCard(t("hitRate"), pct(sum.hitRate), t("matchesHist") + ": " + num(sum.historyFinished), "amber") +
        "</div>" +
      "</section>" +

      '<section id="safest">' +
        '<h2 class="pixel-title">' + t("safestTitle") + "</h2>" +
        '<p class="muted">' + t("safestSub") + "</p>" +
        '<div id="home-picks" class="panel"><div class="empty">' + t("loading") + "</div></div>" +
      "</section>" +

      '<section>' +
        '<h2 class="pixel-title">' + t("pulseTitle") + "</h2>" +
        '<div class="grid four">' +
          statCard(t("wfHit"), pct(wf.hitRate), t("wfN") + ": " + num(wf.n), "cyan") +
          statCard(t("wfBrier"), wf.brier == null ? "—" : Number(wf.brier).toFixed(4), t("calibration") + " " + pct(s.walkforward.calibratedHitRate), "") +
          statCard(t("wfLL"), wf.logLoss == null ? "—" : Number(wf.logLoss).toFixed(4), t("topPick") + " " + pct(wf.avgConfidence), "amber") +
          statCard(t("upcoming"), num(sum.upcomingTotal), t("allLeaguesCount") + ": " + num(sum.leaguesTotal || (s.leagues ? s.leagues.length : 0)), "pink") +
        "</div>" +
        '<div class="panel" style="margin-top:16px"><h3>' + t("weights") + "</h3>" +
          modelWeightsHtml(s.walkforward.weights || {}) +
        "</div>" +
      "</section>" +

      '<section id="news">' +
        '<h2 class="pixel-title">' + t("newsTitle") + "</h2>" +
        '<p class="muted">' + t("newsSub") + "</p>" +
        '<div id="home-news" class="panel"></div>' +
      "</section>";

    // safest picks
    var pickDate = (s.dates || []).indexOf(today) >= 0 ? today : (s.dates || [])[(s.dates || []).length - 1];
    var picksEl = document.getElementById("home-picks");
    if (!pickDate) {
      picksEl.innerHTML = '<div class="empty">' + t("noSlate") + "</div>";
    } else {
      loadSlate(pickDate).then(function (sl) {
        var items = (sl.items || []).slice().sort(function (a, b) { return ((b.top && b.top.p) || 0) - ((a.top && a.top.p) || 0); }).slice(0, 10);
        if (!items.length) { picksEl.innerHTML = '<div class="empty">' + t("noFixtures") + "</div>"; return; }
        var html = '<div class="muted small" style="margin-bottom:10px">' + fmtDate(pickDate) + " " + t("ko") + " · " + items.length + " " + t("topN") + "</div>";
        items.forEach(function (it, i) { html += matchAccHtml(it, i === 0); });
        picksEl.innerHTML = html;
      }).catch(function () { picksEl.innerHTML = '<div class="empty">' + t("loadErr") + "</div>"; });
    }
    // news
    var newsEl = document.getElementById("home-news");
    var news = s.news || [];
    if (!news.length) newsEl.innerHTML = '<div class="empty">' + t("noData") + "</div>";
    else {
      newsEl.innerHTML = news.map(function (n, i) {
        return '<details class="acc"' + (i === 0 ? " open" : "") + "><summary>" +
          '<span class="pick-main"><span class="news-src">' + esc(n.src) + '</span><span class="news-item"><a href="' + esc(n.link) + '" target="_blank" rel="noopener noreferrer">' + esc(n.title) + '</a></span></span>' +
          '<span class="news-time">' + esc(n.pub || "") + "</span></summary>" +
          '<div class="acc-body muted">' + esc(n.desc || n.title) + "</div></details>";
      }).join("");
    }
  }
  function statCard(k, v, s, cls) {
    return '<div class="stat"><span class="k">' + esc(k) + '</span><span class="v ' + (cls || "") + '">' + esc(v) + '</span><span class="s">' + esc(s) + "</span></div>";
  }
  function modelNames() {
    return { dc: t("model_dc"), pois: t("model_pois"), biv: t("model_biv"), form: t("model_form"), elo: t("model_elo"), ts: t("model_ts") };
  }
  function modelWeightsHtml(w) {
    var names = modelNames();
    var out = '<div class="grid two">';
    Object.keys(names).forEach(function (k) {
      var v = Number(w[k] || 0);
      out += '<div><div class="small">' + esc(names[k]) + ' <b style="color:var(--lime)">' + pct(v, 0) + "</b></div>" + bar(v, 20, k === "dc" ? "" : (k === "elo" ? "pk" : "cy")) + "</div>";
    });
    out += "</div>";
    return out;
  }

  /* ---------------- PREDICTION CENTER ---------------- */
  function renderPrediction() {
    var root = document.getElementById("page-root");
    var s = state.site;
    var dates = s.dates || [];
    var today = s.meta.eatToday;
    if (!state.date) state.date = dates.indexOf(today) >= 0 ? today : (dates[dates.length - 1] || today);

    var leagueOpts = '<option value="ALL">' + t("allLeagues") + "</option>";
    (s.leagues || []).forEach(function (l) {
      leagueOpts += '<option value="' + esc(l.lg) + '"' + (state.league === l.lg ? " selected" : "") + ">" + esc(l.lg) + " (" + l.count + ")</option>";
    });
    var timelineOpts =
      '<option value="ALL">' + t("allDay") + "</option>" +
      '<option value="M">' + t("morning") + "</option>" +
      '<option value="A">' + t("afternoon") + "</option>" +
      '<option value="E">' + t("evening") + "</option>";

    root.innerHTML =
      '<section>' +
        '<span class="kicker">' + t("predKicker") + "</span>" +
        '<h1 class="pixel-title big">' + t("predTitle") + "</h1>" +
        '<div class="panel controls">' +
          '<div class="field"><label for="date-input">' + t("date") + '</label><input id="date-input" type="date" value="' + esc(state.date) + '" min="' + esc(dates[0] || "") + '" max="' + esc(dates[dates.length - 1] || "") + '" list="date-list"><datalist id="date-list">' +
            dates.map(function (d) { return '<option value="' + d + '"></option>'; }).join("") +
          "</datalist></div>" +
          '<div class="seg">' +
            '<button type="button" id="prev-date">' + t("prevDay") + "</button>" +
            '<button type="button" id="today-date">' + t("todayBtn") + "</button>" +
            '<button type="button" id="next-date">' + t("nextDay") + "</button>" +
          "</div>" +
          '<div class="field"><label for="league-select">' + t("leagueLbl") + '</label><select id="league-select">' + leagueOpts + "</select></div>" +
          '<div class="field"><label for="timeline-select">' + t("timelineLbl") + '</label><select id="timeline-select">' + timelineOpts + "</select></div>" +
          '<div class="field"><label>' + t("boardMarket") + " / " + t("boardAcca") + '</label><div class="seg">' +
            '<button type="button" id="board-market" class="' + (state.board === "market" ? "on" : "") + '">' + t("boardMarket") + "</button>" +
            '<button type="button" id="board-acca" class="' + (state.board === "acca" ? "on" : "") + '">' + t("boardAcca") + "</button>" +
          "</div></div>" +
        "</div>" +
        '<div id="slate-status" class="muted small" style="margin:8px 0 12px"></div>' +
        '<div id="slate-root"><div class="empty">' + t("loading") + "</div></div>" +
      "</section>";

    var dateEl = document.getElementById("date-input");
    var leagueEl = document.getElementById("league-select");
    var tlEl = document.getElementById("timeline-select");
    dateEl.addEventListener("change", function () { state.date = dateEl.value; renderSlate(); });
    leagueEl.addEventListener("change", function () { state.league = leagueEl.value; renderSlate(); });
    tlEl.addEventListener("change", function () { state.timeline = tlEl.value; renderSlate(); });
    document.getElementById("prev-date").addEventListener("click", function () { stepDate(-1); });
    document.getElementById("next-date").addEventListener("click", function () { stepDate(1); });
    document.getElementById("today-date").addEventListener("click", function () {
      if (dates.indexOf(today) >= 0) { state.date = today; } else { state.date = dates[dates.length - 1] || today; }
      dateEl.value = state.date; renderSlate();
    });
    document.getElementById("board-market").addEventListener("click", function () {
      state.board = "market"; document.getElementById("board-market").classList.add("on"); document.getElementById("board-acca").classList.remove("on"); renderSlate();
    });
    document.getElementById("board-acca").addEventListener("click", function () {
      state.board = "acca"; document.getElementById("board-acca").classList.add("on"); document.getElementById("board-market").classList.remove("on"); renderSlate();
    });
    renderSlate();
  }
  function stepDate(dir) {
    var dates = (state.site && state.site.dates) || [];
    var i = dates.indexOf(state.date);
    if (i < 0) { i = dates.length - 1; } else { i = Math.max(0, Math.min(dates.length - 1, i + dir)); }
    state.date = dates[i] || state.date;
    var d = document.getElementById("date-input");
    if (d) d.value = state.date;
    renderSlate();
  }
  function inTimeline(ko, tl) {
    if (tl === "ALL") return true;
    var hh = parseInt((ko || "00:00").slice(0, 2), 10);
    if (isNaN(hh)) return true;
    if (tl === "M") return hh < 12;
    if (tl === "A") return hh >= 12 && hh < 18;
    return hh >= 18;
  }
  function renderSlate() {
    var root = document.getElementById("slate-root");
    var status = document.getElementById("slate-status");
    var s = state.site;
    var date = state.date;
    status.textContent = fmtDate(date) + " · " + t("loading");
    loadSlate(date).then(function (sl) {
      var items = sl.items || [];
      var filtered = items.filter(function (it) {
        return (state.league === "ALL" || it.lg === state.league) && inTimeline(it.ko, state.timeline);
      });
      var wfMatch = (s.walkforward && s.walkforward.leagues) || [];
      var known = (s.leagues || []).map(function (l) { return l.lg; });
      status.innerHTML = "<b style='color:var(--cyan)'>" + esc(fmtDate(date)) + "</b> · " + (sl.source === "walkforward" ? t("sourceWF") : t("sourceLive")) + " · " + filtered.length + " " + t("slateInfo") + (items.length !== filtered.length ? " / " + items.length : "");
      if (!filtered.length) {
        root.innerHTML = '<div class="empty">' + t("noFixtures") + "</div>";
        return;
      }
      if (state.board === "acca") { root.innerHTML = accaBoardHtml(filtered, sl); return; }
      var html = '<div class="notice">' + (state.lang === "fr" ? "Chaque ligne est un match pré-match figé. Les marchés sont des probabilités du modèle. @ = cote équitable (1 / probabilité) ; le flux gratuit n'a pas de cotes bookmakers." : "Each row is a frozen pre-match prediction. Markets are model probabilities. @ = fair odds (1 / probability); the free feed has no bookmaker prices.") + "</div>";
      filtered.forEach(function (it) { html += matchAccHtml(it, false); });
      root.innerHTML = html;
    }).catch(function () {
      status.textContent = fmtDate(date);
      root.innerHTML = '<div class="empty"><b>' + t("noSlate") + "</b><br>" + (s.dates || []).slice().reverse().slice(0, 8).map(esc).join(" · ") + "</div>";
    });
  }
  function accaBoardHtml(items, sl) {
    var picks = items.filter(function (it) { return it.top && it.top.p != null; }).slice().sort(function (a, b) { return b.top.p - a.top.p; });
    var s = state.site;
    var out = '<div class="notice cyan">' + t("accaSub") + "</div>";
    function card(n, title, legs) {
      if (!legs.length) return "";
      var comb = legs.reduce(function (acc, it) { return acc * Number(it.top.p); }, 1);
      var html = '<div class="acca-card"><h4>' + esc(title) + " · " + legs.length + " " + t("legs") + '</h4>';
      legs.forEach(function (it) {
        var st = itemHit(it);
        var mark = it.finished ? (st === true ? ' <span class="tag hit">' + t("hit") + "</span>" : (st === false ? ' <span class="tag miss">' + t("miss") + "</span>" : "")) : "";
        html += '<div class="acca-leg"><span>' + esc(it.ko || "") + " " + esc(it.h) + " – " + esc(it.a) + "<br><span class='muted small'>" + esc(pickName(it.top)) + "</span>" + mark + '</span><b>' + pct(it.top.p) + "</b></div>";
      });
      html += '<div class="acca-total">' + t("combined") + ": " + pct(comb, 2) + " · " + bar(comb, 18, "pk") + "</div></div>";
      return html;
    }
    out += '<div class="grid three">';
    out += card(3, t("acca3"), picks.slice(0, 3));
    out += card(5, t("acca5"), picks.slice(0, 5));
    out += card(8, t("acca80"), picks.filter(function (it) { return it.top.p >= 0.8; }).slice(0, 8));
    out += "</div>";
    // walk-forward acca history
    var acca = (s.walkforward && s.walkforward.acca) || [];
    if (acca.length) {
      out += '<div class="panel" style="margin-top:16px"><h3>' + t("accaHist") + '</h3><div class="tablewrap"><table class="data"><thead><tr><th>' + t("threshold") + '</th><th class="num">' + t("days") + '</th><th class="num">' + t("legs") + '</th><th class="num">' + t("legHitRate") + '</th><th class="num">' + t("winDays") + '</th><th class="num">' + t("dayRate") + '</th></tr></thead><tbody>';
      acca.forEach(function (a) {
        out += "<tr><td>TOP " + a.size + " / " + t("day") + '</td><td class="num">' + a.days + '</td><td class="num">' + a.legs + '</td><td class="num">' + pct(a.legHitRate) + '</td><td class="num">' + a.winningDays + '</td><td class="num">' + pct(a.dayWinRate) + "</td></tr>";
      });
      out += "</tbody></table></div></div>";
    }
    return out;
  }

  /* ---------------- PERFORMANCE ---------------- */
  function renderPerformance() {
    var root = document.getElementById("page-root");
    var s = state.site;
    var wf = s.walkforward || {};
    var sum = wf.summary || {};
    var live = s.live || {};
    var cats = s.categories || [];

    var html = '<section>' +
      '<span class="kicker">' + t("perfKicker") + "</span>" +
      '<h1 class="pixel-title big">' + t("perfTitle") + "</h1>" +
      '<div class="grid four">' +
        statCard(t("settled"), num(live.settled), t("hits") + ": " + num(live.hits) + " · " + t("misses") + ": " + num(live.misses), "cyan") +
        statCard(t("hitRate"), pct(live.hitRate), t("liveRecord"), "amber") +
        statCard(t("wfBrier"), live.brier == null ? "—" : Number(live.brier).toFixed(4), "Brier (live)", "") +
        statCard(t("wfLL"), live.logLoss == null ? "—" : Number(live.logLoss).toFixed(4), "Log Loss (live)", "pink") +
      "</div>" +
      '<div class="notice">' + t("liveSub") + "</div>" +
    "</section>";

    html += '<section><h2 class="pixel-title">' + t("wfRecord") + '</h2><p class="muted">' + t("wfSub") + "</p>" +
      '<div class="grid four">' +
        statCard(t("wfN"), num(sum.n), (wf.blocks || []).length + " blocks", "cyan") +
        statCard(t("wfHit"), pct(sum.hitRate), t("topPick") + " · " + pct(sum.avgConfidence), "") +
        statCard(t("wfBrier"), sum.brier == null ? "—" : Number(sum.brier).toFixed(4), t("calibration") + " " + pct(wf.calibratedHitRate), "amber") +
        statCard(t("wfLL"), sum.logLoss == null ? "—" : Number(sum.logLoss).toFixed(4), t("wfN") + ": " + num(sum.n), "pink") +
      "</div>" +
      '<div class="grid two" style="margin-top:16px">' +
        '<div class="panel"><h3>' + t("modelsTitle") + '</h3>' + modelTableHtml(wf.models || []) + "</div>" +
        '<div class="panel"><h3>' + t("weights") + '</h3>' + modelWeightsHtml(wf.weights || {}) + '<div class="muted small" style="margin-top:10px">' + t("method3") + "</div></div>" +
      "</div></section>";

    html += '<section><h2 class="pixel-title">' + t("calibTitle") + '</h2><p class="muted">' + t("calibSub") + "</p>" +
      '<div class="panel"><div class="tablewrap"><table class="data"><thead><tr><th>' + t("band") + '</th><th class="num">' + t("sample") + '</th><th class="num">' + t("predicted") + '</th><th class="num">' + t("actual") + '</th><th aria-hidden="true">▮▮▮</th><th class="num">' + t("factor") + "</th></tr></thead><tbody>";
    (wf.calibration || []).forEach(function (b) {
      var labelB = pct(b.lo, 0) + " – " + pct(b.hi >= 1 ? 1 : b.hi, 0);
      html += "<tr><td>" + labelB + '</td><td class="num">' + b.n + '</td><td class="num">' + (b.pred == null ? "—" : pct(b.pred)) + '</td><td class="num">' + (b.hit == null ? "—" : pct(b.hit)) + '</td><td>' + (b.hit == null ? "" : bar(b.hit, 10, "")) + '</td><td class="num">' + (b.factor == null ? "—" : Number(b.factor).toFixed(3)) + "</td></tr>";
    });
    html += "</tbody></table></div></div></section>";

    // market hit rates with filter
    html += '<section><h2 class="pixel-title">' + t("mktTitle") + '</h2><p class="muted">' + t("mktSub") + "</p>" +
      '<div class="controls panel">' +
        '<div class="field"><label for="mkt-cat">' + t("category") + '</label><select id="mkt-cat"><option value="ALL">' + t("allCats") + "</option>" +
        cats.map(function (c) { return '<option value="' + c.k + '"' + (state.mktCat === c.k ? " selected" : "") + ">" + esc(state.lang === "fr" ? c.fr : c.en) + "</option>"; }).join("") +
        "</select></div></div>" +
      '<div class="panel" style="margin-top:12px"><div id="mkt-table"></div></div></section>';

    // league coverage
    html += '<section><h2 class="pixel-title">' + t("leagueTitle") + '</h2><p class="muted">' + t("leagueSub") + "</p>" +
      '<div class="panel"><div class="tablewrap"><table class="data"><thead><tr><th>' + t("league") + '</th><th class="num">' + t("sample") + '</th><th class="num">' + t("hits") + '</th><th class="num">' + t("hitRate") + '</th><th>' + t("hitRate") + "</th></tr></thead><tbody>";
    (wf.leagues || []).slice(0, 90).forEach(function (l) {
      html += "<tr><td>" + esc(l.lg) + '</td><td class="num">' + l.n + '</td><td class="num">' + l.hits + '</td><td class="num">' + pct(l.hitRate) + '</td><td>' + bar(l.hitRate, 10, "cy") + "</td></tr>";
    });
    html += "</tbody></table></div></div></section>";

    // ledger
    html += '<section><h2 class="pixel-title">' + t("ledgerTitle") + '</h2><p class="muted">' + t("ledgerSub") + "</p>" +
      '<div class="panel"><div class="tablewrap"><table class="data"><thead><tr><th>' + t("date") + '</th><th>' + t("match") + '</th><th>' + t("league") + '</th><th>' + t("topPick") + '</th><th class="num">' + t("wfHit") + '</th><th class="num">' + t("score") + '</th><th class="num">' + t("result") + "</th></tr></thead><tbody id='ledger-body'></tbody></table></div></div>" +
      '<div class="panel" style="margin-top:12px"><h3>' + t("rawSlates") + '</h3><div class="small">' +
        '<a class="rawlink" href="data/site.json" target="_blank">' + t("rawSite") + "</a> · " +
        '<a class="rawlink" href="data/ledger.json" target="_blank">' + t("rawLedger") + "</a> · " +
        '<a class="rawlink" href="scripts/engine.py" target="_blank">' + t("rawEngine") + "</a>" +
      "</div></div></section>";

    // gates
    var gate = s.meta && s.meta.gates ? s.meta.gates : [];
    html += '<section><h2 class="pixel-title">' + t("gateTitle") + '</h2><div class="panel"><div class="grid two">';
    gate.forEach(function (g) {
      html += '<div>' + (g.ok ? '<span class="tag hit">' + t("gatePass") + "</span> " : '<span class="tag red">' + t("gateFail") + "</span> ") + esc(state.lang === "fr" ? g.fr : g.en) + ' <span class="muted small">— ' + esc(g.value) + "</span></div>";
    });
    html += "</div></div></section>";

    // methodology + disclaimer + sources
    html += '<section><h2 class="pixel-title">' + t("methodTitle") + '</h2><div class="panel">' +
      ["method1", "method2", "method3", "method4", "method5", "method6", "method7"].map(function (k, i) {
        return '<details class="acc"' + (i === 0 ? " open" : "") + '><summary><span class="pick-main">' + String(i + 1).padStart(2, "0") + " · " + t("methodTitle") + "</span></summary><div class='acc-body'>" + t(k) + "</div></details>";
      }).join("") +
      '</div><div class="notice pink" style="margin-top:14px"><b>' + t("disclaimerTitle") + ":</b> " + t("disclaimer") + "</div>";
    html += '<div class="panel" style="margin-top:14px"><h3>' + t("sourcesTitle") + "</h3><ul>";
    (s.meta.sources || []).forEach(function (src) {
      html += "<li><b style='color:var(--cyan)'>" + esc(src.name) + "</b> — " + esc(src.what) + ' · <a class="rawlink" href="' + esc(src.url) + '" target="_blank" rel="noopener">↗</a></li>';
    });
    html += "</ul></div></section>";

    root.innerHTML = html;

    // wire market filter
    var sel = document.getElementById("mkt-cat");
    function renderMkt() {
      var rows = (wf.markets || []).filter(function (r) { return state.mktCat === "ALL" || r.cat === state.mktCat; });
      var out = '<div class="tablewrap"><table class="data"><thead><tr><th>' + t("market") + '</th><th>' + t("category") + '</th><th class="num">' + t("n") + '</th><th class="num">' + t("hits") + '</th><th class="num">' + t("hitRate") + '</th><th>' + t("hitRate") + '</th><th class="num">' + t("expected") + '</th><th class="num">' + t("fair") + "</th></tr></thead><tbody>";
      rows.forEach(function (r) {
        out += "<tr><td>" + esc(state.lang === "fr" ? r.fr : r.en) + "</td><td>" + esc(catName(r.cat)) + '</td><td class="num">' + r.n + '</td><td class="num">' + r.hits + '</td><td class="num">' + pct(r.hitRate) + '</td><td>' + bar(r.hitRate, 8, r.hitRate >= r.exp ? "" : "pk") + '</td><td class="num">' + pct(r.exp) + '</td><td class="num">' + (r.fair != null ? Number(r.fair).toFixed(2) : "—") + "</td></tr>";
      });
      out += '</tbody></table></div><div class="muted small" style="margin-top:8px">' + t("fairNote") + "</div>";
      document.getElementById("mkt-table").innerHTML = out;
    }
    if (sel) sel.addEventListener("change", function () { state.mktCat = sel.value; renderMkt(); });
    renderMkt();

    // ledger rows
    var lb = document.getElementById("ledger-body");
    var led = s.ledger || [];
    if (!led.length) lb.innerHTML = '<tr><td colspan="7">' + t("noData") + "</td></tr>";
    else {
      lb.innerHTML = led.slice(0, 80).map(function (e) {
        var res = e.hit === true ? '<span class="tag hit">' + t("hit") + "</span>" : (e.hit === false ? '<span class="tag miss">' + t("miss") + "</span>" : '<span class="tag">' + t("pending") + "</span>");
        var sc = (e.hg != null ? e.hg + "–" + e.ag : "—");
        return "<tr><td>" + esc(e.d || "") + "</td><td>" + esc(e.h + " – " + e.a) + "</td><td>" + esc(e.lg || "") + "</td><td>" + esc(e.en || e.k || "") + '</td><td class="num">' + pct(e.p) + '</td><td class="num">' + esc(sc) + '</td><td class="num">' + res + "</td></tr>";
      }).join("");
    }
  }
  function modelTableHtml(rows) {
    var names = modelNames();
    if (!rows.length) return '<div class="muted">' + t("wfWait") + "</div>";
    var out = '<div class="tablewrap"><table class="data"><thead><tr><th>' + t("model") + '</th><th class="num">' + t("weight") + '</th><th class="num">' + t("wfHit") + '</th><th class="num">' + t("wfBrier") + '</th><th class="num">' + t("wfLL") + "</th></tr></thead><tbody>";
    rows.forEach(function (r) {
      out += "<tr><td>" + esc(names[r.model] || r.model) + '</td><td class="num">' + pct(r.weight, 0) + '</td><td class="num">' + pct(r.hitRate) + '</td><td class="num">' + Number(r.brier).toFixed(4) + '</td><td class="num">' + Number(r.logLoss).toFixed(4) + "</td></tr>";
    });
    out += "</tbody></table></div>";
    return out;
  }

  /* ---------------- page switch ---------------- */
  function renderPage() {
    if (!state.site) return;
    if (state.page === "home") { renderHome(); startSphere(); }
    else if (state.page === "prediction") renderPrediction();
    else renderPerformance();
  }

  function boot() {
    document.documentElement.lang = state.lang;
    if (!state.lastRefresh) {
      state.lastRefresh = Date.now();
      localStorage.setItem("plosiive.lastRefresh", state.lastRefresh);
    }
    renderChrome();
    initVideo();
    setInterval(tickClock, 1000);
    setInterval(tickFooter, 1000);
    jget("data/site.json").then(function (site) {
      state.site = site;
      if (!state.league) state.league = "ALL";
      renderChrome();
      renderPage();
      tickFooter();
    }).catch(function (e) {
      var root = document.getElementById("page-root");
      if (root) root.innerHTML = '<div class="empty"><b>' + t("loadErr") + "</b><br><span class='small'>" + esc(String(e && e.message ? e.message : e)) + "</span></div>";
    });
    // pause background animation when tab is hidden to save battery
    document.addEventListener("visibilitychange", function () {
      var v = document.getElementById("bg-video");
      if (v) { if (document.hidden) { try { v.pause(); } catch (e) {} } else { try { v.play(); } catch (e) {} } }
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
