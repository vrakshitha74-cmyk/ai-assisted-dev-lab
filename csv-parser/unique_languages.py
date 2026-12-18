import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path


LANGUAGE_COLUMN = "Favourite programming language"
COMBINED_LANGUAGE_SEPARATOR = re.compile(r"\s+and\s+|[,;/]", flags=re.IGNORECASE)
UNCERTAIN_PREFIX = re.compile(r"^may\s+be\s+", flags=re.IGNORECASE)


def read_survey_data(csv_path: Path) -> tuple[dict[str, int], int, int]:
    frequencies: Counter[str] = Counter()
    display_names: dict[str, str] = {}
    total_responses = 0
    missing_responses = 0

    with csv_path.open("r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        if LANGUAGE_COLUMN not in (reader.fieldnames or []):
            raise ValueError(f"Missing column: {LANGUAGE_COLUMN}")

        for row in reader:
            total_responses += 1
            response_languages: set[str] = set()
            raw_value = (row.get(LANGUAGE_COLUMN) or "").strip()
            for part in COMBINED_LANGUAGE_SEPARATOR.split(raw_value):
                language = UNCERTAIN_PREFIX.sub("", part.strip())
                if language:
                    key = language.casefold()
                    response_languages.add(key)
                    display_names.setdefault(key, language)

            if not response_languages:
                missing_responses += 1
            frequencies.update(response_languages)

    sorted_frequencies = {
        display_names[key]: count
        for key, count in sorted(
            frequencies.items(), key=lambda item: (-item[1], display_names[item[0]].casefold())
        )
    }
    return sorted_frequencies, total_responses, missing_responses


def get_language_frequencies(csv_path: Path) -> dict[str, int]:
    frequencies, _, _ = read_survey_data(csv_path)
    return frequencies


def print_frequency_table(frequencies: dict[str, int]) -> None:
    language_width = max(len("Language"), *(len(language) for language in frequencies))
    count_width = max(len("Frequency"), *(len(str(count)) for count in frequencies.values()))
    separator = f"+-{'-' * language_width}-+-{'-' * count_width}-+"

    print(f"Unique programming languages: {len(frequencies)}")
    print(separator)
    print(f"| {'Language':<{language_width}} | {'Frequency':>{count_width}} |")
    print(separator)
    for language, count in frequencies.items():
        print(f"| {language:<{language_width}} | {count:>{count_width}} |")
    print(separator)


def create_bar_chart(frequencies: dict[str, int], chart_path: Path) -> None:
    import matplotlib.pyplot as plt

    languages = list(frequencies)
    counts = list(frequencies.values())
    figure_width = max(8, len(languages) * 1.2)
    figure, axis = plt.subplots(figsize=(figure_width, 5))
    bars = axis.bar(languages, counts, color="steelblue")

    axis.set_title("Programming Language Survey Frequencies")
    axis.set_xlabel("Programming language")
    axis.set_ylabel("Number of responses")
    axis.bar_label(bars, padding=3)
    axis.tick_params(axis="x", labelrotation=30)
    figure.tight_layout()
    figure.savefig(chart_path, dpi=150)
    plt.close(figure)


def create_dashboard(
    frequencies: dict[str, int],
    total_responses: int,
    missing_responses: int,
    dashboard_path: Path,
) -> None:
    data = {
        "languages": [
            {"language": language, "count": count}
            for language, count in frequencies.items()
        ],
        "totalResponses": total_responses,
        "missingResponses": missing_responses,
    }
    embedded_data = json.dumps(data, ensure_ascii=False)
    embedded_data = (
        embedded_data.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
    )
    template = r"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Programming Languages | Class Survey</title>
  <style>
    :root {
      color-scheme: dark;
      font-family: "Segoe UI", Arial, sans-serif;
      background: #0b1020;
      color: #eef2ff;
      font-synthesis: none;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background:
        radial-gradient(ellipse at 12% 0%, #233363 0, transparent 38rem),
        #0b1020;
      min-height: 100vh;
    }
    main { width: min(1120px, calc(100% - 36px)); margin: 0 auto; padding: 48px 0 64px; }
    .eyebrow { color: #82aaff; font-size: .78rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; }
    h1 { margin: 10px 0 8px; font-size: clamp(2rem, 5vw, 3.25rem); letter-spacing: -.045em; }
    .intro { color: #aab5d0; margin: 0 0 28px; }
    .cards { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 20px; }
    .card, .panel {
      background: rgba(19, 28, 51, .88);
      border: 1px solid #293653;
      border-radius: 16px;
      box-shadow: 0 12px 30px rgba(0, 0, 0, .14);
    }
    .card { padding: 18px; min-height: 112px; }
    .card-label { color: #9eabc8; font-size: .83rem; }
    .card-value { margin-top: 11px; font-size: 1.8rem; font-weight: 750; overflow-wrap: anywhere; }
    .card-value.small { font-size: 1.4rem; }
    .panel { padding: 22px; margin-top: 18px; }
    .panel-heading { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; margin-bottom: 18px; }
    h2 { font-size: 1.15rem; margin: 0; }
    .subtle { color: #97a4c1; font-size: .88rem; margin: 6px 0 0; }
    .controls { display: flex; flex-wrap: wrap; gap: 10px; }
    input, select, button {
      color: #eef2ff;
      background: #111a30;
      border: 1px solid #354363;
      border-radius: 9px;
      font: inherit;
      padding: 10px 12px;
    }
    input { min-width: 220px; }
    button { cursor: pointer; font-weight: 650; }
    button:hover { border-color: #82aaff; background: #1a2848; }
    .bars { display: grid; gap: 13px; }
    .bar-row { display: grid; grid-template-columns: minmax(90px, 145px) 1fr 86px; align-items: center; gap: 12px; }
    .bar-label { font-weight: 650; overflow-wrap: anywhere; }
    .track { height: 13px; border-radius: 99px; overflow: hidden; background: #27334e; }
    .fill { height: 100%; min-width: 3px; border-radius: inherit; background: linear-gradient(90deg, #6d8cff, #46d3c3); }
    .bar-value { color: #b8c5e0; font-size: .88rem; text-align: right; white-space: nowrap; }
    .table-wrap { overflow-x: auto; }
    table { border-collapse: collapse; width: 100%; text-align: left; }
    th, td { padding: 13px 10px; border-bottom: 1px solid #293653; }
    th { color: #9eabc8; font-size: .78rem; letter-spacing: .06em; text-transform: uppercase; }
    td:last-child, th:last-child { text-align: right; }
    .rank { color: #8290ad; width: 55px; }
    .language-name { font-weight: 700; }
    .empty { color: #aab5d0; text-align: center !important; padding: 24px; }
    .footer { margin-top: 18px; color: #8290ad; font-size: .8rem; }
    @media (max-width: 720px) {
      main { padding-top: 30px; }
      .cards { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .panel { padding: 16px; }
      .panel-heading { flex-direction: column; }
      .controls { width: 100%; }
      input { flex: 1; min-width: 0; }
      .bar-row { grid-template-columns: 80px 1fr 68px; gap: 8px; }
    }
  </style>
</head>
<body>
  <main>
    <header>
      <div class="eyebrow">Class survey · Data snapshot</div>
      <h1>Programming languages</h1>
      <p class="intro">A quick look at what the class codes with.</p>
    </header>
    <section class="cards" aria-label="Survey highlights">
      <article class="card"><div class="card-label">Unique languages</div><div class="card-value" id="unique-count">0</div></article>
      <article class="card"><div class="card-label">Most popular</div><div class="card-value small" id="top-language">—</div></article>
      <article class="card"><div class="card-label">Survey responses</div><div class="card-value" id="response-count">0</div></article>
      <article class="card"><div class="card-label">No language listed</div><div class="card-value" id="missing-count">0</div></article>
    </section>
    <section class="panel" aria-labelledby="chart-title">
      <div class="panel-heading">
        <div>
          <h2 id="chart-title">Language popularity</h2>
          <p class="subtle">Bars show respondents selecting each language.</p>
        </div>
      </div>
      <div class="bars" id="bars" role="list" aria-label="Language response frequencies"></div>
    </section>
    <section class="panel" aria-labelledby="table-title">
      <div class="panel-heading">
        <div>
          <h2 id="table-title">Explore the results</h2>
          <p class="subtle" id="result-count"></p>
        </div>
        <div class="controls">
          <input id="search" type="search" placeholder="Search languages…" aria-label="Search languages">
          <select id="sort" aria-label="Sort results">
            <option value="popular">Most popular</option>
            <option value="az">Name A–Z</option>
            <option value="least">Least popular</option>
          </select>
          <button id="export" type="button">Export CSV</button>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th class="rank">#</th><th>Language</th><th>Responses</th><th>% of answered</th></tr></thead>
          <tbody id="results"></tbody>
        </table>
      </div>
      <p class="footer">Multiple languages in one response are counted separately. A respondent is counted once per language.</p>
    </section>
  </main>
  <script id="dashboard-data" type="application/json">__DATA__</script>
  <script>
    const data = JSON.parse(document.getElementById("dashboard-data").textContent);
    const validResponses = data.totalResponses - data.missingResponses;
    const searchInput = document.getElementById("search");
    const sortSelect = document.getElementById("sort");
    const resultsBody = document.getElementById("results");
    const bars = document.getElementById("bars");
    const resultCount = document.getElementById("result-count");

    document.getElementById("unique-count").textContent = data.languages.length;
    document.getElementById("top-language").textContent =
      data.languages.length ? data.languages[0].language : "—";
    document.getElementById("response-count").textContent = data.totalResponses;
    document.getElementById("missing-count").textContent = data.missingResponses;

    function currentRows() {
      const query = searchInput.value.trim().toLocaleLowerCase();
      const rows = data.languages.filter(row =>
        row.language.toLocaleLowerCase().includes(query)
      );
      if (sortSelect.value === "az") {
        rows.sort((a, b) => a.language.localeCompare(b.language));
      } else if (sortSelect.value === "least") {
        rows.sort((a, b) => a.count - b.count || a.language.localeCompare(b.language));
      } else {
        rows.sort((a, b) => b.count - a.count || a.language.localeCompare(b.language));
      }
      return rows;
    }

    function render() {
      const rows = currentRows();
      const maximum = Math.max(1, ...rows.map(row => row.count));
      bars.replaceChildren();
      resultsBody.replaceChildren();
      resultCount.textContent = `Showing ${rows.length} of ${data.languages.length} languages`;

      if (!rows.length) {
        const empty = document.createElement("p");
        empty.className = "empty";
        empty.textContent = "No languages match that search.";
        bars.append(empty);
        const tableRow = resultsBody.insertRow();
        const cell = tableRow.insertCell();
        cell.colSpan = 4;
        cell.className = "empty";
        cell.textContent = "No matching results.";
        return;
      }

      rows.forEach((row, index) => {
        const share = validResponses ? Math.round(row.count / validResponses * 100) : 0;
        const barRow = document.createElement("div");
        barRow.className = "bar-row";
        barRow.setAttribute("role", "listitem");
        const label = document.createElement("span");
        label.className = "bar-label";
        label.textContent = row.language;
        const track = document.createElement("div");
        track.className = "track";
        track.setAttribute("role", "img");
        track.setAttribute("aria-label", `${row.language}: ${row.count} responses`);
        const fill = document.createElement("div");
        fill.className = "fill";
        fill.style.width = `${row.count / maximum * 100}%`;
        track.append(fill);
        const value = document.createElement("span");
        value.className = "bar-value";
        value.textContent = `${row.count} · ${share}%`;
        barRow.append(label, track, value);
        bars.append(barRow);

        const tableRow = resultsBody.insertRow();
        tableRow.insertCell().textContent = index + 1;
        const languageCell = tableRow.insertCell();
        languageCell.className = "language-name";
        languageCell.textContent = row.language;
        tableRow.insertCell().textContent = row.count;
        tableRow.insertCell().textContent = `${share}%`;
      });
    }

    searchInput.addEventListener("input", render);
    sortSelect.addEventListener("change", render);
    document.getElementById("export").addEventListener("click", () => {
      const escapeCsv = value => `"${String(value).replaceAll('"', '""')}"`;
      const rows = currentRows();
      const csv = [
        ["Language", "Responses", "Percent of answered"],
        ...rows.map(row => [
          row.language,
          row.count,
          validResponses ? Math.round(row.count / validResponses * 100) : 0
        ])
      ].map(row => row.map(escapeCsv).join(",")).join("\n");
      const link = document.createElement("a");
      link.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
      link.download = "language-survey-results.csv";
      link.click();
      URL.revokeObjectURL(link.href);
    });

    render();
  </script>
</body>
</html>
"""
    dashboard_path.write_text(
        template.replace("__DATA__", embedded_data),
        encoding="utf-8",
    )


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Count unique programming languages in the class survey."
    )
    parser.add_argument(
        "csv_path",
        nargs="?",
        type=Path,
        default=script_dir / "Class survey.csv",
        help="Survey CSV file (defaults to Class survey.csv beside this script).",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Optional text file for the unique language names.",
    )
    parser.add_argument(
        "--chart-output",
        type=Path,
        default=script_dir / "unique_languages.png",
        help="Chart image path (defaults to unique_languages.png beside this script).",
    )
    parser.add_argument(
        "--html-output",
        type=Path,
        default=script_dir / "language_dashboard.html",
        help="Dashboard path (defaults to language_dashboard.html beside this script).",
    )
    args = parser.parse_args()

    frequencies, total_responses, missing_responses = read_survey_data(args.csv_path)
    print_frequency_table(frequencies)
    create_bar_chart(frequencies, args.chart_output)
    print(f"Bar chart saved to: {args.chart_output}")
    create_dashboard(
        frequencies,
        total_responses,
        missing_responses,
        args.html_output,
    )
    print(f"Website dashboard saved to: {args.html_output}")

    if args.output:
        args.output.write_text(
            "".join(f"{language}\n" for language in frequencies),
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
