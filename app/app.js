/* Live Liar Meter: the static demo page. No libraries.
   Built from the owner's design system ("Live Liar Meter", casefile look):
   part 1 draws the design's six portraits, unchanged; part 2 is the design's
   case file app, fed with real games from data.js instead of made-up ones. */

/* ===== 1. Portraits: six people and one wolf, 200 x 240, lit from the left =====
   Recolour with CSS variables on any parent:
   --p-skin --p-shade --p-hair --p-cloth --p-fold --p-trim --p-ink */
(function () {
  'use strict';

  function headHalves(w, t, m, b) {
    var l = 100 - w, r = 100 + w;
    var full = 'M100 ' + t + 'C' + (100 + w * 0.7) + ' ' + t + ' ' + r + ' ' + (t + (m - t) * 0.35) + ' ' + r + ' ' + m +
      'C' + r + ' ' + (m + (b - m) * 0.55) + ' ' + (100 + w * 0.5) + ' ' + b + ' 100 ' + b +
      'C' + (100 - w * 0.5) + ' ' + b + ' ' + l + ' ' + (m + (b - m) * 0.55) + ' ' + l + ' ' + m +
      'C' + l + ' ' + (t + (m - t) * 0.35) + ' ' + (100 - w * 0.7) + ' ' + t + ' 100 ' + t + 'Z';
    var eye = m + 1, nose = m + (b - m) * 0.42, lip = m + (b - m) * 0.64;
    var half = 'M102 ' + t + 'C' + (100 + w * 0.7) + ' ' + t + ' ' + r + ' ' + (t + (m - t) * 0.35) + ' ' + r + ' ' + m +
      'C' + r + ' ' + (m + (b - m) * 0.55) + ' ' + (100 + w * 0.5) + ' ' + b + ' 100 ' + b +
      'C106 ' + (b - 8) + ' 104 ' + (lip + 8) + ' 100 ' + (lip + 2) + 'L103 ' + (nose + 5) + 'L92 ' + (nose + 2) +
      'L101 ' + (eye - 4) + 'C98 ' + (eye - 14) + ' 106 ' + (t + 14) + ' 102 ' + t + 'Z';
    return '<path fill="var(--p-shade)" d="M84 ' + (b - 22) + 'H116V186H84Z"/><path fill="var(--p-skin)" d="' + full + '"/><path fill="var(--p-shade)" d="' + half + '"/>';
  }
  function eyes(y, gap, brow, tilt) {
    function eye(x) {
      return '<path fill="var(--p-ink)" d="M' + (x - 9) + ' ' + y + 'Q' + x + ' ' + (y - 7) + ' ' + (x + 9) + ' ' + y + 'Q' + x + ' ' + (y + 5) + ' ' + (x - 9) + ' ' + y + 'Z"/>';
    }
    function b(x, s) {
      return '<path stroke="var(--p-hair)" stroke-width="' + brow + '" stroke-linecap="round" fill="none" d="M' + (x - 10 * s) + ' ' + (y - 11 - tilt) + 'L' + (x + 9 * s) + ' ' + (y - 12 + tilt) + '"/>';
    }
    return eye(100 - gap) + eye(100 + gap) + b(100 - gap, 1) + b(100 + gap, -1);
  }
  function mouth(y, w, bend) {
    return '<path stroke="var(--p-ink)" stroke-width="3.4" stroke-linecap="round" fill="none" d="M' + (100 - w) + ' ' + y + 'Q100 ' + (y + bend) + ' ' + (100 + w) + ' ' + y + '"/>';
  }
  function path(fill, d) { return '<path fill="var(--p-' + fill + ')" d="' + d + '"/>'; }
  function dots(fill, list, r) {
    return list.map(function (c) { return '<circle fill="var(--p-' + fill + ')" cx="' + c[0] + '" cy="' + c[1] + '" r="' + r + '"/>'; }).join('');
  }

  var art = {
    /* headscarf tied under the chin */
    mirela: function () {
      return path('cloth', 'M8 240C12 200 44 182 80 172H120C156 182 188 200 192 240Z') +
        path('fold', 'M120 172C156 182 188 200 192 240H112L104 190Z') +
        path('trim', 'M100 30C60 30 46 64 48 102C49 132 60 154 80 168H120C140 154 151 132 152 102C154 64 140 30 100 30Z') +
        headHalves(33, 62, 104, 150) +
        path('hair', 'M66 96C70 70 86 60 100 60C114 60 130 70 134 96C124 80 112 75 100 75C88 75 76 80 66 96Z') +
        eyes(104, 15, 4, -1) + mouth(132, 8, 3) +
        path('trim', 'M66 140C76 158 88 164 100 164C112 164 124 158 134 140L138 154L122 172L140 206L106 182L100 188L94 182L60 206L78 172L62 154Z') +
        dots('skin', [[62, 66], [80, 46], [104, 40], [128, 50], [142, 72], [57, 92], [144, 98], [58, 120], [80, 176], [121, 178]], 3.6);
    },
    /* bald, big square beard, braces */
    osk: function () {
      return path('cloth', 'M0 240C2 196 38 178 72 168H128C162 178 198 196 200 240Z') +
        path('fold', 'M128 168C162 178 198 196 200 240H108L104 186Z') +
        path('trim', 'M44 181L60 175L72 240H54ZM156 181L140 175L128 240H146Z') +
        path('skin', 'M60 92C50 90 50 112 62 114ZM140 92C150 90 150 112 138 114Z') +
        headHalves(40, 36, 96, 152) +
        path('hair', 'M60 100C62 112 66 118 74 119C84 112 92 112 100 114C108 112 116 112 126 119C134 118 138 112 140 100C146 130 146 168 128 190C118 200 108 196 100 206C92 196 82 200 72 190C54 168 54 130 60 100Z') +
        eyes(94, 18, 8, 2) +
        path('ink', 'M84 130Q100 122 116 130Q100 138 84 130Z');
    },
    /* centre parting, long plait over the shoulder, high collar */
    tamsin: function () {
      return path('hair', 'M100 34C62 34 52 66 54 100C55 130 52 150 46 172H154C148 150 145 130 146 100C148 66 138 34 100 34Z') +
        path('cloth', 'M14 240C18 202 50 186 80 176H120C150 186 182 202 186 240Z') +
        path('fold', 'M120 176C150 186 182 202 186 240H106L102 196Z') +
        path('trim', 'M76 152H124L130 184L100 200L70 184Z') +
        headHalves(32, 56, 100, 154) +
        path('hair', 'M100 50C84 54 70 72 66 104C58 84 66 44 100 42C134 44 142 84 134 104C130 72 116 54 100 50Z') +
        eyes(102, 14, 3.5, -2) + mouth(134, 7, -2) +
        path('hair', 'M136 120C152 126 156 144 148 156C160 164 160 182 148 190C158 198 156 214 146 220L142 240H130L128 218C120 210 122 196 130 190C120 180 122 164 132 158C126 146 128 130 136 120Z') +
        '<path stroke="var(--p-fold)" stroke-width="3" fill="none" d="M129 146L150 158M128 178L150 192M127 208L146 222"/>';
    },
    /* wide hat pulled low, turned-up collar, pointed beard */
    bram: function () {
      return path('cloth', 'M10 240C14 204 44 186 78 176H122C156 186 186 204 190 240Z') +
        path('fold', 'M122 176C156 186 186 204 190 240H110L102 190Z') +
        headHalves(30, 56, 98, 162) +
        path('hair', 'M70 92L76 92L80 118L72 112ZM130 92L124 92L120 118L128 112Z') +
        path('hair', 'M84 132C92 126 108 126 116 132L112 138C106 134 94 134 88 138ZM90 148H110L100 178Z') +
        eyes(101, 14, 4, 4) + mouth(141, 6, 1) +
        path('cloth', 'M78 176L64 138L98 196ZM122 176L136 138L102 196Z') +
        path('trim', 'M98 196L102 196L112 240H88Z') +
        path('hair', 'M24 84C44 74 58 74 62 72L68 34C72 24 88 28 100 28C112 28 128 24 132 34L138 72C142 74 156 74 176 84C152 96 126 92 100 92C74 92 48 96 24 84Z') +
        path('trim', 'M63 66L65 54C88 60 112 60 135 54L137 66C112 73 88 73 63 66Z');
    },
    /* round curls, round glasses, scarf */
    junie: function () {
      return dots('hair', [[62, 70], [84, 48], [112, 46], [138, 66], [146, 94], [54, 96], [56, 122], [145, 121]], 23) +
        path('cloth', 'M16 240C20 204 50 188 80 178H120C150 188 180 204 184 240Z') +
        path('fold', 'M120 178C150 188 180 204 184 240H106L102 196Z') +
        headHalves(35, 56, 104, 152) +
        dots('hair', [[76, 64], [98, 56], [121, 63]], 15) +
        eyes(105, 16, 3.5, -3) +
        '<g fill="none" stroke="var(--p-ink)" stroke-width="3"><circle cx="83" cy="104" r="13.5"/><circle cx="117" cy="104" r="13.5"/><path d="M96 102Q100 99 104 102"/></g>' +
        mouth(132, 10, 7) +
        path('trim', 'M66 156C84 168 116 168 134 156L142 176C118 192 82 192 58 176Z') +
        path('trim', 'M116 178L138 172L146 226L122 230Z');
    },
    /* flat cap, big pale moustache, knitted scarf */
    hollis: function () {
      return path('cloth', 'M6 240C10 200 42 182 76 172H124C158 182 190 200 194 240Z') +
        path('fold', 'M124 172C158 182 190 200 194 240H110L104 190Z') +
        path('skin', 'M62 100C52 98 52 120 64 122ZM138 100C148 98 148 120 136 122Z') +
        headHalves(38, 50, 102, 154) +
        path('hair', 'M62 84L70 84L71 112L64 108ZM138 84L130 84L129 112L136 108Z') +
        eyes(103, 17, 6, -1) +
        path('skin', 'M100 120C90 114 74 118 64 134C76 144 92 142 100 134C108 142 124 144 136 134C126 118 110 114 100 120Z') +
        '<path fill="none" stroke="var(--p-ink)" stroke-width="2.6" stroke-linecap="round" d="M100 120C90 114 74 118 64 134C76 144 92 142 100 134C108 142 124 144 136 134C126 118 110 114 100 120Z"/>' +
        path('trim', 'M66 160C84 172 116 172 134 160L142 182C118 198 82 198 58 182Z') +
        path('hair', 'M54 80C50 48 76 30 104 32C134 34 152 52 150 74L166 82C150 92 126 90 100 88C80 87 64 88 54 80Z') +
        path('fold', 'M150 74L166 82C150 92 126 90 100 88C112 82 132 78 150 74Z');
    },
    wolf: function () {
      return path('cloth', 'M4 240C14 196 40 176 64 162H136C160 176 186 196 196 240Z') +
        path('hair', 'M100 206L74 176L44 150L52 132L36 112L46 92L40 18L78 58L100 54L122 58L160 18L154 92L164 112L148 132L156 150L126 176Z') +
        path('fold', 'M100 206L126 176L156 150L148 132L164 112L154 92L160 18L122 58L100 54Z') +
        path('shade', 'M50 40L70 64L54 84ZM150 40L130 64L146 84Z') +
        path('skin', 'M62 108L92 118L88 128L70 122ZM138 108L108 118L112 128L130 122Z') +
        path('trim', 'M88 168H112L104 180H96Z') +
        '<path stroke="var(--p-trim)" stroke-width="3.5" fill="none" d="M100 180V190L84 182M100 190L116 182"/>';
    }
  };
  function portrait(id, label) {
    return '<svg class="portrait" viewBox="0 0 200 240" preserveAspectRatio="xMidYMax slice" ' +
      (label ? 'role="img" aria-label="' + label + '"' : 'aria-hidden="true"') + '>' + art[id]() + '</svg>';
  }

  function plain(text) { return text.replace(/\[\[|\]\]/g, ''); }
  function escText(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;'); }
  /* [[double brackets]] = the words that moved the Word meter */
  function markup(text) { return escText(text).replace(/\[\[/g, '<mark class="tell">').replace(/\]\]/g, '</mark>'); }

  window.LiarMeter = { portrait: portrait, plain: plain, markup: markup,
    faces: ['mirela', 'osk', 'tamsin', 'bram', 'junie', 'hollis'] };
})();

/* ===== 2. The case file app: LiarMeter.caseFile(host, data) =====
   The design's look B, fed with real games from app/data.js (window.LIAR_DATA,
   written by src/export_app.py). Every number on the meters is out of fold:
   the game was scored by models that never saw it.
     Word meter  Phase 3 belief engine (SPEC's update rule), only the speaker moves
     Talk meter  talk-amount model, held at the base rate for the first lines
   Both are the chance of being the wolf, and both start at the same base rate. */
(function () {
  'use strict';
  var L = window.LiarMeter;
  var SPEEDS = [1, 2, 4];
  var STORE = 'live-liar-meter:results:v1';

  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); }
  function list(names) { return names.length < 2 ? names.join('') : names.slice(0, -1).join(', ') + ' and ' + names[names.length - 1]; }
  var NUM = ['No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six'];
  function nice(total, most) { var s = [1, 2, 5, 10, 20, 25, 50, 100, 200, 500]; for (var i = 0; i < s.length; i++) if (total / s[i] <= most) return s[i]; return 1000; }
  function pct(p) { return Math.round(p * 100) + '%'; }

  /* ---------- game logic ---------- */

  /* a known name keeps its own face; anyone else gets one from their name, never the same face twice at a table */
  function faces(names) {
    var taken = {}, out = [];
    names.forEach(function (n, i) { var f = n.toLowerCase(); if (L.faces.indexOf(f) >= 0 && !taken[f]) { taken[f] = 1; out[i] = f; } });
    names.forEach(function (n, i) {
      if (out[i]) return;
      var h = 0; for (var c = 0; c < n.length; c++) h = (h * 31 + n.charCodeAt(c)) >>> 0;
      for (var k = 0; k < L.faces.length; k++) { var f = L.faces[(h + k) % L.faces.length]; if (!taken[f]) { taken[f] = 1; out[i] = f; break; } }
    });
    return out;
  }

  /* Reading time at 1x: long lines stay up longer, up to 16 seconds. */
  function hold(text) { return Math.min(16000, 900 + text.length * 36); }

  /* The meters after every line come precomputed: word[t][seat], talk[t][seat], t = 0 before the first line. */
  function prepare(c) {
    var time = 0;
    c.lines.forEach(function (l) { time += hold(L.plain(l.text)); });
    var snaps = c.word.map(function (row, t) { return row.map(function (w, i) { return { word: w, talk: c.talk[t][i] }; }); });
    return { id: c.id, players: c.players, faces: faces(c.players), lines: c.lines, wolves: c.wolves, votes: c.votes, base: c.base,
      total: c.lines.length, meters: snaps, minutes: Math.max(1, Math.round(time / 60000)) };
  }

  /* Which players does this line name, and where? Worked out by export_app.py on the shown text. */
  function named(l) { return (l.names || []).map(function (x) { return { seat: x[0], at: x[1] }; }); }

  /* every seat that shares the highest value: one seat is a pick, more is a tie */
  function highest(m, key) {
    var best = Math.max.apply(null, m.map(function (p) { return p[key]; })), out = [];
    m.forEach(function (p, i) { if (p[key] === best) out.push(i); });
    return out;
  }

  function tallyOf(night) {
    var t = night.players.map(function () { return 0; });
    (night.votes || []).forEach(function (v) { if (v != null) t[v]++; });
    return t;
  }

  /* Everybody's pick, and whether it was right.
     Right means naming a player who started as a werewolf; with no starting wolf, only No wolf is right.
     The meters pick their highest bar at the line where you guessed, so they can never say No wolf;
     a tie for highest is a miss. Humans pick the most-voted player; if nobody got more than one vote
     that is No wolf; a tie at two or more votes is a miss, and so is a game with no recorded votes. */
  function judge(night, guess, at) {
    var m = night.meters[at], hasWolf = night.wolves.length > 0;
    function meter(who, key) {
      var top = highest(m, key), p = m[top[0]][key];
      if (top.length > 1) return { who: who, seats: [], label: 'No single pick', tie: true,
        why: key === 'talk' && at <= DATA.talkHold ? 'Still at the base rate, ' + pct(p) + ' for everyone' : 'Tied at ' + pct(p) + ', no single highest bar' };
      return { who: who, seats: top, why: 'Highest bar at line ' + at + ': ' + pct(p) };
    }
    var votes = tallyOf(night), cast = votes.reduce(function (a, b) { return a + b; }, 0), most = Math.max.apply(null, votes), tied = [];
    votes.forEach(function (v, i) { if (v === most) tied.push(i); });
    var humans = !cast ? { who: 'Humans', seats: [], label: 'No pick', miss: true, why: 'No votes recorded for this game' }
      : most <= 1 ? { who: 'Humans', seats: [], none: true, why: 'Nobody got more than one vote' }
      : tied.length > 1 ? { who: 'Humans', seats: tied, tie: true, why: 'Tied on ' + most + ' votes each, which counts as a miss' }
      : { who: 'Humans', seats: tied, why: most + ' of ' + cast + ' votes' };
    var picks = [
      { who: 'You', seats: guess === 'none' ? [] : [guess], none: guess === 'none', why: at >= night.total ? 'After the whole tape' : 'At line ' + at + ' of ' + night.total },
      meter('Word meter', 'word'),
      meter('Talk meter', 'talk'),
      humans
    ];
    picks.forEach(function (p) {
      p.right = p.tie || p.miss ? false : p.none ? !hasWolf : night.wolves.indexOf(p.seats[0]) >= 0;
    });
    return { guess: guess, at: at, picks: picks };
  }

  /* ---------- drawing ---------- */

  /* pencil tally marks in fives; they shrink as the count grows so 100 still fits */
  function marks(n, size) {
    var out = '', h = size || (n <= 40 ? 24 : n <= 80 ? 18 : 12), w = h * .28;
    for (var g = 0; g < n; g += 5) {
      var k = Math.min(5, n - g), d = '', i;
      for (i = 0; i < Math.min(4, k); i++) d += 'M' + (3 + i * w + ((g + i) % 3) * .6).toFixed(1) + ' ' + (2 + (i % 2)) + 'l' + (((g + i) % 2) * 1.4 - .7).toFixed(1) + ' ' + (h - 4);
      if (k === 5) d += 'M0 ' + (h * .72).toFixed(1) + 'L' + (w * 4 + 2).toFixed(1) + ' ' + (h * .24).toFixed(1);
      out += '<svg class="marks" style="margin-right:' + (h * .25).toFixed(1) + 'px" width="' + (w * 4 + 4).toFixed(1) + '" height="' + h + '" aria-hidden="true"><path style="stroke-width:' + Math.max(1.3, h * .092).toFixed(2) + '" d="' + d + '"/></svg>';
    }
    return out;
  }
  var RING = '<svg class="ring" viewBox="0 0 220 330" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M128 8C40 2 8 70 8 160C8 262 48 324 116 322C186 320 214 250 212 158C210 62 176 14 92 18"/></svg>';

  /* where each photo hangs: left, top, tilt. "none" is the No wolf card. */
  var SPOTS = {
    3: [[626, 190, -2], [804, 150, 1.5], [982, 196, -1.5]],
    4: [[640, 30, -2.2], [862, 24, 1.6], [692, 366, 1.4], [914, 372, -1.8]],
    5: [[582, 34, -2.2], [768, 22, 1.5], [954, 38, -1.4], [668, 366, 1.7], [858, 374, -1.8]],
    6: [[570, 34, -1.8], [755, 22, 1.3], [940, 36, -1.2], [574, 372, 1.4], [758, 364, -1.2], [943, 374, 1.5]]
  };
  function spots(n) { return SPOTS[Math.max(3, Math.min(6, n))]; }

  var corkArt = (function () {
    var seed = 7, rnd = function () { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, out = '';
    ['#8d6537', '#d0a974', '#9c7141', '#c79c66'].forEach(function (t, k) {
      var d = ''; for (var i = 0; i < 620; i++) { var w = 1.5 + rnd() * 5, h = 1 + rnd() * 2.6; d += 'M' + (rnd() * 1280).toFixed(0) + ' ' + (rnd() * 800).toFixed(0) + 'l' + w.toFixed(1) + ' ' + (rnd() * 3 - 1.5).toFixed(1) + 'l-' + (w * .4).toFixed(1) + ' ' + h.toFixed(1) + 'z'; }
      out += '<path fill="' + t + '" opacity="' + (k % 2 ? .5 : .42) + '" d="' + d + '"/>';
    });
    return '<svg class="cork" viewBox="0 0 1280 800" aria-hidden="true">' + out + '</svg>';
  })();
  var FOLDER = '<svg class="folder-back" viewBox="0 0 540 664" aria-hidden="true"><path d="M0 34Q0 22 12 22H300L322 0H470L492 22H528Q540 22 540 34V652Q540 664 528 664H12Q0 664 0 652Z"/></svg>';
  var ICON = {
    play: '<svg viewBox="0 0 18 15"><path d="M3 0l13 7.500L3 15z"/></svg>', pause: '<svg viewBox="0 0 18 15"><path d="M3 0h4.500v15H3zM10.500 0H15v15h-4.500z"/></svg>',
    next: '<svg viewBox="0 0 18 15"><path d="M2 0l10 7.500L2 15zM13 0h3v15h-3z"/></svg>', back: '<svg viewBox="0 0 18 15"><path d="M9 0v15L0 7.500zM18 0v15L9 7.500z"/></svg>'
  };

  function shot(night, seat, wolf) { return '<span class="shot">' + L.portrait(wolf ? 'wolf' : night.faces[seat]) + '</span>'; }

  /* ---------- saved results: only finished guesses, first one per case ---------- */
  function load() { try { return JSON.parse(localStorage.getItem(STORE) || '{}'); } catch (e) { return {}; } }
  function save(saved) { try { localStorage.setItem(STORE, JSON.stringify(saved)); } catch (e) { /* private mode: the score lasts until the page closes */ } }

  var DATA = null;

  /* ---------- the app ---------- */

  L.caseFile = function (host, data) {
    DATA = data;
    var nights = data.cases.map(prepare), results = {}, saved = load(), speed = 1;
    var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    function find(id) { return nights.filter(function (n) { return n.id === id; })[0]; }
    Object.keys(saved).forEach(function (id) { var n = find(+id), s = saved[id]; if (n && s && s.at >= 1 && s.at <= n.total) results[n.id] = judge(n, s.guess, s.at); });

    host.innerHTML = '<main class="cf-app" data-theme="casefile">' + corkArt + '<div class="stage"></div></main>';
    var root = host.firstChild, stage = root.querySelector('.stage'), leave = null;
    function $(s) { return stage.querySelector(s); }
    function $$(s) { return Array.prototype.slice.call(stage.querySelectorAll(s)); }
    function nextCase() { return nights.filter(function (n) { return !results[n.id]; })[0]; }
    function score() {
      var s = { played: 0, rows: ['You', 'Word meter', 'Talk meter', 'Humans'].map(function (w) { return { who: w, won: 0 }; }) };
      Object.keys(results).forEach(function (id) { s.played++; results[id].picks.forEach(function (p, i) { if (p.right) s.rows[i].won++; }); });
      return s;
    }
    function show(name, html) { if (leave) { leave(); leave = null; } root.setAttribute('data-screen', name); root.removeAttribute('data-mode'); stage.innerHTML = html; labelFull(); }

    /* ----- Home ----- */
    var AUROC = { 'Word meter': data.auroc.word.auroc, 'Talk meter': data.auroc.talk.auroc, 'Humans': data.auroc.humans.auroc };
    function home() {
      var s = score(), up = nextCase(), best = Math.max.apply(null, s.rows.map(function (r) { return r.won; })), alone = best && s.rows.filter(function (r) { return r.won === best; }).length === 1;
      show('home',
        '<section class="sheet pitch"><span class="pin"></span><h1 class="case-hero">Live Liar Meter</h1><p>Hear a real Werewolf game. Name the wolf.</p></section>' +
        '<section class="sheet score"><span class="pin"></span><h2 class="case-title">' + (s.played ? 'Score after ' + s.played + (s.played === 1 ? ' case' : ' cases') : 'No cases closed yet') + '</h2>' +
          '<table>' + s.rows.map(function (r) {
            return '<tr' + (alone && r.won === best ? ' class="lead"' : '') + '><th scope="row"><span class="case-name">' + r.who + '</span>' + (AUROC[r.who] ? '<span class="case-label">AUROC ' + AUROC[r.who].toFixed(3) + '</span>' : '') + '</th><td class="tallies">' + marks(r.won) + '</td><td class="won case-title"><span>' + r.won + (alone && r.won === best ? RING : '') + '</span></td></tr>';
          }).join('') + '</table>' +
          '<p class="about case-note">AUROC over ' + data.auroc.talk.games + ' real games, where 0.50 is chance. The Word meter is not clearly better than chance. The meters always pick their highest bar, so they can never say No wolf.</p></section>' +
        '<section class="pile"><h2 class="case-title">Pick a case</h2><div class="folders" tabindex="0" aria-label="Cases">' + nights.map(function (n, i) {
          var r = results[n.id], solved = r && r.picks[0].right;
          return '<button class="folder' + (n === up ? ' is-next' : '') + '" data-open="' + n.id + '" style="--tab:' + (i % 3) + '" aria-label="Case ' + n.id + '. ' + esc(list(n.players)) + '. ' + n.total + ' lines. ' + (r ? (solved ? 'Solved.' : 'Missed.') : 'Not opened yet.') + '">' +
            '<span class="tab case-name">Case ' + n.id + '</span><span class="body"><span class="minis">' + n.faces.map(function (_, k) { return shot(n, k); }).join('') + '</span>' +
            '<span class="names">' + esc(n.players.join(', ')) + '</span><span class="case-label">' + n.total + ' lines, about ' + n.minutes + ' min</span>' +
            (r ? '<span class="stamp ' + (solved ? 'yes' : 'no') + '">' + (solved ? 'Solved' : 'Missed') + '</span>' : '') + '</span></button>';
        }).join('') + '</div></section>' +
        '<div class="desk"><p class="prompt case-button">' + (up ? 'Next up: Case ' + up.id + '. ' + NUM[up.players.length] + ' players, ' + up.total + ' lines.' : 'Every case is closed.') + '</p><div class="right">' + FULL +
          (up ? '<button class="rubber" data-open="' + up.id + '">Open Case ' + up.id + '</button>' : '') + '</div></div>');
      var f = $('.folder.is-next') || $('.folder:last-child'), box = $('.folders');
      if (f) box.scrollTop = f.offsetTop - 190;
    }
    var FULL = '<button class="paperbtn case-button" data-full></button>';

    /* ----- photos, shared by Replay and Reveal ----- */
    function board(night, mode, res) {
      var at = spots(night.players.length), votes = tallyOf(night);
      function pos(i) { return 'left:' + at[i][0] + 'px;top:' + at[i][1] + 'px;--tilt:' + at[i][2] + 'deg'; }
      var out = '<div class="pics" aria-hidden="true">' + night.players.map(function (_, i) { return '<div class="pic" style="' + pos(i) + '">' + shot(night, i, mode === 'reveal' && night.wolves.indexOf(i) >= 0) + '</div>'; }).join('') + '</div>' +
        (mode === 'replay' ? '<svg class="string" viewBox="0 0 1280 800" aria-hidden="true"></svg>' : '');
      var el = mode === 'replay' ? 'button' : 'div';
      out += '<div class="suspects">' + night.players.map(function (name, i) {
        var wolf = mode === 'reveal' && night.wolves.indexOf(i) >= 0, mine = mode === 'reveal' && res.guess === i;
        var voters = night.votes ? night.votes.map(function (v, k) { return v === i ? night.players[k] : ''; }).filter(Boolean) : [];
        /* the "Your guess" tag sits above the photo; on the top row of a small table that is off the board, so it comes down */
        return '<' + el + ' class="suspect' + (mine ? ' is-picked' : '') + '" data-pick="' + i + '" style="' + pos(i) + '"><span class="pin"></span><span class="label">' +
          '<span class="case-name' + (name.length > 10 ? ' long' : '') + '"><span>' + esc(name) + '</span></span>' +
          (mode === 'replay'
            ? '<span class="meter word case-label"><span>Word meter</span><span class="pct" data-pct="word"></span><span class="bar"><span class="fill"></span></span></span>' +
              '<span class="meter talk case-label"><span>Talk meter</span><span class="pct" data-pct="talk"></span><span class="bar"><span class="fill"></span></span></span>'
            : '<span class="votes case-label">' + (votes[i] ? votes[i] + (votes[i] === 1 ? ' vote' : ' votes') : 'No votes') + '<span>' + marks(votes[i], 17) + '</span></span>' + (voters.length ? '<span class="voters case-note">' + esc(voters.join(', ')) + '</span>' : '')) +
          '</span>' + (wolf ? '<span class="stamp big wolf">Wolf</span>' : mine ? '<span class="stamp big clear">Innocent</span>' : '') + RING + (mine ? '<span class="tag case-label"' + (at[i][1] < 36 ? ' style="top:' + (6 - at[i][1]) + 'px"' : '') + '>Your guess</span>' : '') + '</' + el + '>';
      }).join('');
      var none = mode === 'reveal' && res.guess === 'none';
      out += '<' + el + ' class="nowolf' + (none ? ' is-picked' : '') + '" data-pick="none"><span class="pin"></span><span class="case-name">No wolf</span>' +
        (mode === 'reveal' && !night.wolves.length ? '<span class="stamp big wolf">True</span>' : none ? '<span class="stamp big clear">Wrong</span>' : '') + RING + (none ? '<span class="tag case-label">Your guess</span>' : '') + '</' + el + '></div>';
      return out;
    }

    /* ----- Replay ----- */
    function replay(night, startAt) {
      var at = 0, playing = false, timer = 0, typing = 0, pick = null, follow = true, missed = 0, total = night.total;
      var step = nice(total, 12), ticks = '';
      for (var t = 0; t <= total; t += step) ticks += '<path d="M' + (14 + t / total * 172).toFixed(1) + ' ' + (t % (step * 2) ? 49 : 46) + 'V53"/>';
      var pins = spots(night.players.length).map(function (s) { return [s[0] + 78, s[1] + 8]; });

      show('replay',
        FOLDER + '<span class="folder-tab case-name">Live Liar Meter</span>' +
        '<section class="page"><header><h1 class="case-title">Case ' + night.id + '</h1><button class="link case-label" data-home>All cases</button></header>' +
          '<ol class="log" role="log" aria-label="Transcript" tabindex="0"></ol>' +
          '<p class="start case-line">' + NUM[night.players.length] + ' players, ' + total + ' lines. There can be one wolf, two, or none. Press Play to hear the tape.</p>' +
          '<button class="catchup case-label" data-catchup hidden></button></section>' +
        board(night, 'replay') +
        '<p class="sticky case-label">Red string: mentions.</p>' +
        '<div class="desk"><div class="recorder"><div class="tape"><svg viewBox="0 0 200 56" aria-hidden="true">' +
            '<g class="wound"><circle data-left cx="56" cy="22" r="20"/><circle data-right cx="144" cy="22" r="10"/></g>' +
            '<g class="reel"><circle cx="56" cy="22" r="8"/><path d="M54.500 12h3v20h-3zM46 20.500h20v3H46z"/></g><g class="reel"><circle cx="144" cy="22" r="8"/><path d="M142.500 12h3v20h-3zM134 20.500h20v3h-20z"/></g>' +
            '<g class="scale">' + ticks + '</g><path class="needle" d="M14 43V55"/></svg><p class="case-label" data-count></p></div>' +
          '<button class="key main case-button" data-play></button><button class="key case-button" data-next>' + ICON.next + 'Next</button>' +
          '<div class="speed" role="group" aria-label="Speed"><span class="case-label">Speed</span><span>' + SPEEDS.map(function (x) { return '<button class="key case-button" data-speed="' + x + '">' + x + 'x</button>'; }).join('') + '</span></div>' +
          '<button class="key case-button" data-restart>' + ICON.back + 'Start over</button></div>' +
        '<p class="prompt case-button" role="status"></p>' +
        '<div class="right"><span class="when-listening">' + FULL + '</span><button class="rubber when-listening" data-guess>Guess the wolf</button>' +
          '<button class="paperbtn case-button when-guessing" data-back>Keep listening</button><button class="rubber when-guessing" data-lock>Lock in guess</button></div></div>');

      var log = $('.log');

      function hang(from, to, draw) {
        var a = pins[from], b = pins[to], d = 'M' + a + 'Q' + (a[0] + b[0]) / 2 + ' ' + ((a[1] + b[1]) / 2 + 22) + ' ' + b;
        $('.string').innerHTML = '<g' + (draw ? ' class="draw"' : '') + '><path class="sh" pathLength="1" d="' + d + '" transform="translate(2 5)"/><path class="st" pathLength="1" d="' + d + '"/></g>';
      }
      function cut() { $('.string').innerHTML = ''; }

      function add(i) {
        var l = night.lines[i], li = document.createElement('li');
        li.className = 'line';
        li.innerHTML = '<b class="case-speaker">' + esc(night.players[l.who]) + ':</b> <span class="said">' + L.markup(l.text) + '</span>';
        log.appendChild(li); return li;
      }
      /* Types the line in word by word. The words already hold their place, so nothing jumps.
         The string goes up when the name is typed, and moves on if a second name follows. */
      function finish() {
        clearInterval(typing); typing = 0;
        $$('.log .w:not(.on)').forEach(function (w) { w.classList.add('on'); }); $$('.log .wait').forEach(function (m) { m.classList.remove('wait'); });
      }
      function type(li, l, hits) {
        var words = [], pos = 0;
        (function walk(n) {
          Array.prototype.slice.call(n.childNodes).forEach(function (c) {
            if (c.nodeType !== 3) { c.classList.add('wait'); walk(c); return; }
            var f = document.createDocumentFragment();
            c.textContent.split(/(\s+)/).forEach(function (bit) {
              if (!bit) return;
              if (/^\s/.test(bit)) f.appendChild(document.createTextNode(bit));
              else { var s = document.createElement('span'); s.className = 'w'; s.textContent = bit; f.appendChild(s); words.push({ el: s, end: pos + bit.length }); }
              pos += bit.length;
            });
            n.replaceChild(f, c);
          });
        })(li.querySelector('.said'));
        var i = 0, each = Math.max(16, Math.min(150, hold(L.plain(l.text)) * .55 / speed / Math.max(1, words.length)));
        typing = setInterval(function () {
          var w = words[i++]; if (!w) { finish(); return; }
          w.el.classList.add('on');
          if (follow && w.el.offsetTop > log.scrollTop + log.clientHeight - 64) log.scrollTop = w.el.offsetTop - log.clientHeight + 120;   /* a message taller than the page scrolls as it is typed */
          var m = w.el.parentNode; if (m.classList.contains('wait')) m.classList.remove('wait');
          while (hits.length && hits[0].at < w.end) hang(l.who, hits.shift().seat, true);
          if (i >= words.length) finish();
        }, each);
      }

      function draw(li, fresh) {
        var l = night.lines[at - 1], m = night.meters[at], done = at / total;
        $$('.line.is-now').forEach(function (n) { n.classList.remove('is-now'); });
        $('.start').hidden = at > 0;
        $$('.suspect').forEach(function (b, i) {
          b.style.setProperty('--word-level', m[i].word.toFixed(4)); b.style.setProperty('--talk-level', m[i].talk.toFixed(4));
          b.querySelector('[data-pct="word"]').textContent = pct(m[i].word);
          b.querySelector('[data-pct="talk"]').textContent = pct(m[i].talk);
          b.classList.toggle('is-talking', !!l && l.who === i);
          b.setAttribute('aria-label', night.players[i] + '. Word meter ' + pct(m[i].word) + ', Talk meter ' + pct(m[i].talk) + ' chance of being the wolf.');
        });
        $('[data-count]').textContent = 'Line ' + at + ' of ' + total;
        /* equal tape on each side of the middle, whatever the length: the wound area moves, not the radius */
        $('[data-left]').setAttribute('r', Math.sqrt(400 - done * 300).toFixed(2)); $('[data-right]').setAttribute('r', Math.sqrt(100 + done * 300).toFixed(2));
        $('.needle').style.transform = 'translateX(' + (done * 172).toFixed(2) + 'px)';
        $('[data-next]').disabled = $('[data-play]').disabled = at >= total;
        $('[data-restart]').disabled = $('[data-guess]').disabled = at === 0;
        finish(); cut();
        if (l) {
          (li || log.querySelector('.line:last-of-type')).classList.add('is-now');
          var hits = named(l);
          if (fresh && !calm) type(li, l, hits); else if (hits.length) hang(l.who, hits[hits.length - 1].seat);
        }
        if (at >= total) { var end = document.createElement('li'); end.className = 'end case-line'; end.textContent = 'The tape ends here, just before they vote. Who is the wolf?'; log.appendChild(end); }
        scroll(fresh);
      }
      /* Follow the newest line, unless the reader has scrolled up to check something. */
      function scroll(fresh) {
        if (!follow && fresh) { missed++; $('[data-catchup]').hidden = false; $('[data-catchup]').textContent = missed + (missed === 1 ? ' new line below' : ' new lines below'); return; }
        follow = true; missed = 0; $('[data-catchup]').hidden = true;
        var last = log.querySelector('.is-now');
        log.scrollTop = last && last.offsetHeight > log.clientHeight - 60 ? last.offsetTop - 40 : log.scrollHeight;
      }
      log.addEventListener('scroll', function () {
        var last = log.querySelector('.is-now'), tall = last && last.offsetHeight > log.clientHeight - 60;
        follow = tall ? log.scrollTop >= last.offsetTop - 60 : log.scrollHeight - log.scrollTop - log.clientHeight < 48;
        if (follow) { missed = 0; $('[data-catchup]').hidden = true; }
      });

      function next() { if (at >= total) return; var li = add(at); at++; draw(li, true); if (at >= total) play(false); }
      function wait() { clearTimeout(timer); timer = setTimeout(function () { next(); if (playing) wait(); }, at ? hold(L.plain(night.lines[at - 1].text)) / speed : 0); }
      function play(on) {
        playing = on && at < total; clearTimeout(timer); root.classList.toggle('is-playing', playing);
        $('[data-play]').innerHTML = (playing ? ICON.pause : ICON.play) + (playing ? 'Pause' : 'Play');
        if (playing) { next(); if (playing) wait(); }
      }
      function setSpeed(x) {
        speed = x; root.style.setProperty('--tempo', (1 / x).toFixed(3));
        $$('[data-speed]').forEach(function (b) { b.setAttribute('aria-pressed', String(+b.getAttribute('data-speed') === x)); });
        if (playing) wait();
      }
      function go(n) { play(false); follow = true; log.innerHTML = ''; at = n; var li; for (var i = 0; i < n; i++) li = add(i); draw(li, false); }
      function mode(m) { if (m === 'guess') { play(false); finish(); } root.setAttribute('data-mode', m); choose(null); }
      function choose(p) {
        pick = p;
        $$('[data-pick]').forEach(function (b) { var on = b.getAttribute('data-pick') === String(p); b.classList.toggle('is-picked', on); if (root.getAttribute('data-mode') === 'guess') b.setAttribute('aria-pressed', String(on)); else b.removeAttribute('aria-pressed'); });
        $('.prompt').innerHTML = p === null ? 'Who is the wolf? Pick a photo, or No wolf.<small class="case-note">If there are two wolves, naming either one counts. The meters pick their highest bar, so they never say No wolf.</small>' : p === 'none' ? 'You say nobody is the wolf.' : 'You accuse ' + esc(night.players[p]) + '.';
        $('[data-lock]').disabled = p === null;
      }

      onAct = {
        next: function () { play(false); next(); }, play: function () { play(!playing); }, restart: function () { go(0); },
        speed: function (v) { setSpeed(+v); }, catchup: function () { follow = true; scroll(false); log.focus({ preventScroll: true }); },
        guess: function () { if (at) mode('guess'); }, back: function () { mode('listen'); },
        pick: function (v) { if (!at) return; if (root.getAttribute('data-mode') !== 'guess') mode('guess'); choose(v === 'none' ? v : +v); },
        lock: function () {
          if (pick === null || !at) return;
          var res = judge(night, pick, at), first = !results[night.id];
          if (first) { results[night.id] = res; saved[night.id] = { guess: pick, at: at }; save(saved); }
          reveal(night, res, first);
        },
        key: function (e) {
          if (root.getAttribute('data-mode') === 'guess') return;
          if (e.key === 'ArrowRight') { e.preventDefault(); play(false); next(); }
          else if (e.key === ' ' && !e.target.closest('button')) { e.preventDefault(); play(!playing); }
        }
      };
      leave = function () { clearTimeout(timer); clearInterval(typing); root.classList.remove('is-playing'); onAct = {}; };
      mode('listen'); setSpeed(speed); go(startAt || 0);
      /* line heights change when the fonts arrive: settle on the newest line again */
      if (document.fonts) document.fonts.ready.then(function () { if (log.isConnected && follow) scroll(false); });
    }

    /* ----- Reveal: only reached after a guess is locked in ----- */
    function reveal(night, res, first) {
      var W = night.wolves, names = W.map(function (w) { return night.players[w]; }), you = res.picks[0], left = night.total - res.at, up = nextCase(), s = score();
      var early = left > 0 ? ' with ' + left + (left === 1 ? ' line' : ' lines') + ' to go.' : '.';
      var verdict = you.right
        ? (!W.length ? 'You said No wolf, and you were right.' : W.length > 1 ? 'You caught one of the two' + early : 'You caught the wolf' + early)
        : res.guess === 'none' ? 'You said No wolf, but there ' + (W.length > 1 ? 'were two.' : 'was one.')
        : 'You accused ' + night.players[res.guess] + (W.length ? ', who was innocent.' : '. Nobody was a wolf.');
      var rule = !W.length ? 'With no wolf at the table, only No wolf counts as right, and the meters can never say it.' : W.length > 1 ? 'With two wolves, naming either one counts as right.' : '';
      var headline = !W.length ? 'Nobody started as a wolf.' : list(names) + (W.length > 1 ? ' started as the wolves.' : ' started as the wolf.');
      if (!first) rule = 'Only your first guess on a case counts for the score.';
      show('reveal',
        FOLDER + '<span class="folder-tab case-name">Live Liar Meter</span>' +
        '<section class="page report"><header><h2 class="case-name">Case ' + night.id + '</h2></header>' +
          '<h1 class="case-headline' + (headline.length > 20 ? ' long' : '') + '">' + esc(headline) + '</h1>' +
          '<p class="case-line">' + esc(verdict) + (rule ? ' ' + rule : '') + '</p><ul>' + res.picks.map(function (p) {
            var label = p.label || (p.seats.length ? list(p.seats.map(function (x) { return night.players[x]; })) : 'No wolf');
            return '<li><span class="mini' + (p.seats.length > 1 ? ' two' : '') + '">' + (p.seats.length ? p.seats.slice(0, 2).map(function (x) { return shot(night, x); }).join('') : '<span class="blank"></span>') + '</span>' +
              '<span class="pick"><span class="case-label">' + p.who + '</span><b>' + esc(label) + '</b><span class="case-note">' + esc(p.why) + '</span></span>' +
              '<span class="stamp ' + (p.right ? 'yes' : 'no') + '">' + (p.right ? 'Right' : 'Wrong') + '</span></li>';
          }).join('') + '</ul></section>' +
        board(night, 'reveal', res) +
        '<div class="desk"><p class="prompt case-button">Score after ' + s.played + (s.played === 1 ? ' case' : ' cases') + '<small class="case-note">' + s.rows.map(function (r) { return r.who + ' ' + r.won; }).join(', ') + '</small></p>' +
          '<div class="right"><button class="paperbtn case-button" data-home>All cases</button><button class="paperbtn case-button" data-again="' + night.id + '">Hear it again</button>' +
          (up ? '<button class="rubber" data-open="' + up.id + '">Open Case ' + up.id + '</button>' : '') + '</div></div>');
    }

    /* ----- one set of listeners for every screen ----- */
    var onAct = {};
    root.addEventListener('click', function (e) {
      var b = e.target.closest('button, [data-pick]'); if (!b || b.disabled) return;
      if (b.hasAttribute('data-home')) return home();
      if (b.hasAttribute('data-full')) { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().catch(function () {}); return; }
      if (b.hasAttribute('data-again')) return replay(find(+b.getAttribute('data-again')), 0);
      if (b.hasAttribute('data-open')) { var n = find(+b.getAttribute('data-open')), r = results[n.id]; return r ? reveal(n, r, true) : replay(n, 0); }
      ['next', 'play', 'restart', 'speed', 'catchup', 'guess', 'back', 'lock', 'pick'].some(function (a) { if (!b.hasAttribute('data-' + a)) return false; if (onAct[a]) onAct[a](b.getAttribute('data-' + a)); return true; });
    });
    document.addEventListener('keydown', function (e) { if (onAct.key && !e.metaKey && !e.ctrlKey && !e.altKey) onAct.key(e); });

    /* the scene is drawn at 1280 x 800 and scaled as one picture to fit the window */
    function labelFull() { $$('[data-full]').forEach(function (b) { b.hidden = !document.fullscreenEnabled; b.textContent = document.fullscreenElement ? 'Exit full screen' : 'Full screen'; }); }
    function fit() { root.style.zoom = Math.min(window.innerWidth / 1280, window.innerHeight / 800); labelFull(); }
    document.addEventListener('fullscreenchange', fit);
    window.addEventListener('resize', fit);
    fit();

    home();
    return { home: home, replay: function (id, n) { replay(find(id), n || 0); }, results: results };
  };
  L._case = { prepare: prepare, judge: judge };
})();
