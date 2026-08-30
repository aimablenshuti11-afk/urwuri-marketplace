document.addEventListener('DOMContentLoaded', () => {
  const yearEl = document.getElementById('year');
  if (yearEl) {
    yearEl.textContent = new Date().getFullYear();
  }

  const toggleButton = document.querySelector('.nav-toggle');
  const nav = document.querySelector('.main-nav');

  if (toggleButton && nav) {
    toggleButton.addEventListener('click', () => {
      nav.classList.toggle('open');
    });
  }

  const searchInput = document.getElementById('market-search');
  const productGrid = document.getElementById('product-grid');
  if (searchInput && productGrid) {
    searchInput.addEventListener('input', () => {
      const value = searchInput.value.toLowerCase();
      const cards = productGrid.querySelectorAll('.product-card');
      cards.forEach((card) => {
        const text = card.textContent.toLowerCase();
        card.style.display = text.includes(value) ? '' : 'none';
      });
    });
  }
});
