const faqItems = document.querySelectorAll('#faq-wrapper #faq-item');

faqItems.forEach(item => {
    // Ensure each description is initially closed
    const description = item.querySelector('div:nth-child(3)');
    description.classList.add('w-0', 'opacity-0', 'invisible');

    item.addEventListener('click', () => {
        const isOpen = description.classList.contains('!w-full');

        // Close all other items
        faqItems.forEach(otherItem => {
            const otherDesc = otherItem.querySelector('div:nth-child(3)');
            otherDesc.classList.remove('!w-full', 'opacity-100', 'visible', 'z-50');
            otherDesc.classList.add('w-0', 'opacity-0', 'invisible', 'z-50');
            otherDesc.parentElement.querySelector("span.material-icons").style.rotate = "0deg"
        });

        // Toggle the clicked FAQ item
        if (!isOpen) {
            description.classList.remove('w-0', 'opacity-0', 'invisible');
            description.classList.add('!w-full', 'opacity-100', 'visible');
            description.parentElement.querySelector("span.material-icons").style.rotate = "180deg"
        }
    });
});