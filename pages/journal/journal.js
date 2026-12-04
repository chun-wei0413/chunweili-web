const journalList = document.querySelector("#journal-posts");
const journalLanguage = document.documentElement.lang;
const articleFile = journalLanguage === "en" ? "index.en.html" : "index.html";
const dateFormat = new Intl.DateTimeFormat(journalLanguage, {
  year: "numeric", month: "long", day: "numeric", timeZone: "UTC",
});
const articleTemplate = document.createElement("template");
articleTemplate.innerHTML = `
  <article class="project-card journal-entry">
    <div class="project-heading">
      <h2><a class="card-link"></a></h2>
      <span class="project-type"></span>
    </div>
    <p></p>
    <time></time>
  </article>
`;

for (const post of [...journalPosts].sort((a, b) => b.date.localeCompare(a.date))) {
  const translation = post[journalLanguage];
  if (!translation) continue;

  const entry = articleTemplate.content.cloneNode(true);
  const link = entry.querySelector("a");
  link.href = `./posts/${post.slug}/${articleFile}`;
  link.textContent = translation.title;
  entry.querySelector(".project-type").textContent = translation.category;
  entry.querySelector("p").textContent = translation.description;

  const time = entry.querySelector("time");
  time.dateTime = post.date;
  time.textContent = dateFormat.format(new Date(post.date));
  journalList.append(entry);
}

const year = document.querySelector("#year");
if (year) year.textContent = String(new Date().getFullYear());
