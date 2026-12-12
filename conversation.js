const form = document.querySelector("form");
const question = document.querySelector("#query");
const conversation = document.querySelector("#conversation");
const clear = document.querySelector("#clear");
const error = document.querySelector("#search-error");
const submit = form.querySelector("button");
const submitLabel = submit.textContent;
let previousTopic = "";
let activeRequest;

function clearConversation() {
    activeRequest?.abort();
    conversation.replaceChildren();
    previousTopic = "";
    clear.hidden = true;
    question.value = "";
    error.hidden = true;
}

clear.addEventListener("click", () => {
    clearConversation();
    question.focus();
});

window.addEventListener("pagehide", clearConversation);

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const text = question.value.trim();
    if (!text || submit.disabled) return;

    question.readOnly = true;
    submit.disabled = true;
    submit.textContent = form.dataset.pending;
    clear.disabled = true;
    error.hidden = true;
    const request = new URLSearchParams({
        query: text,
        language: form.elements.language.value,
        previous_topic: previousTopic,
    });
    if (form.elements.compare?.checked) request.set("compare", "1");
    const controller = new AbortController();
    activeRequest = controller;

    try {
        const response = await fetch("/answer", {
            method: "POST", body: request, cache: "no-store", signal: controller.signal,
        });
        if (!response.ok) throw new Error("Search failed");
        const answer = document.createElement("template");
        answer.innerHTML = await response.text();
        const result = answer.content.querySelector("[data-topic]");
        if (!result) throw new Error("Unexpected answer");
        if (controller.signal.aborted) return;
        const turn = document.createElement("div");
        turn.className = "turn";
        const prompt = document.createElement("p");
        prompt.className = "question";
        prompt.textContent = text;
        turn.append(prompt, result);
        conversation.append(turn);
        previousTopic = result.dataset.topic;
        clear.hidden = false;
        question.value = "";
        result.querySelector(".answer-heading")?.focus({ preventScroll: true });
        turn.scrollIntoView({ block: "start" });
    } catch {
        if (!controller.signal.aborted) {
            error.textContent = form.dataset.error;
            error.hidden = false;
        }
    } finally {
        activeRequest = undefined;
        question.readOnly = false;
        submit.disabled = false;
        submit.textContent = submitLabel;
        clear.disabled = false;
        if (!error.hidden) question.focus();
    }
});
