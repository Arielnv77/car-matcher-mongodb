// =========================
// INICIALIZACIÓN DE EVENTOS
// =========================
document.addEventListener("DOMContentLoaded", () => {
  initializeSearch()
  initializeCards()
  // No hay formularios de adición de coche en esta página, solo validación de búsqueda
  // addFormValidation() 
  initializeNavbarInteractivity()
  smoothScrollToResults()
})

function initializeCards() {
  const cards = document.querySelectorAll(".car-card")
  cards.forEach((card, index) => {
    // Animación de aparición con retraso (cascada)
    card.closest(".col-12").style.animation = `slideIn 0.6s ease-out ${index * 0.08}s backwards`
    // Hover effect is now primarily handled by CSS
  })
}

// =========================
// MARCA → MODELO (ASINCRÓNICO)
// =========================
function initializeSearch() {
  const manufacturerSelect = document.getElementById("manufacturerSelect");
  const modelSelect = document.getElementById("modelSelect");
  const loadingIndicator = document.getElementById("modelLoadingIndicator");

  if (manufacturerSelect && modelSelect) {
    manufacturerSelect.addEventListener("change", async () => {
      const brand = manufacturerSelect.value;

      modelSelect.innerHTML = '<option value="">Cargando...</option>'; // Feedback inmediato
      modelSelect.disabled = true;
      loadingIndicator.style.display = 'block'; // Mostrar indicador

      if (!brand) {
        modelSelect.innerHTML = '<option value="">Selecciona marca primero</option>';
        modelSelect.disabled = true;
        loadingIndicator.style.display = 'none';
        return;
      }

      try {
        const res = await fetch(`/get_models?manufacturer=${brand}`);
        if (!res.ok) throw new Error('Error al cargar modelos');
        const data = await res.json();
  
        modelSelect.disabled = false;
        modelSelect.innerHTML = '<option value="">Todos</option>';
  
        data.models.forEach(m => {
          modelSelect.innerHTML += `<option value="${m}">${m}</option>`;
        });
      } catch (error) {
        console.error("Error fetching models:", error);
        modelSelect.innerHTML = '<option value="">Error de carga</option>';
      } finally {
        loadingIndicator.style.display = 'none'; // Ocultar indicador
      }
    });
  }
}

// =========================
// INTERACTIVIDAD Y ORDENACIÓN
// =========================
function initializeNavbarInteractivity() {
  // Solo la navegación, se mantiene como estaba.
  const navLinks = document.querySelectorAll(".nav-link")
  navLinks.forEach((link) => {
    link.addEventListener("click", function () {
      navLinks.forEach((l) => l.classList.remove("active"))
      this.classList.add("active")
    })
  })
}

function toggleFavorite(btn) {
  // Función para favoritos (se mantiene)
  event.stopPropagation()
  const svg = btn.querySelector("svg")
  const card = btn.closest(".car-card")

  if (!btn.classList.contains("text-danger")) {
    btn.classList.add("text-danger", "favorited")
    svg.innerHTML = `<path fill="red" d="M8 1.314C12.438-3.248 23.534 4.735 8 15-7.534 4.736 3.562-3.248 8 1.314z"/>`
    card.style.transform = "scale(1.02)"
    setTimeout(() => {
      card.style.transform = ""
    }, 200)
  } else {
    btn.classList.remove("text-danger", "favorited")
    svg.innerHTML = `<path d="m8 2.748-.717-.737C5.6.281 2.514.878 1.4 3.053c-.523 1.023-.641 2.5.314 4.385.92 1.815 2.834 3.989 6.286 6.357 3.452-2.368 5.365-4.542 6.286-6.357.955-1.886.838-3.362.314-4.385C13.486.878 10.4.28 8.717 2.01L8 2.748z"/>`
  }
}

function sortResults(type) {
  // Lógica de ordenación con transición de cards
  const container = document.getElementById("resultsContainer")
  // Seleccionamos los contenedores de columna para moverlos
  const cards = Array.from(container.querySelectorAll(".col-12")) 

  document.querySelectorAll(".btn-group .btn").forEach((btn) => btn.classList.remove("active"))
  event.target.classList.add("active")

  cards.sort((a, b) => {
    // Aseguramos que los valores sean numéricos
    const priceA = parseFloat(a.dataset.price);
    const priceB = parseFloat(b.dataset.price);
    const yearA = parseInt(a.dataset.year);
    const yearB = parseInt(b.dataset.year);

    switch (type) {
      case "price-asc":
        return priceA - priceB;
      case "price-desc":
        return priceB - priceA;
      case "year":
        return yearB - yearA;
      default:
        return 0
    }
  })

  // Transición de las tarjetas (re-apéndice)
  cards.forEach((card, index) => {
    card.style.animation = "none" // Deshabilitar animación temporalmente
    setTimeout(() => {
      container.appendChild(card)
      // Reaplicamos la animación de aparición
      card.style.animation = `slideIn 0.4s ease-out ${index * 0.03}s` 
    }, 50) 
  })
}

function smoothScrollToResults() {
  // Scroll suave al hacer clic en el botón de búsqueda
  const searchForm = document.getElementById('advancedSearchForm');
  if (searchForm) {
    searchForm.addEventListener('submit', (e) => {
      // Previenes la recarga inmediata si no es una búsqueda con AJAX
      // Aquí el submit recarga, pero forzamos el scroll al final de la recarga
      setTimeout(() => {
        const resultsSection = document.querySelector('.results-section');
        if (resultsSection) {
          resultsSection.scrollIntoView({ behavior: 'smooth' });
        }
      }, 50);
    });
  }

  // Scroll suave en la carga inicial si ya hay resultados
  const resultsSection = document.querySelector('.results-section');
  if (resultsSection && resultsSection.children.length > 0) {
      resultsSection.scrollIntoView({ behavior: 'smooth' });
  }
}

// Hacemos que la función sortResults esté disponible globalmente (es llamada por el HTML)
window.sortResults = sortResults;