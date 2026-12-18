// Small enhancements. Every page works without this file.

// 1. Latest commit on each project card, from the public GitHub API.
//    Cached per tab, because the API allows 60 requests an hour per visitor.
async function latestCommit(repo) {
    const key = "commit:" + repo;
    const cached = sessionStorage.getItem(key);
    if (cached) return JSON.parse(cached);

    const res = await fetch(`https://api.github.com/repos/${repo}/commits?per_page=1`);
    if (!res.ok) throw new Error(`GitHub API ${res.status}`);
    const [commit] = await res.json();
    const latest = {
        date: commit.commit.committer.date,
        message: commit.commit.message.split("\n")[0],
    };
    sessionStorage.setItem(key, JSON.stringify(latest));
    return latest;
}

function shortDate(iso) {
    const date = new Date(iso);
    const options = { month: "short", day: "numeric" };
    if (date.getFullYear() !== new Date().getFullYear()) options.year = "numeric";
    return date.toLocaleDateString("en-CA", options);
}

document.querySelectorAll(".commit[data-repo]").forEach(async (line) => {
    try {
        const { date, message } = await latestCommit(line.dataset.repo);
        const time = line.querySelector("time");
        time.dateTime = date;
        time.textContent = shortDate(date);
        const text = line.querySelector(".commit-msg");
        text.textContent = message;
        text.title = message;  // full message on hover, since long ones are cut off
        line.hidden = false;
    } catch {
        // Offline or rate-limited: the line stays hidden and the card still works.
    }
});

// 2. Language filter on the Projects page.
const filters = document.querySelector("[data-filters]");
if (filters) {
    const cards = document.querySelectorAll(".card[data-tags]");
    const groups = document.querySelectorAll("[data-group]");
    const count = document.querySelector("[data-filter-count]");

    filters.hidden = false;
    filters.addEventListener("click", (event) => {
        const button = event.target.closest("button");
        if (!button) return;
        const tag = button.dataset.tag;

        for (const b of filters.querySelectorAll("button")) {
            b.setAttribute("aria-pressed", String(b === button));
        }

        let shown = 0;
        for (const card of cards) {
            const match = tag === "all" || card.dataset.tags.split(" ").includes(tag);
            card.hidden = !match;
            if (match) shown++;
        }
        // Hide "Finished" or "In progress" when none of its projects match
        for (const group of groups) {
            group.hidden = !group.querySelector(".card:not([hidden])");
        }
        count.textContent = `${shown} ${shown === 1 ? "project" : "projects"}`;
    });
}
