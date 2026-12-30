r"""
make_report.py
==============
The short reports, two pages for each question.

    python scripts/make_report.py   # -> report/<experiment>/<experiment>_report.{pdf,tex,md}

Every number comes from the run folders and the cleaned data. The text is written here: read it again when the
numbers change. The plots are those of the notebooks (report/figures). The PDFs need pdflatex.

A report is a list of blocks, (function name, arguments). latex and markdown each have one function per block.
"""

import re
import shutil
import subprocess

from spotify_drift.config import PROJECT_ROOT, Paths
from spotify_drift.data import INFO_FILE, is_start_song, load_playlists
from spotify_drift.experiments import HypothesisPlan, Run, read_json
from spotify_drift.plotting import p_text

OUT_DIR = PROJECT_ROOT / "report"
FIGURES = "../figures"   # from the folder of a report
AUTHOR = "Rahul Vishwkarma · Course project with Anirudh Parameswaran and Harsh Yadav, TU Dortmund · 30 December 2026"
SPLIT = 26   # last position of the first half of a playlist

PREAMBLE = r"""\documentclass[10pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern,microtype}
\usepackage[margin=1.4cm,top=1.1cm,bottom=1.0cm]{geometry}
\usepackage{xcolor}
\usepackage{amsmath,booktabs,graphicx,tabularx}
\definecolor{accent}{HTML}{1F3A7A}   % headings
\pagestyle{empty}
\setlength{\parindent}{0pt}
\newcolumntype{L}{>{\raggedright\arraybackslash}X}
\renewcommand{\arraystretch}{1.1}
\newcommand{\head}[1]{\vspace{6pt}{\large\bfseries\color{accent} #1}\par\vspace{-3pt}{\color{accent}\rule{\linewidth}{0.6pt}}\par\vspace{2pt}}
"""


# ---------------------------------------------------------------- numbers

def load(experiment):
    """(runs, counts of the cleaned data)"""
    paths = Paths.from_yaml()
    plan = HypothesisPlan.from_folder(paths.experiments_dir / experiment)
    return {label: Run(plan.folder / label) for label in plan.runs}, read_json(paths.playlists / INFO_FILE)


def number(value, digits):
    return f"{value:.{digits}f}".replace("-", "−")


def signed(value, digits):
    value = round(value, digits) + 0.0   # no −0.0
    if value == 0:
        return f"{value:.{digits}f}"
    return f"{value:+.{digits}f}".replace("-", "−")


def p_cell(p):
    return p_text(p)[2:].removeprefix("= ")


def filled_in(run):
    """Share of filled-in songs in both halves of the playlists, and the mean drift with and without them; one
    row per genre."""
    playlists = load_playlists()
    measured = playlists.loc[~is_start_song(playlists), ["user", "position", "measured"]]
    songs = run.measurements.merge(measured, on=["user", "position"], validate="one_to_one")
    share = (~songs["measured"]).groupby([songs["genre"], songs["position"] > SPLIT]).mean().unstack()
    drift = songs.groupby(["genre", "measured"])["drift"].mean().unstack()
    return {str(genre): {"first": share.loc[genre, False], "second": share.loc[genre, True],
                         "filled": drift.loc[genre, False], "measured": drift.loc[genre, True]}
            for genre in share.index}


def data_rows(info, run):
    conditions, versions = info["accounts_per_condition"], run.info["versions"]
    return [
        ("Accounts", f"{info['accounts']} of {info['raw']['accounts']}, without copied playlists; 2 genders, 3 ages, 5 "
                     f"genres, {conditions['min']} to {conditions['max']} accounts per combination"),
        ("Songs", f"{info['recommended_rows']:,} recommended, {info['songs']} different ones"),
        ("Features", "popularity, acousticness, danceability, energy, instrumentalness, liveness, loudness, speechiness, "
                     "tempo, valence (standardised); key and mode"),
        ("Missing", f"{info['rows_without_features']} rows without audio features; filled in with the median of the genre"),
        ("Sources", "Spotify Web API, ReccoBeats API"),
        ("Software", f"statsmodels {versions['statsmodels']}, Python {versions['python']}")]


# ---------------------------------------------------------------- question 1

def first_song_effect():
    runs, info = load("01_first_song_effect")
    genres = {label: run.metrics["genres"] for label, run in runs.items()}
    main, measured = genres["r01_ten_features"], genres["r05_measured_songs"]
    limit = runs["r01_ten_features"].metrics["limit"]
    filled, overlap = filled_in(runs["r01_ten_features"]), info["genre_overlap"]
    components = runs["r02_six_components"].info
    roots, electronic = main["5"], main["3"]

    def p(label, genre, test="position_test"):
        return p_text(genres[label][genre][test]["p"])

    def both(label, genre):
        return f"{p(label, genre)} and {p_cell(genres[label][genre]['account_test']['p'])}"

    def test_cells(values):
        position, account = values["position_test"], values["account_test"]
        slope = signed(position["slope"], 4)
        cells = [slope, p_cell(position["p"]), p_cell(account["p"])]
        return [f"**{cell}**" if position["p"] < limit and account["p"] < limit else cell for cell in cells]

    def check_cell(values):
        cells = []
        for test in (values["position_test"], values["account_test"]):
            arrow = "" if test["p"] >= limit else " ↓" if test["slope"] < 0 else " ↑"
            cells.append(p_cell(test["p"]) + arrow)
        return " / ".join(cells)

    checks = {"r01_ten_features": "Ten features (main result)", "r02_six_components": "Six principal components",
              "r03_one_hot": "Key and mode one-hot", "r04_80_accounts": "80 accounts",
              "r05_measured_songs": "Measured songs only", "r06_measured_start_songs": "Measured songs and start songs only"}
    fall = roots["position_test"]["fitted_first"] - roots["position_test"]["fitted_last"]
    start_songs = "“Kick, Push” (Urban) and the “Moonlight” sonata (Roots)"
    return [
        ("title", "Decoding Spotify: The Effect of the First Songs", AUTHOR),
        ("head", "Question"),
        ("text", "When the chosen songs are over, Spotify continues with songs of its own choice. How much do the first songs "
                 "shape what comes next? In a course experiment, new accounts played two start songs of one genre and then "
                 "50 songs that Spotify recommended. The drift of a song is the distance of its audio features to the mean "
                 "of the two start songs. **Hypothesis:** within a playlist, the recommended songs move closer to the start "
                 "songs, so the drift falls with the position. As in the report of the course, a line through the mean "
                 f"drift per position decides, for each genre, with the limit p < {limit:g}."),
        ("head", "Setup"),
        ("setup", ("Data", data_rows(info, runs["r01_ten_features"])), ("Method", [
            ("Drift", "Euclidean distance of the ten features to the mean of the start songs, plus the share of key and "
                      "mode that differ (0, 0.5 or 1)"),
            ("Test per position", "line through the mean drift at the positions 2 to 51, two-sided test of its slope"),
            ("Test per account", "one line per account, t-test of the mean slope; stands next to the first test, because "
                                 "the same accounts are behind all positions"),
            ("Limit", f"{limit:g}: 0.05, divided by five genres (Bonferroni)")])),
        ("head", "Results"),
        ("table", ["Genre", "Accounts", "Mean", "SD", "Slope", "p, positions", "p, accounts", "Slope", "p, positions",
                   "p, accounts"],
         [[values["name"], str(values["accounts"]), number(values["mean"], 3), number(values["sd"], 3),
           *test_cells(values), *test_cells(measured[genre])] for genre, values in main.items()],
         [("", 1), ("All songs, as in the report", 6), ("Only songs with measured features", 3)]),
        ("note", "Mean and SD of the drift of single songs; slope: change of the drift per song; bold: both tests below the "
                 "limit."),
        ("figure", "trends", 1, "Mean drift of all accounts at each position. Blue: slope significant in the test per "
                                "position."),
        ("head", "Findings"),
        ("findings", [
            ("Roots, Jazz & Classical moves closer to its start songs.",
             f"The change is small: from the first to the last recommended song, the line falls by {fall:.2f}, "
             f"{fall / roots['sd']:.1f} standard deviations of the drift of single songs. The trend stays when only songs "
             f"with measured features count ({both('r05_measured_songs', '5')})."),
            ("The trend in Electronic & Beat-Based comes from missing data.",
             "Songs without audio features were filled in with the median of the genre. A median is never extreme, so "
             f"these songs seem close to the start songs: their mean drift is {filled['3']['filled']:.2f}, that of measured songs "
             f"{filled['3']['measured']:.2f}. They are {100 * filled['3']['first']:.1f} % of the songs up to position {SPLIT} and "
             f"{100 * filled['3']['second']:.1f} % after it. Without them, the slope falls from "
             f"{number(electronic['position_test']['slope'], 4)} to {number(measured['3']['position_test']['slope'], 4)} "
             f"({p('r05_measured_songs', '3')})."),
            ("Pop, Urban and Rock show no trend,", "neither with all songs nor with the measured ones."),
        ]),
        ("page", "Checks, Shared Songs and Corrections", "Does the answer depend on how the drift is measured?"),
        ("head", "The same tests with other choices"),
        ("table", ["p, positions / p, accounts", "Pop", "Urban", "Electronic", "Rock", "Roots"],
         [[name, *(check_cell(values) for values in genres[label].values())] for label, name in checks.items()], None),
        ("note", f"↓ closer to the start songs, ↑ away from them, p < {limit:g}. The last two rows were added when the results of "
                 "the others were known. Without the filled-in songs, Electronic has no trend with six components or "
                 "one-hot coding either (notebook 02)."),
        ("findings", [
            ("The trend in Roots does not hold everywhere.",
             f"With six principal components, which keep {100 * components['explained_variance']:.1f} % of the variance, it misses "
             f"the limit ({both('r02_six_components', '5')}), also without the filled-in songs (notebook 02). In all other rows, "
             "both tests find it."),
            ("The two tests can disagree.",
             "With one-hot coding, the test per account finds that Pop moves away from its start songs "
             f"({p('r03_one_hot', '1', 'account_test')}), the test per position does not "
             f"({p('r03_one_hot', '1')}). No other definition shows this, so it is not taken as a result.")]),
        ("head", "Songs that appear in several genres"),
        ("figure", "genre_overlap", 0.66, "Every column is a combination of genres; the bar counts the songs that appear in "
                                          "exactly these genres."),
        ("text", f"Of {info['songs']} songs, {overlap['songs_in_several_genres']} ({100 * overlap['share_in_several_genres']:.1f} %) "
                 "appear after start songs of different genres. Pop, Urban, Electronic and Rock share songs in many "
                 "combinations; Roots, Jazz & Classical shares none."),
        ("head", "What changed since the report of the course"),
        ("findings", [
            ("The trend in Electronic is no longer a result;", "see page 1. All numbers of the report's table are "
             f"reproduced; only the p-value in its text, 0.0020, was the standard error of the slope "
             f"({p('r01_ten_features', '3')})."),
            ("The drift never used principal components.", "The report calls them the basis of the analysis, but the code "
             "computes the distance from the ten features. Its formula for key and mode is not the one in the code "
             "either. Both variants are now check runs."),
            ("Fewer songs are shared between genres.", f"The report says 21.02 % of all songs. This is the mean of the five "
             f"shares per genre; of all songs it is {100 * overlap['share_in_several_genres']:.1f} %."),
            ("One account was removed by mistake.", "It shares one song with the account it was taken for; real copies share "
             "48 to 50. The main result keeps the 79 accounts of the report. With 80, the test per account misses "
             f"the limit in Electronic ({p('r04_80_accounts', '3', 'account_test')}); nothing else changes."),
        ]),
        ("head", "Limits"),
        ("text", "Every genre has one pair of start songs, so genre and start songs cannot be separated. "
                 f"{start_songs} have no audio features; one half of the reference is then a typical song of the "
                 "genre. The order of the songs comes from the times of playing and is not guaranteed. Songs were "
                 f"played for {info['seconds_between_songs']['median']:.0f} seconds (median), so Spotify learned little about "
                 "the accounts. Several accounts belong to the same participant."),
    ]


# ---------------------------------------------------------------- question 2

def user_personalization():
    runs, info = load("02_user_personalization")
    drift, shared = runs["r01_drift"].metrics, runs["r02_shared_songs"].metrics
    recorded, limit = shared["recorded"], drift["limit"]
    near, later = recorded["within_a_day"], recorded["later"]
    factors, songs, differences = drift["factors"], shared["factors"], drift["differences"]
    largest = {"gender": "M - F", "age": max(("40 - 20", "60 - 20", "60 - 40"),
                                             key=lambda pair: abs(differences[pair]["difference"]))}

    def interval(low, high, digits):
        return f"{number(low, digits)} to {number(high, digits)}"

    def drift_row(name, factor):
        pair = differences[largest[factor]]
        means = ", ".join(f"{level}: {number(mean, 2)}" for level, mean in factors[factor]["means"].items())
        return [name, means, f"{signed(pair['difference'], 3)} ({largest[factor].replace('-', '−')})",
                interval(pair["low"], pair["high"], 3), p_cell(factors[factor]["p"])]

    def song_row(name, factor):
        values = songs[factor]
        return [name, f"same: {100 * values['same']:.1f} %, different: {100 * values['different']:.1f} %",
                f"{signed(100 * values['difference'], 1)} points",
                interval(100 * values["permuted_low"], 100 * values["permuted_high"], 1), p_cell(values["p"])]

    def p_pair(label):
        values = runs[label].metrics["factors"]
        return f"gender {p_text(values['gender']['p'])}, age {p_text(values['age']['p'])}"

    largest_gender = max(abs(differences["M - F"][end]) for end in ("low", "high"))
    largest_age = max(abs(pair[end]) for name, pair in differences.items() if name != "M - F" for end in ("low", "high"))
    mean = sum(factors["age"]["means"].values()) / 3
    return [
        ("title", "Decoding Spotify: The Effect of Gender and Age", AUTHOR),
        ("head", "Question"),
        ("text", "Does Spotify recommend other songs to a woman of 20 than to a man of 60, if both start with the same songs? "
                 "In a course experiment, new accounts with a given gender and age played two start songs of one genre and "
                 "then 50 songs that Spotify recommended. **Hypothesis:** gender and age of the account change the "
                 "recommended songs. Two measures: the drift, which is the distance of the songs to the start songs in "
                 "their audio features, and the share of songs that two playlists have in common. This gives four tests, "
                 f"each with the limit p < {limit:g} (0.05, divided by four). They were written before they were applied; only "
                 "the mean drift per group was known."),
        ("head", "Setup"),
        ("setup", ("Data", data_rows(info, runs["r01_drift"])), ("Method", [
            ("Drift", "Euclidean distance of the ten features to the mean of the start songs, plus the share of key and mode "
                      "that differ; one mean per account"),
            ("Test of the drift", "analysis of variance with genre, gender and age (type II)"),
            ("Shared songs", f"{shared['pairs']} pairs of accounts with the same start songs: songs in both playlists, divided by "
                             "songs in at least one"),
            ("Test of the shared songs", "are pairs of the same group more similar? 10,000 random permutations of the labels, "
                                         "only among accounts with the same genre and the same value of the other factor")])),
        ("head", "Results"),
        ("table", ["Measure and factor", "Groups", "Difference", "Range", "p"],
         [drift_row("Mean drift, gender", "gender"), drift_row("Mean drift, age", "age"),
          song_row("Shared songs, gender", "gender"), song_row("Shared songs, age", "age")], None),
        ("note", "Difference: between groups (age: the largest one, adjusted for the genre and the gender), or between pairs of the "
                 "same and of different groups. Range: 95 % confidence interval of the difference (drift), or 95 % of the "
                 "differences with shuffled labels (shared songs)."),
        ("figure", "groups", 0.72, "Mean drift of every account, relative to the mean of its genre."),
        ("head", "Findings"),
        ("findings", [
            ("Neither gender nor age changes the drift visibly.",
             f"The data also limit how large an effect could be: at most {largest_gender:.2f} between the genders and "
             f"{largest_age:.2f} between two ages, while the mean drift is {mean:.2f}."),
            ("Accounts of the same gender or age do not get more of the same songs.",
             f"Two playlists with the same start songs share {100 * shared['similarity']:.0f} % of their songs on average, whoever the "
             "accounts belong to."),
            ("The start songs matter.",
             f"The mean drift differs between the genres (F = {factors['genre']['f']:.0f}, {p_text(factors['genre']['p'])}). Genre and "
             "start songs cannot be separated, because every genre has one pair of start songs."),
        ]),
        ("page", "Why Accounts of the Same Age Share Fewer Songs", "Not planned: added when the results were known"),
        ("head", "Shared songs"),
        ("figure", "permutations", 0.8, "Observed difference between pairs of the same and of different groups, and the differences "
                                        "with shuffled labels."),
        ("figure", "recording_times", 0.62, "Share of common songs of every pair of accounts, and the time between their recordings."),
        ("table", ["Pairs recorded", "Pairs", "Shared songs", "of different age", "Difference, age", "Difference, gender"],
         [[name, str(values["pairs"]), f"{100 * values['similarity']:.0f} %", str(values["different_age"]),
           f"{signed(100 * values['age_difference'], 1)} points", f"{signed(100 * values['gender_difference'], 1)} points"]
          for name, values in (("within a day", near), ("later", later))], None),
        ("note", "Shared songs: adjusted for the genre. Difference: pairs of the same group minus pairs of different groups."),
        ("head", "Findings"),
        ("findings", [
            ("Accounts of the same age share fewer songs than chance allows.",
             f"The difference is {number(100 * songs['age']['difference'], 1)} points; 95 % of the shuffled labels give "
             f"{interval(100 * songs['age']['permuted_low'], 100 * songs['age']['permuted_high'], 1)}. The planned test only asked whether "
             "they share more."),
            ("The time of the recording is the likely reason.",
             f"Playlists recorded within a day of each other share {100 * near['similarity']:.0f} % of their songs, others "
             f"{100 * later['similarity']:.0f} %. Of these {near['pairs']} close pairs, {near['different_age']} have different ages, probably "
             "because one participant recorded several accounts in a row and gave them different ages. Among the later "
             f"pairs, the difference is only {number(100 * later['age_difference'], 1)} points. The data cannot tell the "
             "date and the participant apart."),
            ("The checks agree.",
             f"With 80 accounts, one of which was removed by mistake in the course, the drift gives {p_pair('r03_drift_80_accounts')} and "
             f"the shared songs {p_pair('r04_shared_songs_80_accounts')}. With measured audio features only, the drift gives "
             f"{p_pair('r05_drift_measured_songs')}."),
        ]),
        ("head", "What changed since the report of the course"),
        ("text", "The slides asked this question and the experiment varied gender and age, but the report did not test them. This "
                 "analysis is new."),
        ("head", "Limits"),
        ("text", "The accounts were new, and songs were played for "
                 f"{info['seconds_between_songs']['median']:.0f} seconds (median). Spotify knew little more about them than gender, "
                 "age and the start songs; what it does with a long listening history is another question. There are only "
                 f"{info['accounts_per_condition']['min']} to {info['accounts_per_condition']['max']} accounts per combination of gender, age "
                 "and genre, too few to see effects in single genres. Several accounts belong to the same participant, so they are not "
                 "fully independent."),
    ]


REPORTS = {"01_first_song_effect": first_song_effect, "02_user_personalization": user_personalization}


# ---------------------------------------------------------------- LaTeX

def tex(text):
    """Plain text with **bold** -> LaTeX."""
    text = text.replace("&", r"\&").replace("_", r"\_")
    text = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", text)
    for old, new in {" %": r"\,\%", "·": r"\textperiodcentered{}", " = ": "~=~", " < ": "~$<$~", "< ": "$<$~", " > ": "~$>$~",
                     "−": "$-$", "↓": r"$\downarrow$", "↑": r"$\uparrow$", "“": "``", "”": "''"}.items():
        text = text.replace(old, new)
    return text


def tex_bold(text):
    return rf"\textbf{{\color{{accent}}{tex(text)}}}"


def tex_lines(rows):
    return "\n".join(" & ".join(tex(cell) for cell in row) + r" \\" for row in rows)


class Latex:
    """One function per block."""

    @staticmethod
    def title(title, subtitle):
        return rf"{{\LARGE\bfseries\color{{accent}} {tex(title)}}}\par\vspace{{2pt}}" + "\n" + rf"{{\small {tex(subtitle)}}}\par"

    @staticmethod
    def page(title, subtitle):
        return "\\newpage\n" + Latex.title(title, subtitle)

    @staticmethod
    def head(title):
        return rf"\head{{{tex(title)}}}"

    @staticmethod
    def text(text):
        return rf"{{\small {tex(text)}\par}}"

    @staticmethod
    def note(text):
        return rf"\vspace{{2pt}}{{\footnotesize {tex(text)}\par}}\vspace{{3pt}}"

    @staticmethod
    def findings(pairs):
        return "{\\small " + "\\par\\vspace{2pt}\n".join(f"{tex_bold(title)} {tex(text)}" for title, text in pairs) + "\\par}"

    @staticmethod
    def setup(*tables):
        return "{\\footnotesize\n" + "\\hfill\n".join(rf"""\begin{{minipage}}[t]{{0.485\linewidth}}
\begin{{tabularx}}{{\linewidth}}[t]{{@{{}}>{{\raggedright\arraybackslash}}p{{1.75cm}}L@{{}}}}
\multicolumn{{2}}{{@{{}}l}}{{{tex_bold(title)}}} \\
\midrule
{tex_lines(rows)}
\bottomrule
\end{{tabularx}}
\end{{minipage}}""" for title, rows in tables) + "\\par}"

    @staticmethod
    def table(header, rows, groups):
        top = ""
        if groups:
            cells, rules, column = [], [], 1
            for name, width in groups:
                cells.append(rf"\multicolumn{{{width}}}{{c}}{{{tex_bold(name)}}}" if name else "")
                if name:
                    rules.append(rf"\cmidrule(lr){{{column}-{column + width - 1}}}")
                column += width
            top = " & ".join(cells) + " \\\\\n" + "".join(rules) + "\n"
        return rf"""\vspace{{3pt}}{{\footnotesize\setlength{{\tabcolsep}}{{3.5pt}}
\begin{{tabular*}}{{\linewidth}}{{@{{\extracolsep{{\fill}}}}l{"r" * (len(header) - 1)}@{{}}}}
{top}{" & ".join(tex_bold(cell) for cell in header)} \\
\midrule
{tex_lines(rows)}
\bottomrule
\end{{tabular*}}\par}}"""

    @staticmethod
    def figure(name, width, caption):
        return (rf"{{\centering\vspace{{3pt}}\includegraphics[width={width}\linewidth]{{{FIGURES}/{name}.png}}\par"
                rf"\vspace{{1pt}}{{\footnotesize {tex(caption)}}}\par}}")


def render(writer, report):
    return [getattr(writer, kind)(*arguments) for kind, *arguments in report]


def latex(name, report):
    return "\n\n".join([f"% Source of {name}_report.pdf, made by scripts/make_report.py: change it there.\n{PREAMBLE}",
                        r"\begin{document}", *render(Latex, report), r"\end{document}"]) + "\n"


# ---------------------------------------------------------------- Markdown

class Markdown:
    """One function per block."""

    @staticmethod
    def title(title, subtitle):
        return f"# {title}\n\n{subtitle}"

    @staticmethod
    def page(title, subtitle):
        return f"# {title}\n\n{subtitle}"

    @staticmethod
    def head(title):
        return f"## {title}"

    @staticmethod
    def text(text):
        return text

    note = text

    @staticmethod
    def findings(pairs):
        return "\n\n".join(f"**{title}** {text}" for title, text in pairs)

    @staticmethod
    def rows(header, align, rows):
        return "\n".join("| " + " | ".join(line) + " |" for line in (header, align, *rows))

    @staticmethod
    def setup(*tables):
        return "\n\n".join(Markdown.rows([title, ""], ["---", "---"], rows) for title, rows in tables)

    @staticmethod
    def table(header, rows, groups):
        if groups:   # Markdown tables have one header row
            names = [name for name, width in groups for _ in range(width)]
            header = [f"{cell} ({name[0].lower()}{name[1:]})" if name and header.count(cell) > 1 else cell
                      for cell, name in zip(header, names, strict=True)]
        return Markdown.rows(header, ["---", *["---:"] * (len(header) - 1)], rows)

    @staticmethod
    def figure(name, width, caption):
        return f"![{caption}]({FIGURES}/{name}.png)\n\n{caption}"


def markdown(name, report):
    first, *others = render(Markdown, report)
    return "\n\n".join([first, f"PDF: [{name}_report.pdf]({name}_report.pdf). Made by `scripts/make_report.py`.",
                        *others]) + "\n"


def main():
    for name, collect in REPORTS.items():
        report, folder = collect(), OUT_DIR / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{name}_report.tex").write_text(latex(name, report))
        (folder / f"{name}_report.md").write_text(markdown(name, report))
    if shutil.which("pdflatex") is None:
        raise SystemExit("pdflatex not found: .tex and .md are written, but no PDF")
    for name in REPORTS:
        folder, file = OUT_DIR / name, f"{name}_report"
        done = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{file}.tex"],
                              cwd=folder, capture_output=True, text=True, errors="replace")
        if done.returncode:
            raise SystemExit(done.stdout[-2000:])
        for ending in ("aux", "log"):
            (folder / f"{file}.{ending}").unlink()
        for line in done.stdout.splitlines():
            if "Overfull" in line or "Warning" in line or "Output written" in line:
                print(line)


if __name__ == "__main__":
    main()
