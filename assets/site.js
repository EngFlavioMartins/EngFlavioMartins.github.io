(() => {
  const gallery = document.querySelector('.gallery');
  if (!gallery) return;
  const studies = [...gallery.querySelectorAll('.study')];
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches || navigator.connection?.saveData;
  const dialog = document.createElement('dialog');
  document.body.append(dialog);
  let closePlayer;
  dialog.addEventListener('cancel', event => {
    event.preventDefault();
    closePlayer();
  });

  window.addEventListener('hashchange', () => {
    if (dialog.open) closePlayer();
  });

  // Load each poster shortly before its post scrolls into view.
  const posters = new IntersectionObserver(entries => entries.forEach(({isIntersecting, target}) => {
    if (!isIntersecting) return;
    target.poster = target.dataset.poster;
    posters.unobserve(target);
  }), {rootMargin: '150% 0px'});
  // Play each figure once when most of it is visible. Pause it when it leaves the screen.
  const played = new WeakSet();
  const visible = new IntersectionObserver(entries => entries.forEach(({intersectionRatio, target}) => {
    if (dialog.contains(target)) return;
    if (intersectionRatio >= .7 && !calm && !played.has(target)) {
      played.add(target);
      target.play().catch(() => played.delete(target));
    } else if (intersectionRatio < .1 && !target.paused) target.pause();
  }), {threshold: [0, .1, .7]});

  const timestamp = n => Math.floor(n / 60) + ':' + String(Math.floor(n % 60)).padStart(2, '0');

  studies.forEach(study => {
    const player = study.querySelector('.player');
    const video = player.querySelector('video');
    const play = player.querySelector('.play');
    const zoom = player.querySelector('.zoom');
    const range = player.querySelector('input');
    const output = player.querySelector('output');
    const error = player.querySelector('.error');
    function playbackError() {
      error.hidden = false;
      play.textContent = 'Retry';
    }
    function start() {
      error.hidden = true;
      video.play().catch(err => {
        if (err.name !== 'AbortError') playbackError();
      });
    }
    function refresh() {
      const t = video.currentTime;
      const duration = video.duration;
      if (Number.isFinite(duration) && duration > 0) {
        range.value = t / duration * 100;
        range.setAttribute('aria-valuetext', timestamp(t) + ' of ' + timestamp(duration));
      }
      output.textContent = timestamp(t);
      play.textContent = video.ended ? 'Replay' : video.paused ? 'Play' : 'Pause';
    }
    ['loadedmetadata', 'timeupdate', 'pause', 'playing', 'ended'].forEach(type =>
      video.addEventListener(type, refresh));
    video.addEventListener('error', playbackError);
    video.querySelector('source:last-of-type').addEventListener('error', playbackError);
    play.addEventListener('click', () => {
      if (!error.hidden) video.load();
      if (video.paused) start();
      else video.pause();
    });
    video.addEventListener('click', () => play.click());
    range.addEventListener('input', () => {
      const fraction = range.value / 100;
      if (video.readyState) video.currentTime = video.duration * fraction;
      else {
        video.addEventListener('loadedmetadata', () => {
          video.currentTime = video.duration * fraction;
        }, {once: true});
        video.load();
      }
    });
    zoom.addEventListener('click', () => {
      if (dialog.open) return closePlayer();
      const parent = player.parentNode;
      const resume = !video.paused;
      dialog.setAttribute('aria-label', study.querySelector('h3').textContent);
      dialog.className = study.classList[1];
      dialog.append(player);
      zoom.textContent = 'Close';
      zoom.setAttribute('aria-expanded', 'true');
      dialog.showModal();
      const frame = player.querySelector('.frame');
      frame.scrollLeft = (frame.scrollWidth - frame.clientWidth) / 2;
      zoom.focus();
      if (resume) start();
      closePlayer = () => {
        dialog.close();
        const playing = !video.paused;
        parent.prepend(player);
        zoom.textContent = 'Enlarge';
        zoom.setAttribute('aria-expanded', 'false');
        zoom.focus({preventScroll: true});
        if (playing) start();
      };
    });
    if (!dialog.showModal) zoom.hidden = true;
    video.controls = false;
    player.querySelector('.controls').hidden = false;
    posters.observe(video);
    visible.observe(video);
  });
})();
