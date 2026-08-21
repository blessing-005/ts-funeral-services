(()=>{
  'use strict';
  const C=window.TS_CONFIG||{}; const B=C.business||{};
  const q=(s,r=document)=>r?.querySelector(s)||null, qa=(s,r=document)=>r?[...r.querySelectorAll(s)]:[];
  const waMessage=encodeURIComponent('Good day, I would like to enquire about TS Funeral Services.');
  qa('[data-phone-link]').forEach(a=>a.href=`tel:${B.phone||'+27731164143'}`);
  qa('[data-whatsapp-link]').forEach(a=>{a.href=`https://wa.me/${B.whatsapp||'27731164143'}?text=${waMessage}`;a.target='_blank';a.rel='noopener'});
  qa('[data-email-link]').forEach(a=>a.href=`mailto:${B.email||'sanenatheo38@gmail.com'}`);
  qa('[data-directions-link]').forEach(a=>{a.href=`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(B.address||'12 Greenvale Court, Cape Town, South Africa, 7490')}`;a.target='_blank';a.rel='noopener'});
  qa('[data-phone-text]').forEach(x=>x.textContent=B.phoneDisplay||'+27 73 116 4143');
  qa('[data-email-text]').forEach(x=>x.textContent=B.email||'sanenatheo38@gmail.com');
  qa('[data-address-text]').forEach(x=>x.textContent=B.address||'12 Greenvale Court, Cape Town, South Africa, 7490');
  q('#year')&&(q('#year').textContent=new Date().getFullYear());

  const toggle=q('.mobile-toggle'),panel=q('.mobile-panel');
  if(toggle&&panel){toggle.addEventListener('click',()=>{const open=panel.classList.toggle('open');toggle.setAttribute('aria-expanded',String(open));toggle.setAttribute('aria-label',open?'Close menu':'Open menu')});qa('a',panel).forEach(a=>a.addEventListener('click',()=>{panel.classList.remove('open');toggle.setAttribute('aria-expanded','false')}));}

  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const heroSlides=qa('.hero-media-slide');
  if(heroSlides.length>1&&!reduced){let hi=0;setInterval(()=>{heroSlides[hi].classList.remove('active');hi=(hi+1)%heroSlides.length;heroSlides[hi].classList.add('active')},7200)}

  if(!reduced&&'IntersectionObserver' in window){const io=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.12});qa('.reveal').forEach(el=>io.observe(el));}else{qa('.reveal').forEach(el=>el.classList.add('in'));}

  qa('.faq button').forEach(btn=>btn.addEventListener('click',()=>{const open=btn.getAttribute('aria-expanded')==='true';btn.setAttribute('aria-expanded',String(!open));const s=q('[data-faq-symbol]',btn);if(s)s.textContent=open?'+':'−'}));

  const carousel=q('[data-carousel]');
  if(carousel){const track=q('.carousel-track',carousel),slides=qa('.carousel-slide',carousel),dots=qa('[data-carousel-dot]',carousel);let idx=0,timer=null,touchX=null;
    const show=n=>{idx=(n+slides.length)%slides.length;track.style.transform=`translateX(-${idx*100}%)`;slides.forEach((s,i)=>s.setAttribute('aria-hidden',String(i!==idx)));dots.forEach((d,i)=>{d.classList.toggle('active',i===idx);d.setAttribute('aria-selected',String(i===idx))})};
    const stop=()=>{if(timer)clearInterval(timer);timer=null}; const start=()=>{if(!reduced&&!timer)timer=setInterval(()=>show(idx+1),6500)};
    q('.carousel-control.prev',carousel)?.addEventListener('click',()=>{stop();show(idx-1);start()});q('.carousel-control.next',carousel)?.addEventListener('click',()=>{stop();show(idx+1);start()});
    dots.forEach(d=>d.addEventListener('click',()=>{stop();show(Number(d.dataset.carouselDot));start()}));
    carousel.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'){e.preventDefault();show(idx-1)}if(e.key==='ArrowRight'){e.preventDefault();show(idx+1)}});
    carousel.addEventListener('pointerenter',stop);carousel.addEventListener('pointerleave',start);carousel.addEventListener('focusin',stop);carousel.addEventListener('focusout',start);
    carousel.addEventListener('touchstart',e=>{touchX=e.changedTouches[0].clientX;stop()},{passive:true});carousel.addEventListener('touchend',e=>{if(touchX!==null){const dx=e.changedTouches[0].clientX-touchX;if(Math.abs(dx)>45)show(idx+(dx<0?1:-1));touchX=null;start()}},{passive:true});show(0);start();}

  const lightbox=q('#gallery-lightbox'); const cards=qa('[data-gallery-index]');
  const openLightbox=i=>{if(!lightbox)return;const card=cards.find(c=>Number(c.dataset.galleryIndex)===i);if(!card)return;const img=q('img',card);q('img',lightbox).src=img.dataset.full||img.currentSrc||img.src;q('img',lightbox).alt=img.alt;q('[data-lightbox-title]',lightbox).textContent=card.dataset.title||'';q('[data-lightbox-caption]',lightbox).textContent=card.dataset.caption||'';lightbox.classList.add('open');lightbox.setAttribute('aria-hidden','false');q('.lightbox-close',lightbox)?.focus()};
  cards.forEach(c=>c.addEventListener('click',()=>openLightbox(Number(c.dataset.galleryIndex))));
  const close=()=>{if(!lightbox)return;lightbox.classList.remove('open');lightbox.setAttribute('aria-hidden','true')};q('.lightbox-close',lightbox)?.addEventListener('click',close);lightbox?.addEventListener('click',e=>{if(e.target===lightbox)close()});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&lightbox?.classList.contains('open'))close()});
  qa('[data-gallery-filter]').forEach(btn=>btn.addEventListener('click',()=>{const filter=btn.dataset.galleryFilter;qa('[data-gallery-filter]').forEach(b=>b.classList.toggle('active',b===btn));qa('.gallery-card').forEach(card=>{card.hidden=filter!=='All'&&card.dataset.category!==filter})}));
})();
