let currentIndex = 0;
let sliderWidth = document.querySelector('.slider').clientWidth;
const totalImages = document.querySelectorAll('.imagen').length;
const imagenes = document.querySelector('.imagenes');
let autoSlideInterval;
let isSliding = false; // Variable para controlar el deslizamiento

// Función que mueve el slider a la imagen correspondiente
function moveSlider() {
    isSliding = true; // Desactivar los botones durante la animación
    imagenes.style.transition = "transform 0.5s ease"; // Agrega la transición de deslizamiento
    imagenes.style.transform = `translateX(-${currentIndex * sliderWidth}px)`;
    
    // Reactiva los botones después de que termine la animación
    setTimeout(() => {
        isSliding = false;
    }, 500); // Duración de la animación
}

// Función para moverse a la imagen anterior
function prevSlide() {
    if (isSliding) return; // Si se está deslizando, no permitir más clics
    currentIndex = (currentIndex - 1 + totalImages) % totalImages;
    moveSlider();
    resetAutoSlide(); // Reinicia el intervalo cuando el usuario hace clic
}

// Función para moverse a la siguiente imagen
function nextSlide() {
    if (isSliding) return; // Si se está deslizando, no permitir más clics
    currentIndex = (currentIndex + 1) % totalImages;
    moveSlider();
    resetAutoSlide(); // Reinicia el intervalo cuando el usuario hace clic
}

// Función para iniciar el deslizamiento automático
function startAutoSlide() {
    autoSlideInterval = setInterval(() => {
        nextSlide();
    }, 5000); // Cambia cada 5 segundos
}

// Función para reiniciar el deslizamiento automático
function resetAutoSlide() {
    clearInterval(autoSlideInterval); // Detiene el intervalo anterior
    startAutoSlide(); // Inicia un nuevo intervalo
}

// Escuchar el evento resize para actualizar el ancho del slider
window.addEventListener('resize', () => {
    sliderWidth = document.querySelector('.slider').clientWidth; // Recalcular el ancho del slider
    moveSlider(); // Recalcular la posición del slider en base al nuevo tamaño
});

// Iniciar el deslizamiento automático cuando cargue la página
startAutoSlide();
