"""Interactive charts that render the existing GameLens analysis results."""

import altair as alt

TEAL = "#54E6C1"
BLUE = "#80AFFF"
GOLD = "#FFC978"


def distribution_chart(data):
    bins = data["bins"]
    scores = data["statistics"]
    largest = max(row["count"] for row in bins)
    points = [
        {**row, "Start": row["lower"] - 0.5, "End": row["upper"] + 0.5,
         "Score range": f"{row['lower']}–{row['upper']}", "Most frequent": row["count"] == largest}
        for row in bins
    ]
    score_scale = alt.Scale(domain=[0, 101], nice=False)
    x = alt.X("Start:Q", title="Metascore", scale=score_scale)
    bars = alt.Chart(alt.Data(values=points)).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=x, x2="End:Q", y=alt.Y("count:Q", title="Scored games", scale=alt.Scale(zero=True)),
        y2=alt.Y2(datum=0),
        color=alt.condition("datum['Most frequent']", alt.value(TEAL), alt.value(BLUE)),
        tooltip=[alt.Tooltip("Score range:N"), alt.Tooltip("count:Q", title="Scored games", format=",")],
    )
    markers = alt.Chart(alt.Data(values=[
        {"Score": scores["mean"], "Statistic": "Mean"},
        {"Score": scores["median"], "Statistic": "Median"},
    ])).mark_rule(strokeDash=[5, 3], strokeWidth=2).encode(
        x=alt.X("Score:Q", scale=score_scale, title="Metascore"),
        color=alt.Color("Statistic:N", scale=alt.Scale(domain=["Mean", "Median"], range=[GOLD, "#BD9DFC"])),
        tooltip=[alt.Tooltip("Statistic:N"), alt.Tooltip("Score:Q", format=".2f")],
    )
    return (bars + markers).properties(height=222).configure_view(stroke=None).configure_axis(gridOpacity=0.2)


def release_chart(data):
    counts = data["counts"]
    tooltip = [alt.Tooltip("release_year:Q", title="Release year", format="d"),
               alt.Tooltip("game_count:Q", title="Catalog records", format=","),
               alt.Tooltip("Year status:N")]
    points = [{**row, "Year status": "Separate observation · coverage unverified" if row["separate_observation"] else "Historical source records"}
              for row in counts]
    years = [row["release_year"] for row in counts]
    base = alt.Chart(alt.Data(values=points)).encode(
        x=alt.X("release_year:Q", title="Release year",
                scale=alt.Scale(domain=[min(years) - 0.7, max(years) + 0.7], nice=False, zero=False),
                axis=alt.Axis(format="d", tickMinStep=1)),
        y=alt.Y("game_count:Q", title="Catalog records", scale=alt.Scale(padding=8)),
    )
    historical = base.transform_filter(~alt.datum.separate_observation)
    line = historical.mark_line(color=TEAL, strokeWidth=3)
    dots = historical.mark_circle(color=TEAL, size=55).encode(tooltip=tooltip)
    separate = base.transform_filter(alt.datum.separate_observation).mark_point(
        color=GOLD, filled=True, size=110, shape="diamond"
    ).encode(tooltip=tooltip)
    zoom = alt.selection_interval(bind="scales", encodings=["x"], name="release_zoom")
    return (line + dots + separate).add_params(zoom).properties(height=222).configure_view(stroke=None).configure_axis(gridOpacity=0.2)


def ranking_chart(games, offset=0):
    # AppIDs disambiguate same-title editions while the visible labels stay readable.
    labels = [f"{rank}. {game['name']}" for rank, game in enumerate(games, offset + 1)]
    points = [{"Game": label, "AppID": game["appid"], "Metascore": game["metascore"],
               "Year": game["release_year"], "Genres": ", ".join(game["full_genres"])}
              for label, game in zip(labels, games)]
    base = alt.Chart(alt.Data(values=points)).encode(
        y=alt.Y("Game:N", sort=labels, title=None, axis=alt.Axis(labelLimit=240, labelOverlap=False)),
        x=alt.X("Metascore:Q", scale=alt.Scale(domain=[0, 100], nice=False), title="Critic Metascore",
                axis=alt.Axis(values=[0, 20, 40, 60, 80, 100])),
        tooltip=[alt.Tooltip("Game:N"), alt.Tooltip("AppID:Q", format="d"), alt.Tooltip("Metascore:Q"),
                 alt.Tooltip("Year:Q", format="d"), alt.Tooltip("Genres:N")],
    )
    bars = base.mark_bar(color=TEAL, cornerRadiusTopRight=3, cornerRadiusBottomRight=3)
    # Keep exact values visible whenever there is space, with tooltips for every score.
    labels_layer = base.mark_text(align="right", dx=-6, color="#0C1220", fontWeight=700).encode(
        text=alt.Text("Metascore:Q", format="d"),
    ).transform_filter(alt.datum.Metascore >= 15)
    small_labels = base.mark_text(align="left", dx=6, color="#EDF2FA", fontWeight=700).encode(
        text=alt.Text("Metascore:Q", format="d"),
    ).transform_filter(alt.datum.Metascore < 15)
    return (bars + labels_layer + small_labels).properties(height=max(215, 34 * len(games))).configure_view(
        stroke=None
    ).configure_axis(gridOpacity=0.2)


def genre_chart(groups):
    labels = [f"{row['genre']} (n={row['scored_games']:,})" for row in groups]
    values = [{"Genre": label, "Statistic": kind, "Score": row[kind.lower()], "Scored games": row["scored_games"]}
              for label, row in zip(labels, groups) for kind in ("Mean", "Median")]
    scores = [point["Score"] for point in values]
    scale = alt.Scale(domain=[max(0, min(scores) - 4), min(100, max(scores) + 4)], zero=False, nice=False)
    y = alt.Y("Genre:N", sort=labels, title=None, axis=alt.Axis(labelLimit=170, labelOverlap=False))
    connections = alt.Chart(alt.Data(values=[
        {"Genre": label, "Mean": row["mean"], "Median": row["median"]} for label, row in zip(labels, groups)
    ])).mark_rule(color="#44546E", strokeWidth=3).encode(
        x=alt.X("Mean:Q", scale=scale, title="Metascore (detail scale)"), x2="Median:Q", y=y,
    )
    dots = alt.Chart(alt.Data(values=values)).mark_point(filled=True, size=115, opacity=0.94).encode(
        y=y, x=alt.X("Score:Q", title="Metascore (detail scale)", scale=scale),
        color=alt.Color("Statistic:N", scale=alt.Scale(domain=["Mean", "Median"], range=[TEAL, GOLD])),
        shape="Statistic:N",
        tooltip=[alt.Tooltip("Genre:N"), alt.Tooltip("Statistic:N"), alt.Tooltip("Score:Q", format=".2f"),
                 alt.Tooltip("Scored games:Q", format=",")],
    )
    return (connections + dots).properties(height=max(188, 26 * len(groups))).configure_view(
        stroke=None
    ).configure_axis(gridOpacity=0.2)
