// CollegeMarket Global Scripts (Aurora Bokeh, Flash Alerts, Modal Layering, Password Toggles, Admin Sidebar)

document.addEventListener('DOMContentLoaded', function () {
  // 0. Hoist all Bootstrap modals directly onto document.body so parent cards/shells never trap z-index stacking
  document.querySelectorAll('.modal').forEach(function (modalEl) {
    if (modalEl.parentElement !== document.body) {
      document.body.appendChild(modalEl);
    }
    modalEl.addEventListener('show.bs.modal', function () {
      if (modalEl.parentElement !== document.body) {
        document.body.appendChild(modalEl);
      }
    });
  });

  // 1. Initialize Global Aurora Bokeh Particles (respecting prefers-reduced-motion)
  var bokehBox = document.getElementById('cmAuroraBokeh');
  if (bokehBox && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var palette = [
      'rgba(255,255,255,0.95)',
      'rgba(172,59,97,0.75)',
      'rgba(18,60,105,0.65)',
      'rgba(237,199,183,0.95)',
      'rgba(238,226,220,0.95)'
    ];
    for (var i = 0; i < 16; i++) {
      var orb = document.createElement('span');
      var size = 60 + Math.random() * 140;
      orb.style.width = size + 'px';
      orb.style.height = size + 'px';
      orb.style.left = (Math.random() * 100) + '%';
      orb.style.top = (Math.random() * 100) + '%';
      orb.style.background = palette[Math.floor(Math.random() * palette.length)];
      orb.style.animationDuration = (10 + Math.random() * 10) + 's';
      orb.style.animationDelay = (-Math.random() * 20) + 's';
      orb.style.setProperty('--dx', (Math.random() * 60 - 30).toFixed(0) + 'px');
      orb.style.setProperty('--dy', (Math.random() * 60 - 30).toFixed(0) + 'px');
      orb.style.opacity = (0.25 + Math.random() * 0.4).toFixed(2);
      bokehBox.appendChild(orb);
    }
  }

  // 2. Global Password Visibility Toggles (.cm-pw-toggle)
  document.querySelectorAll('.cm-pw-toggle').forEach(function (toggle) {
    toggle.addEventListener('click', function () {
      var targetId = toggle.getAttribute('data-target') || 'password';
      var pwd = document.getElementById(targetId);
      if (!pwd) return;
      var show = pwd.type === 'password';
      pwd.type = show ? 'text' : 'password';
      toggle.setAttribute('aria-pressed', String(show));
      toggle.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
      var icon = toggle.querySelector('i');
      if (icon) {
        icon.classList.toggle('fa-eye', !show);
        icon.classList.toggle('fa-eye-slash', show);
      }
      pwd.focus();
    });
  });

  // 3. Auto-dismiss flash notifications after 4 seconds
  var alerts = document.querySelectorAll('.alert-dismissible');
  alerts.forEach(function (alert) {
    setTimeout(function () {
      if (typeof bootstrap !== 'undefined' && bootstrap.Alert) {
        var bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
        bsAlert.close();
      }
    }, 4500);
  });

  // 4. Admin Sidebar Drawer (Mobile) & Collapse (Desktop)
  var sidebar = document.getElementById('cmAdminSidebar');
  if (sidebar) {
    var overlay = document.getElementById('cmAdminOverlay');
    var menuBtn = document.getElementById('cmAdminMenuToggle');
    var closeBtn = document.getElementById('cmAdminCloseBtn');
    var collapseBtn = document.getElementById('cmAdminCollapseBtn');

    function closeMobileDrawer() {
      sidebar.classList.remove('is-open');
      if (overlay) overlay.classList.remove('is-open');
    }

    if (menuBtn) {
      menuBtn.addEventListener('click', function () {
        sidebar.classList.add('is-open');
        if (overlay) overlay.classList.add('is-open');
      });
    }
    if (closeBtn) closeBtn.addEventListener('click', closeMobileDrawer);
    if (overlay) overlay.addEventListener('click', closeMobileDrawer);

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !document.querySelector('.modal.show')) {
        closeMobileDrawer();
      }
    });

    sidebar.querySelectorAll('.cm-admin-link').forEach(function (link) {
      link.addEventListener('click', function () {
        if (window.innerWidth < 992) closeMobileDrawer();
      });
    });

    var collapsedKey = 'cmAdminSidebarCollapsed';
    try {
      if (localStorage.getItem(collapsedKey) === '1' && window.innerWidth >= 992) {
        document.body.classList.add('cm-sidebar-collapsed');
      }
    } catch (e) {}

    if (collapseBtn) {
      collapseBtn.addEventListener('click', function () {
        document.body.classList.toggle('cm-sidebar-collapsed');
        try {
          localStorage.setItem(
            collapsedKey,
            document.body.classList.contains('cm-sidebar-collapsed') ? '1' : '0'
          );
        } catch (e) {}
      });
    }
  }
});
