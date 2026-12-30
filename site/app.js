const controls = document.querySelector("#metric-controls");
const description = document.querySelector("#metric-note");
const summary = document.querySelector("#summary-table tbody");
const replicates = document.querySelector("#replicate-table tbody");

for (const button of controls.querySelectorAll("button")) {
  button.addEventListener("click", () => {
    const metric = document.getElementById("metric-" + button.dataset.metric);
    const [note, summaryTable, replicateTable] = metric.content.cloneNode(true).children;

    description.textContent = note.textContent;
    summary.replaceChildren(...summaryTable.tBodies[0].rows);
    replicates.replaceChildren(...replicateTable.tBodies[0].rows);
    controls.querySelector('[aria-pressed="true"]').setAttribute("aria-pressed", "false");
    button.setAttribute("aria-pressed", "true");
  });
}
controls.hidden = false;
