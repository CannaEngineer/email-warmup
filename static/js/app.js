/**
 * Email Warmup — Client-side interactivity
 *
 * Handles: alert auto-dismiss, keyboard shortcuts, navigation feedback,
 * and periodic status polling on the dashboard.
 */

(function () {
  "use strict";

  // ---- Alert auto-dismiss ----
  document.querySelectorAll(".alert").forEach(function (alert) {
    setTimeout(function () {
      alert.style.transition = "opacity 0.3s ease, transform 0.3s ease";
      alert.style.opacity = "0";
      alert.style.transform = "translateY(-8px)";
      setTimeout(function () {
        alert.remove();
      }, 300);
    }, 5000);
  });

  // ---- Card click navigation ----
  document.querySelectorAll(".card-clickable").forEach(function (card) {
    card.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        card.click();
      }
    });
    card.setAttribute("tabindex", "0");
    card.setAttribute("role", "link");
  });

  // ---- Keyboard shortcut: 'n' to add new account (when not in input) ----
  document.addEventListener("keydown", function (e) {
    if (
      e.target.tagName === "INPUT" ||
      e.target.tagName === "TEXTAREA" ||
      e.target.tagName === "SELECT"
    ) {
      return;
    }
    if (e.key === "n" && !e.ctrlKey && !e.metaKey) {
      window.location.href = "/accounts/new";
    }
  });

  // ---- Dashboard auto-refresh (every 60s) ----
  if (window.location.pathname === "/") {
    setInterval(function () {
      fetch("/api/accounts")
        .then(function (r) {
          return r.json();
        })
        .then(function (accounts) {
          // Update stat values in summary cards
          var statValues = document.querySelectorAll(
            ".grid-4 .stat-value"
          );
          if (statValues.length >= 4 && accounts.length > 0) {
            var warming = accounts.filter(function (a) {
              return a.status === "warming";
            }).length;
            var warmed = accounts.filter(function (a) {
              return a.status === "warmed";
            }).length;
            var totalSent = accounts.reduce(function (sum, a) {
              return sum + a.total_sent;
            }, 0);

            statValues[0].textContent = accounts.length;
            statValues[1].textContent = warming;
            statValues[2].textContent = warmed;
            statValues[3].textContent = totalSent;
          }
        })
        .catch(function () {
          // Silently ignore polling errors
        });
    }, 60000);
  }

  // ---- Form submission loading state ----
  document.querySelectorAll("form").forEach(function (form) {
    form.addEventListener("submit", function () {
      var btn = form.querySelector('[type="submit"]');
      if (btn && !btn.disabled) {
        btn.disabled = true;
        var originalText = btn.textContent;
        btn.innerHTML =
          '<span class="spinner"></span> ' + originalText.trim() + "...";
      }
    });
  });
})();
