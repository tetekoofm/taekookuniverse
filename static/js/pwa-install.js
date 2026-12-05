
document.addEventListener("DOMContentLoaded", function () {
    const installButton = document.getElementById("pwaInstallButton");
    const installHelp = document.getElementById("pwaInstallHelp");
    const installMessage = document.getElementById("pwaInstallMessage");

    if (!installButton) return;

    let deferredPrompt = null;

    const isStandalone =
        window.matchMedia("(display-mode: standalone)").matches ||
        window.navigator.standalone === true;

    if (isStandalone) {
        installButton.closest("li").style.display = "none";
        return;
    }

    const isAppleMobile =
        /iPhone|iPad|iPod/i.test(navigator.userAgent) ||
        (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);

    function showHelp(message) {
        if (!installHelp || !installMessage) return;

        installMessage.textContent = message;
        installHelp.hidden = false;
        installButton.setAttribute("aria-expanded", "true");
    }

    function hideHelp() {
        if (!installHelp) return;

        installHelp.hidden = true;
        installButton.setAttribute("aria-expanded", "false");
    }

    window.addEventListener("beforeinstallprompt", function (event) {
        event.preventDefault();
        deferredPrompt = event;
    });

    window.addEventListener("appinstalled", function () {
        deferredPrompt = null;
        installButton.closest("li").style.display = "none";
        hideHelp();
    });

    installButton.addEventListener("click", async function () {
        if (deferredPrompt) {
            deferredPrompt.prompt();

            const choice = await deferredPrompt.userChoice;

            if (choice.outcome === "accepted") {
                installButton.closest("li").style.display = "none";
            }

            deferredPrompt = null;
            return;
        }

        if (isAppleMobile) {
            showHelp(
                "To install TaeKook Universe: tap the Share button in Safari, then select 'Add to Home Screen'."
            );
            return;
        }

        showHelp(
            "To install TaeKook Universe, open your browser menu and look for 'Install app' or 'Add to Home screen'."
        );
    });

    document.addEventListener("click", function (event) {
        if (
            installHelp &&
            !installButton.contains(event.target) &&
            !installHelp.contains(event.target)
        ) {
            hideHelp();
        }
    });
});
