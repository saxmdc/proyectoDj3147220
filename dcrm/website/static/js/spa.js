/**
 * spa.js — Sistema de Navegación SPA (Single Page Application)
 * 
 * Implementa navegación fluida sin recargas completas de página usando:
 * - Fetch API para cargar contenido de forma asíncrona
 * - History API (pushState) para actualizar la URL sin recarga
 * - Animaciones CSS para transiciones suaves entre páginas
 * - Barra de progreso animada en la parte superior
 * 
 * Patrón de Diseño: Observer — escucha eventos del DOM (popstate, click)
 * y reacciona actualizando el contenido y el historial del navegador.
 */

(function () {
  'use strict';

  // ─── Selectores ─────────────────────────────────────────────────────────────
  const spaContent = document.getElementById('spa-content');
  const spaLoader  = document.getElementById('spa-loader');

  // Si no existe el contenedor SPA, salir (compatibilidad con páginas no-SPA)
  if (!spaContent) return;

  // ─── Utilidades ─────────────────────────────────────────────────────────────

  /**
   * Muestra la barra de progreso animada.
   * @param {number} progress - valor de 0 a 100
   */
  function setProgress(progress) {
    if (!spaLoader) return;
    spaLoader.style.width = progress + '%';
    if (progress >= 100) {
      setTimeout(() => { spaLoader.style.width = '0%'; }, 400);
    }
  }

  /**
   * Actualiza los links activos del navbar según la URL actual.
   */
  function updateActiveNavLinks() {
    const currentPath = window.location.pathname;
    document.querySelectorAll('.nav-link[data-spa]').forEach(link => {
      const href = link.getAttribute('href');
      link.classList.toggle('active', href === currentPath || (href === '/' && currentPath === '/'));
    });
  }

  /**
   * Auto-dismiss de alertas de Django después de 5 segundos.
   */
  function initAlertAutoDismiss() {
    document.querySelectorAll('.alert:not(.no-auto-dismiss)').forEach(alert => {
      // Solo auto-dismiss si no está ya siendo animada
      if (alert.dataset.autoDismiss) return;
      alert.dataset.autoDismiss = 'true';

      setTimeout(() => {
        alert.style.transition = 'all 0.5s ease';
        alert.style.opacity = '0';
        alert.style.transform = 'translateY(-8px)';
        setTimeout(() => alert.remove(), 500);
      }, 5000);
    });
  }

  /**
   * Inicializa tooltips de Bootstrap en el contenido cargado.
   */
  function initBootstrapComponents() {
    // Tooltips
    const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipEls.forEach(el => {
      if (typeof bootstrap !== 'undefined') {
        new bootstrap.Tooltip(el);
      }
    });
  }

  /**
   * Después de cargar contenido SPA, inicializa los comportamientos dinámicos.
   */
  function onContentLoaded() {
    initAlertAutoDismiss();
    initBootstrapComponents();
    updateActiveNavLinks();
    initTableRowClicks();
    initDeleteConfirmation();

    // Animación de entrada
    spaContent.classList.remove('spa-fade-enter');
    void spaContent.offsetWidth; // Reflow
    spaContent.classList.add('spa-fade-enter');
  }

  // ─── Navegación SPA ──────────────────────────────────────────────────────────

  /**
   * Navega a una URL sin recargar la página completa.
   * Descarga solo el contenido del bloque #spa-content del servidor.
   * 
   * @param {string} url - URL de destino
   * @param {boolean} pushState - si debe agregar al historial del navegador
   */
  async function navigateTo(url, pushState = true) {
    // Evitar navegar a la misma URL
    if (url === window.location.href) return;

    setProgress(20);

    try {
      setProgress(50);

      const response = await fetch(url, {
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'Accept': 'text/html',
        },
      });

      setProgress(80);

      if (!response.ok) {
        // Si el servidor retorna error, navegar normalmente
        window.location.href = url;
        return;
      }

      const html = await response.text();

      // Parsear el HTML retornado
      const parser = new DOMParser();
      const doc = parser.parseFromString(html, 'text/html');

      // Extraer el contenido del bloque SPA
      const newContent = doc.getElementById('spa-content');

      if (!newContent) {
        // Si la respuesta no tiene el bloque SPA, navegar normalmente
        window.location.href = url;
        return;
      }

      // Actualizar el contenido
      spaContent.innerHTML = newContent.innerHTML;

      // Actualizar el título de la página
      const newTitle = doc.querySelector('title');
      if (newTitle) document.title = newTitle.textContent;

      // Actualizar el historial del navegador
      if (pushState) {
        window.history.pushState({ url }, document.title, url);
      }

      setProgress(100);
      onContentLoaded();

      // Scroll al tope suavemente
      window.scrollTo({ top: 0, behavior: 'smooth' });

    } catch (error) {
      console.warn('[SPA] Error de navegación:', error);
      // Fallback: navegar normalmente
      window.location.href = url;
      setProgress(0);
    }
  }

  // ─── Event Listeners ─────────────────────────────────────────────────────────

  /**
   * Intercepta clics en enlaces con atributo data-spa o .nav-link[data-spa].
   * Excluye: enlaces externos, con target="_blank", sin href, con data-no-spa.
   */
  document.addEventListener('click', function (e) {
    // Buscar el enlace más cercano al elemento clickeado
    const link = e.target.closest('a[data-spa], a.spa-link');

    if (!link) return;

    const href = link.getAttribute('href');

    // Excluir casos que requieren navegación normal
    if (
      !href ||
      href.startsWith('#') ||
      href.startsWith('mailto:') ||
      href.startsWith('tel:') ||
      link.target === '_blank' ||
      link.dataset.noSpa === 'true' ||
      e.ctrlKey || e.metaKey || e.shiftKey
    ) {
      return;
    }

    // Solo interceptar URLs del mismo dominio
    try {
      const targetUrl = new URL(href, window.location.origin);
      if (targetUrl.origin !== window.location.origin) return;

      e.preventDefault();
      navigateTo(targetUrl.href);
    } catch {
      // URL inválida — dejar que el navegador la maneje
    }
  });

  /**
   * Maneja el botón "atrás/adelante" del navegador.
   */
  window.addEventListener('popstate', function (e) {
    if (e.state && e.state.url) {
      navigateTo(e.state.url, false);
    } else {
      navigateTo(window.location.href, false);
    }
  });

  // ─── Clicks en filas de la tabla ─────────────────────────────────────────────

  function initTableRowClicks() {
    document.querySelectorAll('tr[data-href]').forEach(row => {
      row.style.cursor = 'pointer';
      row.addEventListener('click', function () {
        navigateTo(this.dataset.href);
      });
    });
  }

  // ─── Confirmación de eliminación ─────────────────────────────────────────────

  function initDeleteConfirmation() {
    document.querySelectorAll('[data-confirm]').forEach(btn => {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        const message = this.dataset.confirm || '¿Estás seguro de que deseas eliminar este registro?';
        const href = this.getAttribute('href') || this.dataset.href;

        showConfirmModal(message, () => {
          if (href) navigateTo(href);
        });
      });
    });
  }

  /**
   * Muestra un modal de confirmación premium antes de eliminar.
   */
  function showConfirmModal(message, onConfirm) {
    // Eliminar modal previo si existe
    const existing = document.getElementById('spa-confirm-modal');
    if (existing) existing.remove();

    const overlay = document.createElement('div');
    overlay.className = 'confirm-overlay';
    overlay.id = 'spa-confirm-modal';
    overlay.innerHTML = `
      <div class="confirm-box">
        <div style="text-align:center; margin-bottom:1.5rem;">
          <div style="font-size:3rem; margin-bottom:1rem;">⚠️</div>
          <h5 style="font-weight:700; color:var(--text-primary);">Confirmar acción</h5>
          <p style="color:var(--text-secondary); font-size:0.9rem; margin:0;">${message}</p>
        </div>
        <div style="display:flex; gap:0.75rem; justify-content:flex-end;">
          <button id="spa-cancel-btn" class="btn btn-outline-secondary">
            <i class="bi bi-x-lg"></i> Cancelar
          </button>
          <button id="spa-confirm-btn" class="btn btn-danger">
            <i class="bi bi-trash"></i> Eliminar
          </button>
        </div>
      </div>
    `;

    document.body.appendChild(overlay);

    document.getElementById('spa-cancel-btn').addEventListener('click', () => overlay.remove());
    document.getElementById('spa-confirm-btn').addEventListener('click', () => {
      overlay.remove();
      onConfirm();
    });

    // Cerrar al hacer clic en el overlay
    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) overlay.remove();
    });
  }

  // ─── Inicialización ──────────────────────────────────────────────────────────

  // Guardar el estado inicial en el historial
  window.history.replaceState(
    { url: window.location.href },
    document.title,
    window.location.href
  );

  // Inicializar comportamientos en la carga inicial
  onContentLoaded();

  console.info('[SPA] Sistema de navegación SPA inicializado ✓');

})();
