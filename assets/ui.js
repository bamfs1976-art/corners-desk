/* Corners Desk: display helpers shared by the pages. No maths lives here;
   every number shown comes from assets/core.js. */
(function (root) {
  'use strict';
  var TZ = 'Europe/London';
  var LEAGUE_ORDER = ['PL', 'LL', 'SA'];

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function pct(p) { return p == null ? '–' : Math.round(p * 100) + '%'; }
  function one(x) { return x == null ? '–' : (Math.round(x * 10) / 10).toFixed(1); }
  function points(d) {
    if (d == null) return '';
    var v = Math.round(d * 100);
    return (v > 0 ? '+' : '') + v;
  }
  /* For small chances (accas): one decimal under 10%, two under 1%. */
  function pctFine(p) {
    if (p == null) return '–';
    var v = p * 100;
    return (v >= 10 ? Math.round(v) : v >= 1 ? v.toFixed(1) : v.toFixed(2)) + '%';
  }
  function oneIn(p) {
    if (!(p > 0)) return '';
    var n = 1 / p;
    return 'about 1 in ' + (n < 20 ? Math.round(n) : Math.round(n / 5) * 5).toLocaleString('en-GB');
  }
  function shortDay(iso) {
    return new Date(iso).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', timeZone: TZ });
  }
  function dayLabel(iso) {
    return new Date(iso).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', timeZone: TZ });
  }
  function dayKey(iso) {
    return new Date(iso).toLocaleDateString('en-CA', { timeZone: TZ });
  }
  function time(iso) {
    return new Date(iso).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: TZ });
  }
  function shortDate(d) {
    return new Date(d + 'T12:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: TZ });
  }
  function crest(club) {
    return club && club.img ? '<img src="' + esc(club.img) + '" alt="" loading="lazy" width="22" height="22">' : '';
  }
  function clubLink(lg, code, club) {
    return '<a href="club.html?lg=' + esc(lg) + '&amp;c=' + esc(code) + '">' + esc(club ? club.name : code) + '</a>';
  }
  function built(iso) {
    if (!iso) return '';
    var d = new Date(iso.replace('Z', ':00Z'));
    if (isNaN(d)) return '';
    return d.toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: TZ });
  }

  root.CornersUI = {
    TZ: TZ, LEAGUE_ORDER: LEAGUE_ORDER, esc: esc, pct: pct, one: one, points: points,
    pctFine: pctFine, oneIn: oneIn, shortDay: shortDay,
    dayLabel: dayLabel, dayKey: dayKey, time: time, shortDate: shortDate, crest: crest,
    clubLink: clubLink, built: built
  };
})(typeof globalThis !== 'undefined' ? globalThis : this);
