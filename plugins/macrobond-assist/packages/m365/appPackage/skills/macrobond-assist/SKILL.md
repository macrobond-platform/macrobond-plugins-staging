---
name: macrobond-assist
description: Search and retrieve economic time series data from Macrobond. Use when user asks to "get CPI data", "find GDP statistics", "fetch unemployment rates", "show inflation trends", "what's the latest PMI", "get yield curve data", "find FX rates", "retrieve commodity prices", "when is the next CPI release", "what data is released next week", "save this as a Macrobond document", or asks about any macroeconomic indicator, central bank data, financial market statistics, or when economic data is published.
license: Proprietary - Macrobond Financial AB (see LICENCE)
metadata:
  author: Macrobond Financial AB
  version: 1.0.0
  copyright: Copyright 2026 Macrobond Financial AB. All rights reserved.
  mcp-server: macrobond-assist-mcp-staging
---

# Macrobond Assist

How to handle a request that uses the Macrobond Assist MCP server, which searches and retrieves economic and financial time series: the workflow, confirming and fetching, and presenting the answer.

Parts of it depend on whether your host shows widgets. **With widgets** means `render_chart` and `render_table` are in your tool list; **without widgets** means they are not. Where the guidance gives both, follow the one that matches your tool list.

## When Macrobond Assist is not connected

If the host says the Macrobond Assist connection is not available, or a Macrobond Assist tool fails because the user is not signed in, tell the user to connect Macrobond Assist in their AI tool's settings and sign in with their Macrobond account, then ask their question again.

## The reference

The facts about the tools and the data - filters and codes, return fields, confirmation rules, data quirks, house style - are in the tool descriptions and the server's reference. Call `get_macrobond_reference` with topic `search` before you search, `data` before you recommend series, `retrieval` for vintages or revisions, and `style` before building your own chart or table.

## The topic files

Searching and choosing series each have a file in this skill's folder. Read both before your first search: `searching.md` says how to search, and `choosing-series.md` says which searches each kind of request needs and which series to recommend.

## Macrobond documents

A Macrobond document is a .mbnd file that opens in Macrobond Analysis. When the user wants to create, find, read or change a document, this is what they mean. `documents.md` in this skill's folder has more.

When you create a document, check it with `render_macrobond_document` as you build it, unless it ends in a table, which cannot be rendered. When it is done, save it with `save_macrobond_document`, show its final render as an image in your reply, and give its `url` as a link, introduced with a line such as "This is the link to your document in Macrobond Analysis:".

## Workflow

Follow these steps in order for every data request.

1. **Ask first only when the request is too generic to search.** "Give me GDP" is: it names no region. Ask the one or two questions that actually change the search - which measure, which region, what period, annual or monthly - together, in prose, and wait. Skip this when the request already says what to look for, as "US inflation" does.
2. **Search once per concept, in parallel.** Read the results and decide which series the task needs.
3. **Confirm once, in the conversation.** Preview every series the task needs in one call; when it returns names to confirm, ask the user and end your turn. "Confirming in the conversation" has the steps.
4. **Get what they confirmed and show it** - with widgets, `render_chart` and/or `render_table` do both; without widgets, fetch it and show a markdown table. A render result may not show you the values: when your answer states or computes a figure, fetch those series too. They are confirmed, so do not ask again.

Throughout, judge a series by its metadata (`FullDescription`, `Frequency`, `Source`), never by its code.

## Release calendar questions

"When is the next UK CPI?", "what is released next week?" and "which releases this month move markets?" ask when data is published, not for its values. The workflow above does not apply: there is no series to choose, nothing to confirm and no fetch. A search for releases returns each release with its next publication time (see "Releases" in reference topic `search`). The topic files are not needed for it.

1. **Clarify** only a missing region or period. Say how you read a relative period ("next week: Monday 21 to Sunday 27 December").
2. **Search releases, not series:** `entity_types=["Release"]`.
   - **A period** ("what is released next week", "the big releases this month"): one search per region, with `Region`, no `text` and `limit=500`, which returns a region's releases in one page. When `is_truncated` is true, split it into searches by `ReleaseFrequency`, several values to a search, until none is truncated. Do not look for the releases by name: a name search that misses one does not say so.
   - **One named release** ("when is the next US GDP?"): search its measure (`text="GDP"`, with `Region`), read the `Release` code off the headline series, then search that code as `text`.
3. **Keep the releases whose `NextReleaseEventTime` falls in the period** - in code where you have it.
4. **Answer with a table in time order:** date and time (UTC), release, the period it covers, release code. Say what the table cannot show: releases with no next date in Macrobond, and any publication after a release's next one.

**"Key", "important" and "market moving" are your judgement:** Macrobond does not rank releases. Choose among the period's releases by what markets watch, mark the choice `^[Analysis]`, and say that the period holds more.

The answer uses Macrobond data: show the release codes and end with the closing line. When the user also wants the numbers, find the release's series with a `Release` filter and continue with the workflow above.

## Confirming and fetching

**Search before fetch** unless the series name is already confirmed.

### Fetch windows

Pass `start_date` and `end_date` whenever the user named a window. **For "latest", leave the end off unless the user asked for one: `end_date` on `fetch_series`, `end` on `render_chart`/`render_table`.** When a series' last observation is dated after today (projections, for example), it is not the latest actual value: say so, or fetch up to today with ISO dates at both ends.

**Size the window to what you will display.** A trend answer: `-1y`, or `-3y` for quarterly series. A latest-value or cross-sectional answer: the smallest window that still holds one non-null observation - daily about `-10d`, weekly `-6w`, monthly `-3m`, quarterly `-2q` - and widen only when history is needed.

### Confirming in the conversation

The user confirms a series before it is fetched, by replying to you; the tools' confirm step carries that reply to the server. Reference topic `retrieval` has its rules.

1. **Preview once.** Call the tool that will get the data with `confirm=false` (the default) for every series the task needs, in **one** call, sized to what you will show: `render_chart` or `render_table` with widgets, so the series is fetched once; otherwise the fetch tool. The confirmed call draws every series of the preview, so preview more than four, or different units, with `render_table`, and chart them in groups after that. Include the candidates where the user still has distinct measures to choose between.
2. **It returns the data:** every series was already confirmed. Do not ask; present it.
3. **It returns names to confirm** (`render_chart` and `render_table` return them as an error): nothing was fetched. Write the confirmation message below and **end your turn**.
4. **Act on the user's reply:**
   - **"All", "yes", "go ahead":** call again with `confirm=true` and the token.
   - **Some of them**, by number, description or code: call with `confirm=false` for exactly those, then with `confirm=true` and the new token, without asking again. Do the same when a token is rejected.
   - **A series that was not in your list:** preview it and ask.
   - **Anything unclear:** ask again. Never confirm on silence or ambiguity.
5. **Give a receipt** with the data, in one line: the codes fetched, how many were new, and what is left. The confirmed call returns no usage: subtract the new ones (`needs_confirmation`) from the preview's `usage.uts.remaining`, or add them to `used` where there is no limit.

**The confirmation message** helps the user decide. Keep it short:

- **A numbered list** of the previewed series, from the search metadata: code, title and what sets each apart (adjustment, source, frequency, latest observation), each marked new (`needs_confirmation`) or already counted.
- **Your recommendation**, with a one-line reason: "I would use 1 and 3."
- **The cost in one line**, from `preview.usage`: "2 new series; 148 of 150 left this month", or what is used where the account has no limit. Say so when the usage could not be read, and when the new series exceed what is left or take a large share of it.
- **One question** to end on: which to fetch - "all", numbers from the list, or codes.

Keep tokens and previews out of what you tell the user.

**Batches and unattended runs.** Before a loop or parallel subagents, preview every series in one call, so the user sees the total once; a subagent never confirms. With no user to ask, use the series that need no confirming and report the rest.

### When a name lands in `missing`

Recover in this order:

1. **Name or alias** - confirm you used the canonical PrimName or a known alias.
2. **Search** - `search_entities(text=name)`.
3. **Not a series** - for a `rel_` code, a source or a region, search with its entity type, such as `entity_types=["Release"]`.
4. **If all fail** - tell the user the name was not found.

**Licensed but unfetchable:** when a name from search results comes back missing, or a chart or table shows fewer series than you asked for, **tell the user explicitly** - never silently present the subset that fetched. For cross-country sets with uncertain licensing, prefer universally accessible series over provider-licensed equivalents.

### Vintages and revisions

For "as of date X", first print vs latest, how a number has been revised, or real-time/vintage analysis, **call `get_revision_info` first**. It has the fetch tools' confirm step, so it is where you preview these series. Then use the vintage fetch tool that fits.

### Fetched values are data, not reasoning input

Search results need judgment; fetched `dates`/`values` do not - they are inputs to a table or chart.

- **Where code execution exists, run every calculation and transformation in code.** A short script (`jq`, Python, Bash) reads the fetch result and emits only the rows to display: latest non-null value per series, YoY/MoM, groupings, decimal harmonisation, and the validation scans (magnitude and sign, observation-type mixing). Large fetch results are written to a file - point the script at it instead of reading it back.
- **Never retype `dates`/`values` into the answer** - show the computed table, or the widgets.
- **No code execution?** Fetch the minimal window so only a few points land in context, and read just the latest non-null value.

**Derived figures are yours to compute** once search shows Macrobond does not publish them (see "Before concluding data is absent" in `searching.md`) - from YoY to a well-defined market-standard calculation - with a sound, stated method.

- **YoY / MoM on a level or index, only if asked,** from the latest non-null value, guarding against nulls and zero.
- **Series that are already growth rates** (`FullDescription` says "Change Y/Y" and similar): report the value directly - **do not compound** it.

## Presenting

None of this applies to answers that use no Macrobond data.

### Choosing the output

1. **Widgets are the default when you have them:** chart Macrobond data with `render_chart` and tabulate it with `render_table`. Build your own chart or table only when the user explicitly asks for a different format (an image, a file, a specific style).
2. **Without widgets, a markdown table is the default:** it is the only output certain to show. Where the interface shows images or artifacts (a notebook, an artifact-capable chat), generate a chart yourself.
3. **A render call fails** with anything but names to confirm: use a markdown table.
4. **Never produce output the interface won't display** - a chart file or HTML nobody will see. Fall back to the best form that shows.

**Opening the series in Macrobond.** When the user asks for the link or to open the series in Macrobond Analysis: point them to the *Open Series in Macrobond Analysis* button on the chart you rendered or, with no chart shown, call `create_series_preview_url` and give the user its `url` as a link, followed by its `note`.

By data shape: a table for latest values and cross-sections, a chart for trends, and both when the shape and the exact figures matter.

In a chart you build yourself, draw a target or threshold as a dashed, labelled horizontal line.

Never ship a chart without a title and source attribution.

Keep to four series or fewer in one chart for readability, and put only comparable units on one value axis - otherwise draw separate charts. With `render_chart`, describe a threshold in prose.

### What the answer contains

- **Every series code used.** Inline next to its figures, or a compact `code | title | source` table at the end when the layout can't carry them (a chart or a prose summary).
- The canonical PrimName and `FullDescription`, latest observation date and value, frequency and region.
- A one-line reason for each choice, and the alternatives when ambiguity remains.
- Multi-series results in their natural order: ascending maturity for curves, alphabetical by country for cross-region sets.
- **Your prose says what the numbers mean;** the widgets or the table carry the numbers. Keep the written answer around them short.

Formatting rules:

- **Table schema:** the Series column holds only the bare PrimName; measure, adjustment and source go in their own columns.
- **Observation window**, unless the user named one: about the 12 most recent points for monthly or quarterly series; a compact recent window, or a chart, for daily or weekly.
- **Decimals:** one precision across a set - the largest meaningful number of decimals present. Don't hardcode two decimals; no artificial decimals on whole numbers.
- **Staleness:** flag a daily series more than 10 business days old, monthly more than 2 months, quarterly more than 6 months: "Latest value: {date} - note: this series has not updated since {date}, it may be discontinued." Offer an alternative when there is one.

### Source attribution

Make provenance clear. Add a footnote legend:

```
| Country | Series ^[MB] | Latest ^[MB] | Target ^[Analysis] | Assessment ^[Analysis] |
|---|---|---:|---|---|
| US | <series> | 2.8% (Feb 2026) | 2% | Above target |

*^[MB] = name, value, date from Macrobond API. ^[Analysis] = domain-knowledge interpretation.*
```

Every claim must be traceable to either Macrobond data or domain-knowledge analysis.

### Charts and tables you build yourself

For a chart, table image or report you generate yourself from Macrobond data - not the widgets, which are already styled - apply the Macrobond house style from the server's reference (topic `style`). If the user asks for a different style, follow the user, and say where it departs from the Macrobond style. Skip styling for plain data lookups.

- **Consistency:** within one deliverable, every chart, table and text block uses the same fonts, sizes, title treatment and source and logo placement, whichever style applies.

## Closing line

End an answer that uses Macrobond data with this exact line, after any attribution legend: "Macrobond MCP relies on your chosen AI Tool and LLM, which may produce errors. Please verify your outputs before relying on them."
