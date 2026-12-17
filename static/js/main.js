/* ==========================================================================
   Progressive Vanilla JS Enhancements — rahulkhot.in
   ========================================================================== */

(function () {
  "use strict";

  document.documentElement.setAttribute("data-js", "enabled");

  const copyButtons = document.querySelectorAll("[data-copy-email]");
  if (!copyButtons.length) {
    return;
  }

  function fallbackCopy(text) {
    const textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "absolute";
    textarea.style.left = "-9999px";
    document.body.appendChild(textarea);
    textarea.select();
    let copied = false;
    try {
      copied = document.execCommand("copy");
    } catch (_err) {
      copied = false;
    }
    document.body.removeChild(textarea);
    return copied;
  }

  copyButtons.forEach(function (button) {
    let resetTimer = null;
    const defaultLabel = button.textContent.trim();
    const container = button.closest(".contact-actions");
    const feedback = container
      ? container.querySelector(".copy-feedback")
      : null;

    button.addEventListener("click", async function () {
      const email = button.getAttribute("data-copy-email");
      if (!email) {
        return;
      }

      let success = false;
      if (navigator.clipboard && window.isSecureContext) {
        try {
          await navigator.clipboard.writeText(email);
          success = true;
        } catch (_err) {
          success = fallbackCopy(email);
        }
      } else {
        success = fallbackCopy(email);
      }

      if (resetTimer) {
        window.clearTimeout(resetTimer);
      }

      if (success) {
        button.textContent = "Copied";
        if (feedback) {
          feedback.textContent = "Email address copied to clipboard.";
        }
      } else if (feedback) {
        feedback.textContent = "Select the email link to copy.";
      }

      resetTimer = window.setTimeout(function () {
        button.textContent = defaultLabel;
        if (feedback) {
          feedback.textContent = "";
        }
      }, 2600);
    });
  });
})();
