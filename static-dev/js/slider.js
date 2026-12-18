const AUTO_SLIDE_MS = 3000;
const SLIDE_MS = 500;

function setupLoopSlider(trackId) {
    const track = document.getElementById(trackId);
    if (!track || !track.children.length) return;
    const items = Array.from(track.children);
    items.forEach((item) => track.appendChild(item.cloneNode(true)));

    const step = () => items[0].offsetWidth + (parseFloat(getComputedStyle(track).columnGap) || 0);
    let index = 0;
    let paused = false;

    const slide = () => {
        if (paused || document.hidden) return;
        index++;
        track.style.transition = `transform ${SLIDE_MS}ms ease-in-out`;
        track.style.transform = `translateX(-${index * step()}px)`;
        if (index === items.length) {
            setTimeout(() => {
                track.style.transition = 'none';
                index = 0;
                track.style.transform = 'translateX(0px)';
            }, SLIDE_MS);
        }
    };

    track.addEventListener('mouseenter', () => { paused = true; });
    track.addEventListener('mouseleave', () => { paused = false; });
    track.addEventListener('touchstart', () => { paused = true; }, { passive: true });
    track.addEventListener('touchend', () => { setTimeout(() => { paused = false; }, 1500); }, { passive: true });
    window.addEventListener('resize', () => {
        track.style.transition = 'none';
        track.style.transform = `translateX(-${index * step()}px)`;
    });
    setInterval(slide, AUTO_SLIDE_MS);
}

['slider-track', 'certificates-scroll-track', 'testimonial-track'].forEach(setupLoopSlider);
