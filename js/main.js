/* 내용(전화·진료시간 등)은 모두 HTML에 들어 있고, 이 스크립트는 동작만 담당합니다. */
(function () {
  document.documentElement.classList.add("js");

  // 모바일 메뉴 (전체 화면 오버레이)
  var burger = document.getElementById("burger");
  var nav = document.getElementById("mainnav");
  function setMenu(open) {
    if (!burger || !nav) return;
    nav.classList.toggle("open", open);
    burger.setAttribute("aria-expanded", open ? "true" : "false");
    burger.setAttribute("aria-label", open ? "메뉴 닫기" : "메뉴 열기");
    var bt = burger.querySelector(".bt"); if (bt) bt.textContent = open ? "닫기" : "메뉴";
    document.body.classList.toggle("menu-open", open);
  }
  if (burger && nav) {
    burger.addEventListener("click", function () { setMenu(!nav.classList.contains("open")); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setMenu(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") setMenu(false); });
    window.addEventListener("resize", function () { if (window.innerWidth > 920) setMenu(false); });
  }

  // 오늘 진료 여부 (한국 시간 기준)
  var SCHEDULE = { // 요일 0=일 … 6=토, [시작분, 종료분] 목록
    1: [[570, 750], [840, 1200]], 2: [[570, 750], [840, 1200]], 3: [[570, 750], [840, 1200]],
    4: [[840, 1200]], 5: [[570, 750], [840, 1200]], 6: [[570, 780]], 0: []
  };
  var LABEL = { 1: 0, 2: 0, 3: 0, 5: 0, 4: 1, 6: 2, 0: 3 };
  try {
    var now = new Date(new Date().toLocaleString("en-US", { timeZone: "Asia/Seoul" }));
    var d = now.getDay(), m = now.getHours() * 60 + now.getMinutes();
    var el = document.getElementById("openNow");
    var OV = {};
    try { OV = JSON.parse((el && el.getAttribute("data-overrides")) || "{}"); } catch (e) { OV = {}; }
    var DOW = ["일", "월", "화", "수", "목", "금", "토"];
    var pad = function (n) { return (n < 10 ? "0" : "") + n; };
    var hm = function (x) { return pad(Math.floor(x / 60)) + ":" + pad(x % 60); };
    var spansOf = function (dt) {
      var k = dt.getFullYear() + "-" + pad(dt.getMonth() + 1) + "-" + pad(dt.getDate());
      return OV[k] !== undefined ? OV[k] : (SCHEDULE[dt.getDay()] || []);
    };
    var spans = spansOf(now);
    var open = spans.some(function (s) { return m >= s[0] && m < s[1]; });
    var nextOpen = function () { // 지금 이후 가장 가까운 진료 시작 (오늘 남은 시간 포함, 최대 14일)
      for (var i = 0; i < 15; i++) {
        var dt = new Date(now.getFullYear(), now.getMonth(), now.getDate() + i);
        var sp = spansOf(dt);
        for (var j = 0; j < sp.length; j++) {
          if (i > 0 || sp[j][0] > m) {
            var when = i === 0 ? "" : i === 1 ? "내일(" + DOW[dt.getDay()] + ") " : (dt.getMonth() + 1) + "." + dt.getDate() + "(" + DOW[dt.getDay()] + ") ";
            return when + hm(sp[j][0]);
          }
        }
      }
      return "";
    };
    if (el) {
      var st = "off", nx = nextOpen(), txt;
      if (!spans.length) txt = "오늘 휴진";
      else if (open) {
        st = "on";
        txt = "지금 진료 중";
      }
      else if (m < spans[0][0]) { st = "wait"; txt = "오늘 진료 예정 · " + hm(spans[0][0]) + " 시작"; nx = ""; }
      else if (m >= spans[spans.length - 1][1]) txt = "오늘 진료 종료";
      else { st = "wait"; txt = "점심시간 · " + nx + " 재개"; nx = ""; }
      if (nx && st === "off") txt += " · " + nx + " 진료 시작";
      el.textContent = txt;
      el.setAttribute("data-state", st);
    }
    document.querySelectorAll("table.hours tbody").forEach(function (tb) {
      var tr = tb.children[LABEL[d]];
      if (tr) tr.classList.add("today");
    });
  } catch (e) { /* 지원하지 않는 브라우저에서는 생략 */ }


  // 홈: 스크롤하면 헤더를 아이보리 바탕으로
  var hdr = document.querySelector(".site-header");
  if (hdr && document.body.classList.contains("home")) {
    var onS = function () { hdr.classList.toggle("scrolled", window.scrollY > 40); };
    window.addEventListener("scroll", onS, { passive: true }); onS();
  }


  // 배경 동영상: 동작 줄이기 설정이면 멈춤, 일시정지 버튼
  var hv = document.getElementById("heroVideo"), vt = document.getElementById("vidToggle");
  if (hv) {
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) { hv.removeAttribute("autoplay"); try { hv.pause(); } catch (e) {} if (vt) vt.textContent = "재생"; }
    if (vt) vt.addEventListener("click", function () {
      if (hv.paused) { hv.play(); vt.textContent = "일시정지"; vt.setAttribute("aria-label", "배경 영상 일시정지"); }
      else { hv.pause(); vt.textContent = "재생"; vt.setAttribute("aria-label", "배경 영상 재생"); }
    });
  }

  // 공지사항: 지난 공지는 접고, 가장 가까운 일정을 위에 강조 (한국 시간 기준)
  var nl = document.getElementById("noticeList");
  if (nl) {
    try {
      var kst = new Date(new Date().toLocaleString("en-US", { timeZone: "Asia/Seoul" }));
      var ymd = kst.getFullYear() + "-" + ("0" + (kst.getMonth() + 1)).slice(-2) + "-" + ("0" + kst.getDate()).slice(-2);
      var all = Array.prototype.slice.call(nl.querySelectorAll(".notice-item"));
      var past = all.filter(function (el) { return el.getAttribute("data-last") < ymd; });
      var next = all.filter(function (el) { return el.getAttribute("data-last") >= ymd; });
      var pl = document.getElementById("noticePastList"), pw = document.getElementById("noticePast");
      if (past.length && pl && pw) {
        past.reverse().forEach(function (el) { el.removeAttribute("open"); pl.appendChild(el); });
        pw.hidden = false;
      }
      var box = document.getElementById("noticeNext");
      if (next.length && box) {
        var f = next[0];
        document.getElementById("nnTitle").textContent = f.querySelector(".ni-title").textContent;
        document.getElementById("nnDate").textContent = f.querySelector(".ni-date").textContent;
        box.hidden = false;
        next.forEach(function (el, i) { if (i) el.removeAttribute("open"); });
      }
    } catch (e) { /* 날짜 계산이 안 되면 목록을 그대로 보여 줌 */ }
  }

  // 원장 칼럼 분야 탭
  var tabs = document.querySelectorAll(".col-tabs .ct");
  if (tabs.length) {
    tabs.forEach(function (t) {
      t.addEventListener("click", function () {
        var c = t.getAttribute("data-cat");
        tabs.forEach(function (x) { x.classList.toggle("on", x === t); x.setAttribute("aria-selected", x === t ? "true" : "false"); });
        document.querySelectorAll("#colList .col-card").forEach(function (it) {
          it.style.display = (c === "all" || it.getAttribute("data-cat") === c) ? "" : "none";
        });
      });
    });
    var want = location.hash.slice(1);
    tabs.forEach(function (t) { if (want && t.getAttribute("data-cat") === want) t.click(); });
  }

  // 첫 화면 슬라이드: 6.5초마다 자동 전환, 일시정지 버튼으로 멈춤
  var hs = document.getElementById("heroSlides");
  if (hs) {
    var bgs = document.querySelectorAll(".hs-bgs .hs-bg"), cps = hs.querySelectorAll(".hs-copy"),
        dots = hs.querySelectorAll(".hs-dot"), ctrl = hs.querySelector(".hs-ctrl"), pb = hs.querySelector(".hs-pause");
    var cur = 0, timer = null, DUR = 6500, user = false, hover = false;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    function show(n) {
      cur = (n + cps.length) % cps.length;
      [bgs, cps, dots].forEach(function (list) { list.forEach(function (el, i) { el.classList.toggle("on", i === cur); }); });
      cps.forEach(function (el, i) { el.setAttribute("aria-hidden", i === cur ? "false" : "true"); });
      bgs.forEach(function (el, i) { var v = el.querySelector("video"); if (v) { if (i === cur) { try { v.play(); } catch (e) {} } else { v.pause(); } } });
      restart();
    }
    function restart() {
      clearTimeout(timer);
      if (user || hover || reduce) return;
      timer = setTimeout(function () { show(cur + 1); }, DUR);
    }
    function setPaused(p) { user = p; ctrl.classList.toggle("paused", p || reduce); pb.textContent = p ? "재생" : "일시정지"; pb.setAttribute("aria-label", p ? "자동 넘김 재생" : "자동 넘김 멈춤"); restart(); }
    hs.querySelector(".hs-prev").addEventListener("click", function () { show(cur - 1); });
    hs.querySelector(".hs-next").addEventListener("click", function () { show(cur + 1); });
    dots.forEach(function (d, i) { d.addEventListener("click", function () { show(i); }); });
    pb.addEventListener("click", function () { setPaused(!user); });
    if (reduce) { ctrl.classList.add("paused"); pb.textContent = "재생"; }
    restart();
  }

  // 맨 위로
  var top = document.getElementById("toTop");
  if (top) {
    window.addEventListener("scroll", function () { top.classList.toggle("show", window.scrollY > 500); }, { passive: true });
    top.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: "smooth" }); });
  }

  // 스크롤 등장 효과
  var items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { threshold: .1 });
    items.forEach(function (el) { io.observe(el); });
  } else { items.forEach(function (el) { el.classList.add("in"); }); }
})();

/* 칼럼 이미지 크게 보기: 누르면 큰 파일을 불러와 화면 가득 보여 준다. 배경·X·Esc로 닫는다. JS가 없으면 링크로 큰 이미지가 열린다. */
(function () {
  var links = document.querySelectorAll(".col-zoom");
  if (!links.length) return;
  var lb = document.createElement("div");
  lb.className = "lb"; lb.setAttribute("role", "dialog"); lb.setAttribute("aria-modal", "true");
  lb.innerHTML = '<button type="button" aria-label="닫기">×</button><img alt="">';
  document.body.appendChild(lb);
  var img = lb.querySelector("img"), prev = null;
  function open(a) { prev = document.activeElement; img.src = a.getAttribute("data-zoom"); img.alt = a.querySelector("img").alt; lb.classList.add("on"); document.documentElement.style.overflow = "hidden"; lb.querySelector("button").focus(); }
  function close() { lb.classList.remove("on"); img.removeAttribute("src"); document.documentElement.style.overflow = ""; if (prev) prev.focus(); }
  links.forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault(); open(a); }); });
  lb.addEventListener("click", close);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && lb.classList.contains("on")) close(); });
})();

/* 홈 첫 화면 팝업: 오늘 하루 보지 않기(한국 날짜 기준, 브라우저에 저장). 저장이 막혀 있으면 그냥 매번 보여 준다. */
(function () {
  var pop = document.getElementById("homePopup");
  if (!pop) return;
  if (location.hash && location.hash.length > 1) return; // 메뉴 등으로 홈의 특정 구간(#products 등)에 바로 들어온 경우에는 띄우지 않는다
  var KEY = "gpb_popup_hide";
  var today;
  try { today = new Date(new Date().toLocaleString("en-US", { timeZone: "Asia/Seoul" })); today = today.getFullYear() + "-" + (today.getMonth() + 1) + "-" + today.getDate(); } catch (e) { today = ""; }
  try { if (today && localStorage.getItem(KEY) === today) return; } catch (e) {}
  var prev = null;
  function open() {
    prev = document.activeElement;
    pop.hidden = false;
    document.documentElement.style.overflow = "hidden";
    var p = pop.querySelector(".pu-panel"); if (p) p.focus({ preventScroll: true }); // 버튼이 아니라 팝업 자체에 포커스(굵은 테두리 안 보임)
  }
  function close() {
    pop.hidden = true;
    document.documentElement.style.overflow = "";
    if (prev && prev.focus) { try { prev.focus(); } catch (e) {} }
  }
  pop.querySelector(".pu-close").addEventListener("click", close);
  pop.querySelector(".pu-today").addEventListener("click", function () {
    try { if (today) localStorage.setItem(KEY, today); } catch (e) {}
    close();
  });
  pop.addEventListener("click", function (e) { if (e.target === pop) close(); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !pop.hidden) close();
    if (e.key === "Tab" && !pop.hidden) { // 팝업 안에서만 포커스 이동
      var f = pop.querySelectorAll("a,button"); if (!f.length) return;
      var first = f[0], last = f[f.length - 1], pn = pop.querySelector(".pu-panel");
      if (e.shiftKey && (document.activeElement === first || document.activeElement === pn)) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
  var img = pop.querySelector("img");
  var go = open; // 이미지가 준비되면 바로 표시
  if (img && !img.complete) { img.addEventListener("load", go); img.addEventListener("error", go); } else { go(); }
})();
