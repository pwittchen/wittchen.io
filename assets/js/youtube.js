// Lite YouTube embed with custom minimal controls (see layouts/shortcodes/youtube.html).
// A transparent layer sits over the iframe so YouTube never sees the mouse and keeps
// its own title bar and controls hidden; our controls fade out while playing.
(function () {
  var apiReady = null;
  var icons = {
    play: '<path d="M8 5v14l11-7z"/>',
    pause: '<path d="M7 5h4v14H7zM13 5h4v14h-4z"/>',
    volume: '<path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16 8.5a5 5 0 0 1 0 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    muted: '<path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16 9l5 6M21 9l-5 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    expand: '<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    shrink: '<path d="M9 4v5H4M20 9h-5V4M15 20v-5h5M4 15h5v5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>'
  };
  function svg(name) {
    return '<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true">' + icons[name] + '</svg>';
  }
  function fmt(s) {
    s = Math.max(0, Math.floor(s || 0));
    var h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, sec = s % 60;
    return (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(sec).padStart(2, '0');
  }
  function loadApi() {
    if (!apiReady) apiReady = new Promise(function (resolve) {
      if (window.YT && window.YT.Player) return resolve();
      var prev = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = function () { if (prev) prev(); resolve(); };
      var s = document.createElement('script');
      s.src = 'https://www.youtube.com/iframe_api';
      document.head.appendChild(s);
    });
    return apiReady;
  }

  function start(box) {
    var title = box.querySelector('.yt-play').getAttribute('aria-label');
    var original = box.outerHTML;
    box.classList.add('yt-on', 'yt-loading');
    box.innerHTML =
      '<div class="yt-frame"></div>' +
      '<div class="yt-layer" role="button" tabindex="0" aria-label="Play or pause"></div>' +
      '<div class="yt-bar">' +
        '<button type="button" class="yt-btn yt-toggle" aria-label="Pause">' + svg('pause') + '</button>' +
        '<div class="yt-seek" role="slider" tabindex="0" aria-label="Seek"><div class="yt-buf"></div><div class="yt-prog"></div></div>' +
        '<span class="yt-time">0:00</span>' +
        '<button type="button" class="yt-btn yt-mute" aria-label="Mute">' + svg('volume') + '</button>' +
        '<button type="button" class="yt-btn yt-fs" aria-label="Fullscreen">' + svg('expand') + '</button>' +
      '</div>';

    var $ = function (sel) { return box.querySelector(sel); };
    var player, timer, idle, dur = 0;

    function wake() {
      box.classList.add('yt-active');
      clearTimeout(idle);
      idle = setTimeout(function () { box.classList.remove('yt-active'); }, 2500);
    }
    function sleep() { clearTimeout(idle); box.classList.remove('yt-active'); }
    function tick() {
      if (!player || !player.getCurrentTime) return;
      dur = player.getDuration() || dur;
      var t = player.getCurrentTime();
      $('.yt-prog').style.width = (dur ? t / dur * 100 : 0) + '%';
      $('.yt-buf').style.width = (player.getVideoLoadedFraction() * 100) + '%';
      $('.yt-time').textContent = fmt(t) + ' / ' + fmt(dur);
    }
    function toggle() {
      if (!player || !player.getPlayerState) return;
      var st = player.getPlayerState();
      if (st === YT.PlayerState.PLAYING || st === YT.PlayerState.BUFFERING) player.pauseVideo();
      else player.playVideo();
    }
    function seek(e) {
      if (!dur) return;
      var r = $('.yt-seek').getBoundingClientRect();
      var x = Math.min(Math.max((e.clientX - r.left) / r.width, 0), 1);
      player.seekTo(x * dur, true);
      tick();
    }

    loadApi().then(function () {
      player = new YT.Player($('.yt-frame'), {
        host: 'https://www.youtube-nocookie.com',
        videoId: box.dataset.id,
        playerVars: {
          autoplay: 1, controls: 0, rel: 0, modestbranding: 1, iv_load_policy: 3,
          playsinline: 1, disablekb: 1, fs: 0, cc_load_policy: 0, start: +box.dataset.start || 0
        },
        events: {
          onReady: function (e) {
            var f = e.target.getIframe();
            f.title = title;
            f.setAttribute('allow', 'autoplay; encrypted-media; picture-in-picture');
            e.target.playVideo();
            tick();
          },
          onStateChange: function (e) {
            // Skip YouTube's end screen with suggested videos: restore the thumbnail.
            if (e.data === YT.PlayerState.ENDED) {
              clearInterval(timer);
              clearTimeout(idle);
              e.target.destroy();
              box.outerHTML = original;
              return;
            }
            var playing = e.data === YT.PlayerState.PLAYING;
            if (playing) box.classList.remove('yt-loading');
            box.classList.toggle('yt-paused', !playing && e.data !== YT.PlayerState.BUFFERING);
            var b = $('.yt-toggle');
            b.innerHTML = svg(playing ? 'pause' : 'play');
            b.setAttribute('aria-label', playing ? 'Pause' : 'Play');
            clearInterval(timer);
            if (playing) timer = setInterval(tick, 250);
            tick();
          }
        }
      });
    });

    box.addEventListener('pointermove', wake);
    box.addEventListener('pointerleave', sleep);
    $('.yt-layer').addEventListener('click', function () { toggle(); wake(); });
    $('.yt-layer').addEventListener('dblclick', function () { $('.yt-fs').click(); });
    $('.yt-layer').addEventListener('keydown', function (e) {
      if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); toggle(); }
    });
    $('.yt-toggle').addEventListener('click', toggle);
    $('.yt-seek').addEventListener('pointerdown', function (e) {
      var el = e.currentTarget;
      el.setPointerCapture(e.pointerId);
      seek(e);
      el.onpointermove = seek;
      el.onpointerup = function () { el.onpointermove = el.onpointerup = null; };
    });
    $('.yt-seek').addEventListener('keydown', function (e) {
      if (!player || (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight')) return;
      e.preventDefault();
      player.seekTo(player.getCurrentTime() + (e.key === 'ArrowRight' ? 5 : -5), true);
      tick();
    });
    $('.yt-mute').addEventListener('click', function () {
      if (!player) return;
      var m = player.isMuted();
      if (m) player.unMute(); else player.mute();
      this.innerHTML = svg(m ? 'volume' : 'muted');
      this.setAttribute('aria-label', m ? 'Mute' : 'Unmute');
    });
    $('.yt-fs').addEventListener('click', function () {
      var req = box.requestFullscreen || box.webkitRequestFullscreen;
      var exit = document.exitFullscreen || document.webkitExitFullscreen;
      if (document.fullscreenElement || document.webkitFullscreenElement) exit.call(document);
      else if (req) req.call(box);
    });
    document.addEventListener('fullscreenchange', function () {
      var fs = document.fullscreenElement === box;
      $('.yt-fs').innerHTML = svg(fs ? 'shrink' : 'expand');
    });
    wake();
  }

  document.addEventListener('click', function (e) {
    var btn = e.target.closest('.yt-play');
    if (btn) start(btn.parentNode);
  });
})();
