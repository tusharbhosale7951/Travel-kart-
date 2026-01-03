// ===============================
// PANEL TOGGLE (SIGN IN / SIGN UP)
// ===============================
const signUpButton = document.getElementById("signUp");
const signInButton = document.getElementById("signIn");
const container = document.getElementById("container");

if (signUpButton && signInButton && container) {
  signUpButton.addEventListener("click", () => {
    container.classList.add("right-panel-active");
  });

  signInButton.addEventListener("click", () => {
    container.classList.remove("right-panel-active");
  });
}

// ===============================
// FLASH MESSAGE AUTO-HIDE (3–4s)
// ===============================
window.addEventListener("load", () => {
  const flashMessages = document.querySelectorAll(".flash");

  if (flashMessages.length > 0) {
    setTimeout(() => {
      flashMessages.forEach(msg => {
        msg.style.transition = "opacity 0.5s ease, transform 0.5s ease";
        msg.style.opacity = "0";
        msg.style.transform = "translate(-50%, -20px)";

        setTimeout(() => {
          msg.remove();
        }, 600);
      });
    }, 3500); // 3.5 seconds
  }
});
