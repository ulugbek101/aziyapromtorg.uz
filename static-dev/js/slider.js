// Popular products slider
const track = document.getElementById("slider-track");
const items = Array.from(track.children);
const itemWidth = items[0].offsetWidth + 20; // 20 = estimated gap (adjust if needed)

// Clone all original items to loop infinitely
items.forEach(item => {
    const clone = item.cloneNode(true);
    track.appendChild(clone);
});

let currentIndex = 0;

function slideNext() {
    currentIndex++;
    track.style.transform = `translateX(-${currentIndex * itemWidth}px)`;

    // Reset when end is reached (after first loop)
    if (currentIndex === items.length) {
        setTimeout(() => {
            track.style.transition = "none";
            currentIndex = 0;
            track.style.transform = `translateX(0px)`;
            // Re-enable transition
            setTimeout(() => {
                track.style.transition = "all 0.5s ease-in-out";
            }, 50);
        }, 500); // Match transition duration
    }
}

// Auto slide every 3 seconds
let sliderInterval = setInterval(slideNext, 3000);


// Certificates slider
const certTrack = document.getElementById("certificates-scroll-track");
const certItems = Array.from(certTrack.children);
const certItemWidth = certItems[0].offsetWidth + 20;

certItems.forEach(item => {
    const clone = item.cloneNode(true);
    certTrack.appendChild(clone);
});

let certIndex = 0;

function slideCertNext() {
    certIndex++;
    certTrack.style.transform = `translateX(-${certIndex * certItemWidth}px)`;

    if (certIndex === certItems.length) {
        setTimeout(() => {
            certTrack.style.transition = "none";
            certIndex = 0;
            certTrack.style.transform = `translateX(0px)`;
            setTimeout(() => {
                certTrack.style.transition = "all 0.5s ease-in-out";
            }, 50);
        }, 500);
    }
}

let certInterval = setInterval(slideCertNext, 3000);


// Reviews
const testimonialTrack = document.getElementById("testimonial-track");
const testimonialItems = Array.from(testimonialTrack.children);
const testimonialItemWidth = testimonialItems[0].offsetWidth + 20; // Adjust if needed

// Clone for infinite loop
testimonialItems.forEach(item => {
    const clone = item.cloneNode(true);
    testimonialTrack.appendChild(clone);
});

let testimonialIndex = 0;

function slideTestimonialNext() {
    testimonialIndex++;
    testimonialTrack.style.transform = `translateX(-${testimonialIndex * testimonialItemWidth}px)`;

    if (testimonialIndex === testimonialItems.length) {
        setTimeout(() => {
            testimonialTrack.style.transition = "none";
            testimonialIndex = 0;
            testimonialTrack.style.transform = `translateX(0px)`;
            setTimeout(() => {
                testimonialTrack.style.transition = "all 0.5s ease-in-out";
            }, 50);
        }, 500);
    }
}

let testimonialInterval = setInterval(slideTestimonialNext, 3000);
