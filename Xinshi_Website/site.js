(() => {
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const header = document.querySelector('.site-header');
  const navToggle = document.getElementById('navToggle');
  const navLinks = document.getElementById('navLinks');

  const setMenuState = (isOpen) => {
    if (!navToggle || !navLinks) return;
    navLinks.classList.toggle('open', isOpen);
    navToggle.classList.toggle('is-open', isOpen);
    navToggle.setAttribute('aria-expanded', String(isOpen));
    navToggle.setAttribute('aria-label', isOpen ? '关闭菜单' : '打开菜单');
    document.body.classList.toggle('nav-open', isOpen);
  };

  navToggle?.addEventListener('click', () => {
    setMenuState(navToggle.getAttribute('aria-expanded') !== 'true');
  });

  navLinks?.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => setMenuState(false));
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      setMenuState(false);
      navToggle?.focus();
    }
  });

  const hero = document.querySelector('.hero-video');
  if (header && hero && 'IntersectionObserver' in window) {
    const headerObserver = new IntersectionObserver(([entry]) => {
      header.classList.toggle('is-scrolled', entry.intersectionRatio < 0.94);
    }, { threshold: [0.94] });
    headerObserver.observe(hero);
  }

  const revealItems = document.querySelectorAll('.reveal');
  if (reduceMotion || !('IntersectionObserver' in window)) {
    revealItems.forEach((item) => item.classList.add('is-visible'));
  } else {
    const revealObserver = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-visible');
        revealObserver.unobserve(entry.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -48px 0px' });

    revealItems.forEach((item) => revealObserver.observe(item));
  }

  const lazyVideos = document.querySelectorAll('video[data-lazy-video]');
  const constrainedPlayback = navigator.connection?.saveData || window.matchMedia('(max-width: 640px)').matches;
  if (reduceMotion || constrainedPlayback) {
    lazyVideos.forEach((video) => video.pause());
    return;
  }

  const loadVideo = (video) => {
    if (video.dataset.loaded === 'true') return;
    video.querySelectorAll('source[data-src]').forEach((source) => {
      source.src = source.dataset.src;
    });
    video.dataset.loaded = 'true';
    video.load();
    if (video.autoplay) video.play().catch(() => {});
  };

  const scheduleVideoLoad = () => {
    const run = () => lazyVideos.forEach(loadVideo);
    if ('requestIdleCallback' in window) {
      window.requestIdleCallback(run, { timeout: 1800 });
    } else {
      window.setTimeout(run, 500);
    }
  };

  if (document.readyState === 'complete') {
    scheduleVideoLoad();
  } else {
    window.addEventListener('load', scheduleVideoLoad, { once: true });
  }

  document.addEventListener('visibilitychange', () => {
    lazyVideos.forEach((video) => {
      if (document.hidden) {
        video.pause();
      } else if (video.autoplay && video.dataset.loaded === 'true') {
        video.play().catch(() => {});
      }
    });
  });
})();
