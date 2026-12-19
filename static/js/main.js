document.addEventListener("DOMContentLoaded", () => {
  const widgets = document.querySelectorAll(
    '[data-field-name="rating"]',
  );

  widgets.forEach((widget) => {
    const input = widget.querySelector('input[name="rating"]');
    const container = widget.querySelector(".star-buttons");

    if (!input || !container) {
      return;
    }

    for (let value = 1; value <= 10; value += 1) {
      const button = document.createElement("button");

      button.type = "button";
      button.className = "star-button";
      button.textContent = "★";
      button.dataset.value = value;
      button.setAttribute(
        "aria-label",
        `Оценка ${value} из 10`,
      );

      button.addEventListener("click", () => {
        input.value = value;

        input.dispatchEvent(
          new Event("input", { bubbles: true }),
        );

        input.dispatchEvent(
          new Event("change", { bubbles: true }),
        );
      });

      container.appendChild(button);
    }

    const updateStars = () => {
      const selected = Number(input.value) || 0;

      container.querySelectorAll(".star-button").forEach((button) => {
        const value = Number(button.dataset.value);

        button.classList.toggle(
          "is-active",
          value <= selected,
        );

        button.setAttribute(
          "aria-pressed",
          value === selected ? "true" : "false",
        );
      });
    };

    input.addEventListener("input", updateStars);
    updateStars();
  });
});