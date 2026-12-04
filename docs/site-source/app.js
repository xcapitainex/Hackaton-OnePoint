// Hackathon Epitech × onepoint — interactions : sélecteur d'OS, boutons copier, check-list.
(function () {
  "use strict";

  // --- Sélecteur d'OS (prise en main) ---
  var osPick = document.querySelector(".os-pick");
  var radios = document.querySelectorAll('input[name="os"]');
  if (osPick && radios.length) {
    var KEY = "oa-os";
    var saved = null;
    try { saved = localStorage.getItem(KEY); } catch (e) { /* stockage indisponible */ }
    var guess = /Windows/i.test(navigator.userAgent) ? "win"
      : /Mac/i.test(navigator.userAgent) ? "mac"
        : "linux";
    var current = (saved === "win" || saved === "mac" || saved === "linux") ? saved : guess;

    var apply = function (v) {
      document.querySelectorAll("[data-os]").forEach(function (el) {
        el.hidden = el.getAttribute("data-os") !== v;
      });
    };
    radios.forEach(function (r) {
      if (r.value === current) { r.checked = true; }
      r.addEventListener("change", function () {
        apply(r.value);
        try { localStorage.setItem(KEY, r.value); } catch (e) { /* tant pis */ }
      });
    });
    osPick.hidden = false;
    apply(current);
  }

  // --- Boutons « Copier » ---
  document.querySelectorAll(".copy").forEach(function (btn) {
    var block = btn.closest(".codeblock");
    var pre = block && block.querySelector("pre");
    if (!pre) { return; }
    btn.hidden = false;
    btn.addEventListener("click", function () {
      var text = pre.textContent.trim() + "\n";
      var done = function (ok) {
        btn.textContent = ok ? "Copié ✓" : "Échec";
        setTimeout(function () { btn.textContent = "Copier"; }, 2000);
      };
      var fallback = function () {
        var range = document.createRange();
        range.selectNodeContents(pre);
        var sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
        var ok = false;
        try { ok = document.execCommand("copy"); } catch (e) { /* refusé */ }
        sel.removeAllRanges();
        done(ok);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, fallback);
      } else {
        fallback();
      }
    });
  });

  // --- Compte à rebours (J−x) ---
  var cd = document.querySelector("[data-countdown]");
  if (cd) {
    var days = Math.ceil((new Date(2026, 11, 4) - Date.now()) / 864e5);
    if (days > 1) { cd.textContent = "J−" + days; cd.hidden = false; }
    else if (days === 1) { cd.textContent = "C'est demain !"; cd.hidden = false; }
    else if (days === 0) { cd.textContent = "C'est aujourd'hui !"; cd.hidden = false; }
  }

  // --- Petits secrets : 5 clics sur la mascotte, ou le code Konami ---
  var mascot = document.querySelector(".mascot");
  if (mascot) {
    var taps = 0;
    mascot.addEventListener("click", function () {
      taps += 1;
      if (taps < 5) { return; }
      taps = 0;
      var runner = mascot.cloneNode(true);
      runner.className = "mascot-run";
      document.body.appendChild(runner);
      setTimeout(function () { runner.remove(); }, 2600);
    });
  }
  var KONAMI = ["ArrowUp", "ArrowUp", "ArrowDown", "ArrowDown", "ArrowLeft", "ArrowRight", "ArrowLeft", "ArrowRight", "b", "a"];
  var kPos = 0;
  document.addEventListener("keydown", function (e) {
    kPos = e.key === KONAMI[kPos] ? kPos + 1 : (e.key === KONAMI[0] ? 1 : 0);
    if (kPos < KONAMI.length) { return; }
    kPos = 0;
    for (var i = 0; i < 30; i += 1) {
      var c = document.createElement("i");
      c.className = "confetti cf" + (i % 10 + 1) + (i % 3 === 0 ? " cf-b" : i % 3 === 1 ? " cf-s" : "");
      document.body.appendChild(c);
      setTimeout((function (el) { return function () { el.remove(); }; }(c)), 4200);
    }
  });

  // --- Check-list persistante ---
  var list = document.querySelector("[data-checklist]");
  if (list) {
    var boxes = list.querySelectorAll('input[type="checkbox"]');
    var counter = document.querySelector("[data-checklist-count]");
    var LKEY = "oa-check-" + location.pathname;
    try {
      var state = JSON.parse(localStorage.getItem(LKEY) || "[]");
      boxes.forEach(function (b, i) { if (state[i]) { b.checked = true; } });
    } catch (e) { /* stockage indisponible */ }
    var update = function () {
      var n = 0;
      boxes.forEach(function (b) { if (b.checked) { n += 1; } });
      if (counter) { counter.textContent = n + " / " + boxes.length; }
      try {
        localStorage.setItem(LKEY, JSON.stringify(
          Array.prototype.map.call(boxes, function (b) { return b.checked ? 1 : 0; })
        ));
      } catch (e) { /* tant pis */ }
    };
    boxes.forEach(function (b) { b.addEventListener("change", update); });
    update();
  }

  // --- Grille de notation du jury (notation.html) ---
  var grille = document.querySelector("[data-grille]");
  if (grille) {
    var GKEY = "oa-notation";
    var SVGNS = "http://www.w3.org/2000/svg";
    var REGLES = [["regleAxes", "05"], ["regleRendu", "06"]];
    var criteres = Array.prototype.slice.call(grille.querySelectorAll("tr[data-critere]"));
    var bonusLignes = Array.prototype.slice.call(grille.querySelectorAll("tr[data-bonus]"));
    var liste = grille.querySelector("[data-g-liste]");
    var etat = grille.querySelector("[data-g-etat]");
    var champ = function (nom) { return grille.querySelector('[data-g="' + nom + '"]'); };

    var el = function (tag, attrs, texte) {
      var n = document.createElement(tag);
      Object.keys(attrs || {}).forEach(function (k) { n.setAttribute(k, attrs[k]); });
      if (texte !== undefined) { n.textContent = texte; }
      return n;
    };
    var choix = function (id, valeurs, nom) {
      var s = el("select", { id: id, "aria-label": nom });
      valeurs.forEach(function (v) { s.appendChild(el("option", { value: v }, v === "" ? "—" : v)); });
      return s;
    };
    var cellule = function (controle, titre) { var td = el("td", { "data-titre": titre }); td.appendChild(controle); return td; };

    // Une ligne par critère : points /5, originalité /2, commentaire.
    criteres.forEach(function (tr) {
      var c = tr.getAttribute("data-critere");
      var nom = tr.getAttribute("data-libelle");
      tr.appendChild(cellule(choix("g-" + c + "-points", ["", "0", "1", "2", "3", "4", "5"], nom + " : points sur 5"), "Points /5"));
      tr.appendChild(cellule(choix("g-" + c + "-orig", ["", "0", "1", "2"], nom + " : originalité sur 2"), "Originalité /2"));
      tr.appendChild(cellule(el("input", { type: "text", id: "g-" + c + "-com", autocomplete: "off", "aria-label": nom + " : commentaire" }), "Commentaire"));
    });
    bonusLignes.forEach(function (tr) {
      var b = tr.getAttribute("data-bonus");
      var th = el("th", { scope: "row" });
      th.appendChild(el("input", { type: "text", id: "g-bonus" + b + "-texte", autocomplete: "off",
        placeholder: "Idée " + b, "aria-label": "Bonus " + b + " : idée" }));
      tr.appendChild(th);
      tr.appendChild(el("td", { "class": "g-vide" }, "—"));
      tr.appendChild(cellule(choix("g-bonus" + b + "-points", ["", "0", "1", "2", "3", "4", "5"], "Bonus " + b + " : points sur 5"), "Points /5"));
      tr.appendChild(el("td", { "class": "g-vide" }));
    });

    var val = function (id) { var n = document.getElementById(id); return n ? n.value : ""; };
    var lire = function () {
      var s = { criteres: {}, bonus: [] };
      grille.querySelectorAll("[data-g]").forEach(function (n) {
        s[n.getAttribute("data-g")] = n.type === "checkbox" ? n.checked : n.value;
      });
      criteres.forEach(function (tr) {
        var c = tr.getAttribute("data-critere");
        s.criteres[c] = { points: val("g-" + c + "-points"), orig: val("g-" + c + "-orig"), com: val("g-" + c + "-com") };
      });
      bonusLignes.forEach(function (tr) {
        var b = tr.getAttribute("data-bonus");
        s.bonus.push({ texte: val("g-bonus" + b + "-texte"), points: val("g-bonus" + b + "-points") });
      });
      return s;
    };
    var poser = function (id, v) { var n = document.getElementById(id); if (n) { n.value = v || ""; } };
    var ecrire = function (s) {
      s = s || {};
      grille.querySelectorAll("[data-g]").forEach(function (n) {
        var v = s[n.getAttribute("data-g")];
        if (n.type === "checkbox") { n.checked = !!v; } else { n.value = v || ""; }
      });
      criteres.forEach(function (tr) {
        var c = tr.getAttribute("data-critere");
        var x = (s.criteres || {})[c] || {};
        poser("g-" + c + "-points", x.points);
        poser("g-" + c + "-orig", x.orig);
        poser("g-" + c + "-com", x.com);
      });
      bonusLignes.forEach(function (tr, i) {
        var b = tr.getAttribute("data-bonus");
        var x = (s.bonus || [])[i] || {};
        poser("g-bonus" + b + "-texte", x.texte);
        poser("g-bonus" + b + "-points", x.points);
      });
    };

    // Stockage : une grille par équipe, dans ce navigateur seulement.
    var charger = function () {
      try { return JSON.parse(localStorage.getItem(GKEY) || "{}") || {}; } catch (e) { return {}; }
    };
    var sauver = function (tout) {
      try { localStorage.setItem(GKEY, JSON.stringify(tout)); return true; } catch (e) { return false; }
    };
    var cle = function (nom) { return nom.trim().toLowerCase(); };
    var majListe = function (choisie) {
      var tout = charger();
      while (liste.options.length > 1) { liste.remove(1); }
      Object.keys(tout).sort().forEach(function (k) {
        liste.appendChild(el("option", { value: k }, tout[k].equipe || k));
      });
      liste.value = choisie && tout[choisie] ? choisie : "";
    };
    var signaler = function (msg) {
      etat.textContent = msg;
      clearTimeout(signaler.t);
      signaler.t = setTimeout(function () { etat.textContent = ""; }, 2500);
    };

    // Graphique : une barre horizontale par critère, sur une piste de 5 points.
    var svg = function (tag, attrs, texte) {
      var n = document.createElementNS(SVGNS, tag);
      Object.keys(attrs || {}).forEach(function (k) { n.setAttribute(k, attrs[k]); });
      if (texte !== undefined) { n.textContent = texte; }
      return n;
    };
    var graphe = function (s) {
      var L = 640, H = 28, X0 = 200, LARG = 340, haut = criteres.length * H + 24;
      var racine = svg("svg", { viewBox: "0 0 " + L + " " + haut, "class": "g-svg", role: "img",
        "aria-label": "Points par critère sur 5" });
      [0, 1, 2, 3, 4, 5].forEach(function (g) {
        var x = X0 + g * LARG / 5;
        racine.appendChild(svg("line", { x1: x, x2: x, y1: 0, y2: criteres.length * H, "class": "g-svg-grille" }));
        racine.appendChild(svg("text", { x: x, y: criteres.length * H + 16, "text-anchor": "middle", "class": "g-svg-axe" }, String(g)));
      });
      criteres.forEach(function (tr, i) {
        var c = tr.getAttribute("data-critere");
        var x = s.criteres[c];
        var y = i * H;
        var g = svg("g", {});
        var note = x.points === "" ? "non noté" : x.points + " / 5";
        g.appendChild(svg("title", {}, tr.getAttribute("data-libelle") + " : " + note + (x.orig ? ", originalité +" + x.orig : "")));
        g.appendChild(svg("text", { x: X0 - 10, y: y + H / 2 + 4, "text-anchor": "end",
          "class": "g-svg-libelle" + (tr.getAttribute("data-groupe") === "principal" ? " g-svg-principal" : "") }, tr.getAttribute("data-libelle")));
        g.appendChild(svg("rect", { x: X0, y: y + 6, width: LARG, height: H - 12, rx: 4, "class": "g-svg-piste" }));
        if (x.points !== "" && Number(x.points) > 0) {
          g.appendChild(svg("rect", { x: X0, y: y + 6, width: LARG * Number(x.points) / 5, height: H - 12, rx: 4, "class": "g-svg-barre" }));
        }
        g.appendChild(svg("text", { x: X0 + LARG + 10, y: y + H / 2 + 4, "class": "g-svg-valeur" },
          (x.points === "" ? "—" : x.points) + (x.orig && x.orig !== "0" ? "  +" + x.orig : "")));
        racine.appendChild(g);
      });
      return racine;
    };

    var nb = function (v) { var n = parseFloat(v); return isNaN(n) ? 0 : n; };
    var recap = function (s) {
      var r = function (nom) { return grille.querySelector('[data-recap="' + nom + '"]'); };
      var principal = 0, secondaire = 0, orig = 0, bonus = 0, nP = 0, nS = 0;
      var coms = r("commentaires");
      coms.textContent = "";
      criteres.forEach(function (tr) {
        var c = tr.getAttribute("data-critere");
        var x = s.criteres[c];
        if (tr.getAttribute("data-groupe") === "principal") { principal += nb(x.points); nP += 1; }
        else { secondaire += nb(x.points); nS += 1; }
        orig += nb(x.orig);
        if (x.com.trim()) {
          var li = el("li");
          li.appendChild(el("strong", {}, tr.getAttribute("data-libelle") + " : "));
          li.appendChild(document.createTextNode(x.com));
          coms.appendChild(li);
        }
      });
      s.bonus.forEach(function (b, i) {
        if (!b.texte && b.points === "") { return; }
        bonus += nb(b.points);
        var li = el("li");
        li.appendChild(el("strong", {}, "Bonus " + (i + 1) + " (+" + (b.points || "0") + ") : "));
        li.appendChild(document.createTextNode(b.texte));
        coms.appendChild(li);
      });
      r("equipe").textContent = s.equipe ? "· " + s.equipe : "· équipe à renseigner";
      r("total").textContent = String(principal + secondaire + orig + bonus);
      r("detail").textContent = "Principaux " + principal + " / " + nP * 5 + " · Secondaires " + secondaire + " / " + nS * 5 +
        " · Originalité +" + orig + " · Bonus +" + bonus;
      var maintenant = new Date();
      r("meta").textContent = "Jury : " + (s.jury || "—") + " · " +
        maintenant.toLocaleDateString("fr-FR", { day: "numeric", month: "long" }) + " " +
        maintenant.toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" });
      r("outils").textContent = "Harness et modèle : " + (s.outils || "—");
      r("kit").textContent = "Estimation du kit (validée) — finale " + (s.kitFinale || "—") + " / 110 · audit-05 " +
        (s.kit05 || "—") + " / 110 · pièges signalés " + (s.kitPieges || "—");
      var manquees = REGLES.filter(function (x) { return !s[x[0]]; }).map(function (x) { return x[1]; });
      var regles = r("regles");
      regles.textContent = manquees.length ? "⚠ Règle(s) non validée(s) : " + manquees.join(", ") : "✓ Règles 05 et 06 validées";
      regles.className = "g-recap-regles " + (manquees.length ? "g-regles-ko" : "g-regles-ok");
      var zone = r("graphe");
      zone.textContent = "";
      zone.appendChild(graphe(s));
    };

    var courante = "";
    var surSaisie = function () {
      var s = lire();
      recap(s);
      if (!s.equipe.trim()) { return; }
      var tout = charger();
      var k = cle(s.equipe);
      if (courante && courante !== k) { delete tout[courante]; }
      s.maj = new Date().toISOString();
      tout[k] = s;
      courante = k;
      if (sauver(tout)) { majListe(k); signaler("Enregistré"); } else { signaler("Stockage indisponible : faites la capture avant de quitter"); }
    };
    grille.addEventListener("input", function (e) { if (e.target !== liste) { surSaisie(); } });
    grille.addEventListener("change", function (e) { if (e.target !== liste) { surSaisie(); } });

    liste.addEventListener("change", function () {
      var tout = charger();
      if (!liste.value || !tout[liste.value]) { return; }
      courante = liste.value;
      ecrire(tout[courante]);
      recap(lire());
      signaler("Grille de « " + (tout[courante].equipe || courante) + " » chargée");
    });
    grille.querySelector('[data-g-action="nouvelle"]').addEventListener("click", function () {
      courante = "";
      ecrire({ jury: champ("jury").value });
      liste.value = "";
      recap(lire());
      champ("equipe").focus();
      signaler("Nouvelle grille");
    });
    grille.querySelector('[data-g-action="effacer"]').addEventListener("click", function () {
      var nom = champ("equipe").value.trim();
      if (!nom || !window.confirm("Effacer la grille de « " + nom + " » ?")) { return; }
      var tout = charger();
      delete tout[cle(nom)];
      sauver(tout);
      courante = "";
      ecrire({ jury: champ("jury").value });
      majListe("");
      recap(lire());
      signaler("Grille effacée");
    });

    // Au chargement : reprendre la dernière grille modifiée.
    var tout0 = charger();
    var derniere = Object.keys(tout0).sort(function (a, b) {
      return String(tout0[b].maj || "").localeCompare(String(tout0[a].maj || ""));
    })[0];
    if (derniere) { courante = derniere; ecrire(tout0[derniere]); }
    majListe(courante);
    recap(lire());
    var sansJs = document.querySelector("[data-grille-sans-js]");
    if (sansJs) { sansJs.hidden = true; }
    grille.hidden = false;
  }
})();
