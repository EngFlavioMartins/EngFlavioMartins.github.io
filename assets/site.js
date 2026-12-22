(() => {
  const gallery = document.querySelector('.gallery');
  if (!gallery) return;
  const studies = [...gallery.querySelectorAll('.study')];
  const links = [...gallery.querySelectorAll('nav a')];
  const select = gallery.querySelector('select');
  const status = gallery.querySelector('[role=status]');
  const dialog = document.createElement('dialog');
  document.body.append(dialog);
  let current;
  let closePlayer;
  dialog.addEventListener('cancel', event => {
    event.preventDefault();
    closePlayer();
  });

  function fromHash() {
    const target = document.getElementById(location.hash.slice(1));
    return target?.closest('.study');
  }

  function show(next, save = false) {
    if (current && current !== next) current.querySelector('video')?.pause();
    current = next;
    const video = next.querySelector('video');
    if (!video.poster) video.poster = video.dataset.poster;
    studies.forEach((study, i) => {
      study.hidden = study !== next;
      if (study === next) links[i].setAttribute('aria-current', 'true');
      else links[i].removeAttribute('aria-current');
    });
    select.value = next.id;
    status.textContent = next.querySelector('h3').textContent;
    if (save && location.hash !== '#' + next.id) history.pushState({}, '', '#' + next.id);
    if (save && gallery.getBoundingClientRect().top < 0) gallery.scrollIntoView();
  }

  links.forEach((link, i) => link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    show(studies[i], true);
  }));
  select.addEventListener('change', () => show(studies[select.selectedIndex], true));
  window.addEventListener('hashchange', () => {
    if (dialog.open) closePlayer();
    if (fromHash() || !location.hash) show(fromHash() || studies[0]);
  });
  const timestamp = n => Math.floor(n / 60) + ':' + String(Math.floor(n % 60)).padStart(2, '0');

  studies.forEach((study, i) => {
    const player = study.querySelector('.player');
    const video = player.querySelector('video');
    const play = player.querySelector('.play');
    const zoom = player.querySelector('.zoom');
    const range = player.querySelector('input');
    const output = player.querySelector('output');
    const error = player.querySelector('.error');
    study.querySelectorAll('[data-step]').forEach(button => {
      button.addEventListener('click', () => {
        const step = button.dataset.step;
        const next = studies[(i + Number(step) + studies.length) % studies.length];
        show(next, true);
        next.querySelector('[data-step="' + step + '"]').focus({preventScroll: true});
      });
    });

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
        if (current !== study) video.pause();
        parent.prepend(player);
        zoom.textContent = 'Enlarge';
        zoom.setAttribute('aria-expanded', 'false');
        zoom.focus({preventScroll: true});
        if (playing && current === study) start();
      };
    });
    if (!dialog.showModal) zoom.hidden = true;
    video.controls = false;
    player.querySelector('.controls').hidden = false;
    study.querySelector('.pager').hidden = false;
  });
  select.hidden = false;
  gallery.classList.add('ready');
  show(fromHash() || studies[0]);
  if (fromHash()) window.addEventListener('load', () => gallery.scrollIntoView(), {once: true});
})();
