document.addEventListener("click", function (e) {
  const btn = e.target.closest(".qty-btn");
  if (!btn) return;

  const action = btn.dataset.action;
  const inputId = btn.dataset.input;
  const input = document.getElementById(inputId);
  if (!input) return;

  let val = parseInt(input.value) || 1;
  const min = parseInt(input.min) || 1;
  const max = parseInt(input.max) || 9999;

  if (action === "inc" && val < max) val++;
  if (action === "dec" && val > min) val--;

  input.value = val;
});
