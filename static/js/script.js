document.addEventListener("DOMContentLoaded", () => {
    const text = "Building Smart Solutions for Tomorrow | AI Enthusiast | Data Science Explorer";
    let index = 0;
    const speed = 100;
    const target = document.getElementById("typewriter");

    function typeWriter() {
        if (index < text.length) {
            target.innerHTML += text.charAt(index);
            index++;
            setTimeout(typeWriter, speed);
        }
    }
    if(target) {
        typeWriter();
    }
});
