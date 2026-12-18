document.querySelectorAll('.faq-item').forEach((item) => {
    const toggle = item.querySelector('.faq-toggle');
    const answer = item.querySelector('.faq-answer');
    const icon = item.querySelector('.faq-icon');
    toggle.addEventListener('click', () => {
        const open = toggle.getAttribute('aria-expanded') === 'true';
        toggle.setAttribute('aria-expanded', String(!open));
        answer.style.maxHeight = open ? '0' : answer.scrollHeight + 'px';
        answer.classList.toggle('mt-4', !open);
        if (icon) icon.style.transform = open ? '' : 'rotate(180deg)';
    });
});
