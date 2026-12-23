"use strict";

const form = document.querySelector("#quest-form");
const themeSelect = document.querySelector("#theme");
const difficultySelect = document.querySelector("#difficulty");
const generateButton = document.querySelector("#generate-button");
const buttonText = document.querySelector(".button-text");
const statusElement = document.querySelector("#status");
const recentList = document.querySelector("#recent-list");

const questElements = {
  title: document.querySelector("#quest-title"),
  theme: document.querySelector("#quest-theme"),
  difficulty: document.querySelector("#quest-difficulty"),
  description: document.querySelector("#quest-description"),
  objective: document.querySelector("#quest-objective"),
  challenge: document.querySelector("#quest-challenge"),
  reward: document.querySelector("#quest-reward"),
};

function setStatus(message, type = "") {
  statusElement.textContent = message;
  statusElement.className = `status ${type}`.trim();
}

function setLoading(isLoading) {
  generateButton.disabled = isLoading;
  buttonText.textContent = isLoading ? "Forging Quest…" : "Generate Quest";
}

function titleCase(value) {
  return value.charAt(0).toUpperCase() + value.slice(1);
}

function parseQuestSections(quest) {
  const objectiveMatch = quest.match(/Objective:\s*(.*?)\s*Challenge:/s);
  const challengeMatch = quest.match(/Challenge:\s*(.*?)\s*Reward:/s);
  const rewardMatch = quest.match(/Reward:\s*(.*)$/s);

  return {
    objective: objectiveMatch ? objectiveMatch[1].trim() : "The objective is hidden in the tale.",
    challenge: challengeMatch ? challengeMatch[1].trim() : "The challenge is concealed.",
    reward: rewardMatch ? rewardMatch[1].trim() : "A reward awaits.",
  };
}

function displayQuest(result) {
  const sections = parseQuestSections(result.quest);
  const themeName = titleCase(result.theme);

  questElements.title.textContent = `${themeName} Quest`;
  questElements.theme.textContent = themeName;
  questElements.difficulty.textContent = `Level ${result.difficulty}`;
  questElements.description.textContent = result.quest;
  questElements.objective.textContent = sections.objective;
  questElements.challenge.textContent = sections.challenge;
  questElements.reward.textContent = sections.reward;

  document.querySelector("#quest-card").classList.add("quest-card--fresh");
}

async function fetchRecentQuests() {
  try {
    const response = await fetch("/last-quests");
    if (!response.ok) {
      throw new Error("Unable to load recent quests.");
    }
    const quests = await response.json();
    renderRecentQuests(quests);
  } catch (error) {
    recentList.innerHTML =
      '<p class="empty-state">Recent quests could not be loaded.</p>';
  }
}

function renderRecentQuests(quests) {
  if (!quests.length) {
    recentList.innerHTML =
      '<p class="empty-state">No quests have been forged yet.</p>';
    return;
  }

  recentList.replaceChildren();
  quests.forEach((quest) => {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "recent-card";

    const title = document.createElement("strong");
    title.textContent = `${titleCase(quest.theme)} Quest`;

    const details = document.createElement("span");
    details.textContent = `Level ${quest.difficulty} · Select to read`;

    card.append(title, details);
    card.addEventListener("click", () => {
      displayQuest(quest);
      document.querySelector("#quest-card").scrollIntoView({ behavior: "smooth" });
    });
    recentList.appendChild(card);
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  setLoading(true);
  setStatus("Consulting the runes…");

  const payload = {
    theme: themeSelect.value,
    difficulty: Number(difficultySelect.value),
  };

  try {
    const response = await fetch("/generate-quest", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "The quest could not be generated.");
    }

    displayQuest(data);
    setStatus("Quest forged successfully.", "success");
    await fetchRecentQuests();
  } catch (error) {
    const message =
      error instanceof TypeError
        ? "Could not connect to RuneSmith. Please check that the server is running."
        : error instanceof Error
          ? error.message
          : "The quest could not be generated. Please try again.";
    setStatus(message, "error");
  } finally {
    setLoading(false);
  }
});

fetchRecentQuests();
