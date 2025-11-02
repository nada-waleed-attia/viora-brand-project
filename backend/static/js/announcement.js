(function(){
  const BAR_HEIGHT = 64;
  const MESSAGES = [
    "عروض عطور VIP — خصومات حتى 40% اليوم فقط!",
    "برفانات رجالي ونسائي أصلية — شحن سريع لجميع المحافظات",
    "اختيارات الأسبوع: روائح صيفية ومنعشة بأسعار مميزة",
    "خصومات قوية — تسوق الآن من صفحة العروض"
  ];
  const IMAGES = [
    { src: '/static/images/fresh 1.webp', alt: 'Fresh Vibe Perfume 1' },
    { src: '/static/images/summer 2.jpg', alt: 'Summer Vibe Perfume' },
    { src: '/static/images/618ycZz2XFL._UF1000,1000_QL80_.jpg', alt: 'Perfume Bottle' },
    { src: '/static/images/VERSACE-EROS-EDT-FOR-MEN-668x1024.png', alt: 'Versace Eros Men' },
    { src: '/static/images/winter 2.png', alt: 'Winter Vibe Perfume' }
  ];

  function injectStyles(){
    if (document.getElementById('announcement-bar-styles')) return;
    const style = document.createElement('style');
    style.id = 'announcement-bar-styles';
    style.textContent = `
      .announcement-bar {
        position: fixed;
        top: 0; left: 0; right: 0;
        /* Support iOS safe area so the bar isn't hidden under the notch */
        padding-top: env(safe-area-inset-top, 0px);
        height: calc(${BAR_HEIGHT}px + env(safe-area-inset-top, 0px));
        background: #1e2326;
        color: #f1cd89;
        z-index: 2000;
        display: flex;
        align-items: center;
        overflow: hidden;
      }
      .announcement-inner { position: relative; width: 100%; overflow: hidden; }
      .announcement-track {
        display: inline-block;
        white-space: nowrap;
        will-change: transform;
        animation: ann-marquee var(--ann-duration, 35s) linear infinite;
      }
      .ann-seq{display:inline-block;white-space:nowrap;}
      .announcement-msg {
        display: inline-block;
        margin-inline: 40px;
        font-weight: 700;
        font-size: 15px;
      }
      .announcement-img {
        display: inline-block;
        margin-inline: 20px;
        vertical-align: middle;
      }
      .announcement-img img {
        height: 40px;
        width: auto;
        border-radius: 6px;
        box-shadow: 0 1px 3px rgba(0,0,0,.25);
        display: block;
      }
      .announcement-close {
        position: absolute;
        right: 8px;
        top: 50%;
        transform: translateY(-50%);
        background: transparent;
        border: 0;
        color: #f1cd89;
        cursor: pointer;
        font-size: 16px;
      }
      @keyframes ann-marquee {
        0% { transform: translate3d(0,0,0); }
        100% { transform: translate3d(-50%,0,0); }
      }
      .has-ann-bar .navbar.fixed-top { top: calc(${BAR_HEIGHT}px + env(safe-area-inset-top, 0px)) !important; }
      @media(max-width:576px){
        .announcement-msg{font-size:14px;margin-inline:24px}
        .announcement-track{animation-duration: 45s}
      }
    `;
    document.head.appendChild(style);
  }

  function createBar(){
    if (document.querySelector('.announcement-bar')) return null;
    const bar = document.createElement('div');
    bar.className = 'announcement-bar';

    const inner = document.createElement('div');
    inner.className = 'announcement-inner';

    const track = document.createElement('div');
    track.className = 'announcement-track';

    const closeBtn = document.createElement('button');
    closeBtn.className = 'announcement-close';
    closeBtn.setAttribute('aria-label','إغلاق شريط الإعلان');
    closeBtn.innerHTML = '&times;';
    closeBtn.addEventListener('click', () => {
      bar.remove();
      restoreBodyOffset();
    });

    inner.appendChild(track);
    bar.appendChild(inner);
    bar.appendChild(closeBtn);
    return bar;
  }

  function offsetBody(){
    const current = parseInt(getComputedStyle(document.body).paddingTop || '0', 10);
    document.body.style.paddingTop = (current + BAR_HEIGHT) + 'px';
    document.body.classList.add('has-ann-bar');
  }

  function restoreBodyOffset(){
    const current = parseInt(getComputedStyle(document.body).paddingTop || '0', 10);
    const next = Math.max(0, current - BAR_HEIGHT);
    document.body.style.paddingTop = next + 'px';
    document.body.classList.remove('has-ann-bar');
  }

  function init(){
    const allowPages = ['viora.html','viora','index.html',''];
    let current = (location.pathname.split('/').pop() || '').toLowerCase();
    // strip query/hash if present
    if (current.includes('?')) current = current.split('?')[0];
    if (current.includes('#')) current = current.split('#')[0];
    // handle trailing slash (e.g., '/viora/' -> '') by peeking previous segment
    if (!current) {
      const parts = location.pathname.split('/').filter(Boolean);
      current = (parts[parts.length - 1] || '').toLowerCase();
    }
    if (!allowPages.includes(current)) return;
    injectStyles();
    const bar = createBar();
    if (!bar) return;
    document.body.prepend(bar);
    offsetBody();

    // Ensure all navbars are fixed-top across pages
    const nav = document.querySelector('nav.navbar');
    if (nav && !nav.classList.contains('fixed-top')) {
      nav.classList.add('fixed-top');
    }

    const track = bar.querySelector('.announcement-track');
    if (track) track.style.animationPlayState = 'paused';
    // Make the entire bar clickable to navigate to offers page on all pages
    bar.style.cursor = 'pointer';
    bar.addEventListener('click', (e) => {
      if (e.target.closest('.announcement-close')) return;
      window.location.href = 'offers.html';
    });

    preloadImages(IMAGES.map(i => i.src)).finally(() => {
      const proceed = () => {
        // wait one frame to ensure layout settles
        requestAnimationFrame(() => {
          buildLoopContent(track);
          if (track) track.style.animationPlayState = 'running';
        });
      };
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(proceed).catch(proceed);
      } else {
        proceed();
      }
    });

    window.addEventListener('load', () => buildLoopContent(track));
    window.addEventListener('resize', () => buildLoopContent(track));
  }

  function buildLoopContent(track){
    if (!track) return;
    track.innerHTML = '';

    // بناء تسلسل أساسي داخل ann-seq
    const seq = document.createElement('span');
    seq.className = 'ann-seq';
    const maxLen = Math.max(MESSAGES.length, IMAGES.length);
    for (let i = 0; i < maxLen; i++){
      if (i < MESSAGES.length){
        const span = document.createElement('span');
        span.className = 'announcement-msg';
        span.textContent = MESSAGES[i];
        seq.appendChild(span);
      }
      if (i < IMAGES.length){
        const wrap = document.createElement('span');
        wrap.className = 'announcement-img';
        const img = document.createElement('img');
        img.src = IMAGES[i].src;
        img.alt = IMAGES[i].alt;
        img.loading = 'lazy';
        wrap.appendChild(img);
        seq.appendChild(wrap);
      }
    }

    // تأكد أن التسلسل يغطي عرض الشاشة على الأقل
    track.appendChild(seq.cloneNode(true));
    document.body.offsetHeight;
    while (track.scrollWidth < window.innerWidth) {
      track.appendChild(seq.cloneNode(true));
      document.body.offsetHeight;
    }

    // الآن أنشئ نصفين متطابقين بالضبط
    const firstHalfHTML = track.innerHTML;
    track.innerHTML = firstHalfHTML + firstHalfHTML;

    // إزالة هوامش البداية/النهاية لمنع الفجوة
    const kids = track.querySelectorAll('.announcement-msg, .announcement-img');
    if (kids.length){
      kids[0].style.marginInlineStart = '0px';
      kids[kids.length-1].style.marginInlineEnd = '0px';
    }

    // حساب المدة حسب عرض نصف المسار لضمان سرعة ثابتة
    const totalWidth = track.scrollWidth;
    const halfWidth = Math.max(1, Math.round(totalWidth / 2));
    const seconds = Math.max(25, Math.round((halfWidth / Math.max(320, window.innerWidth)) * 18));
    track.style.setProperty('--ann-duration', seconds + 's');
  }

  function preloadImages(urls){
    return Promise.all(urls.map(src => new Promise(resolve => {
      const img = new Image();
      img.onload = img.onerror = () => resolve();
      img.src = src;
    })));
  }

  if (document.readyState === 'loading'){
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
