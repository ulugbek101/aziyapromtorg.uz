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

// On icon click
document.getElementById("slider-next").addEventListener("click", () => {
	clearInterval(sliderInterval); // optional: pause auto
	slideNext();
	sliderInterval = setInterval(slideNext, 3000); // restart
});
