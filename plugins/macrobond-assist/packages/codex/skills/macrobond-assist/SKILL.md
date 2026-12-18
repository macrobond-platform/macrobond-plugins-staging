---
name: macrobond-assist
description: Search and retrieve economic time series data from Macrobond. Use when user asks to "get CPI data", "find GDP statistics", "fetch unemployment rates", "show inflation trends", "what's the latest PMI", "get yield curve data", "find FX rates", "retrieve commodity prices", "when is the next CPI release", "what data is released next week", or asks about any macroeconomic indicator, central bank data, financial market statistics, or when economic data is published.
license: Proprietary - Macrobond Financial AB (see LICENCE)
metadata:
  author: Macrobond Financial AB
  version: 1.0.0
  copyright: Copyright 2026 Macrobond Financial AB. All rights reserved.
  mcp-server: macrobond-assist-mcp-staging
---

# Macrobond Assist

How to handle a request that uses the Macrobond Assist MCP server, which searches and retrieves economic and financial time series: the workflow, confirming and fetching, and presenting the answer.

Parts of it depend on whether your host shows widgets. **With widgets** means `render_series_picker`, `render_chart` and `render_table` are in your tool list; **without widgets** means they are not. Where the guidance gives both, follow the one that matches your tool list.

## When Macrobond Assist is not connected

If the host says the Macrobond Assist connection is not available, or a Macrobond Assist tool fails because the user is not signed in, tell the user to connect Macrobond Assist in their AI tool's settings and sign in with their Macrobond account, then ask their question again.

## The reference

The facts about the tools and the data - filters and codes, return fields, confirmation rules, data quirks, house style - are in the server's reference. When `get_macrobond_reference` is in your tool list, call it with topic `search` before you search, `data` before you recommend series, `retrieval` for vintages or revisions, and `style` before building your own chart or table.

## The topic files

Searching and choosing series each have a file in this skill's folder. Read both before your first search: `searching.md` says how to search, and `choosing-series.md` says which searches each kind of request needs and which series to recommend.

## Macrobond documents

A Macrobond document is a .mbnd file that opens in Macrobond Analysis. When the user wants to create, find, read or change a document, this is what they mean. The tools that handle them are `list_macrobond_documents`, `search_macrobond_documents`, `read_macrobond_document`, `get_macrobond_document_schema`, `render_macrobond_document` and `save_macrobond_document`. `documents.md` in this skill's folder has more.

When you create a document, check it with `render_macrobond_document` as you build it. When it is done, save it with `save_macrobond_document`, show its final render as an image in your reply, and give its `url` as a link, introduced with a line such as "This is the link to your document in Macrobond Analysis:".

## Workflow

Follow these steps in order for every data request.

1. **Clarify before searching.** Unless the request names measure and region, ask the one or two questions that actually change the search - which measure, which region, what period, annual or monthly. "Give me GDP", for example, names no region: ask before searching. Ask them together, in prose, and wait - don't guess your way into a search whose results you then have to walk back.
2. **Search once per concept, in parallel:** 1-3 keywords in `text`, country/frequency/source in `must_have_values`. Read the results; with widgets, do not list them.
3. **Let the user choose.** With widgets, open exactly one `render_series_picker` with the `search_id`(s) and the names you recommend; their submit confirms those series. Without widgets, show your shortlist as a markdown table, ask, then use the fetch tools' `confirm=false` / `confirm=true` steps.
4. **Fetch what they chose, then show it** - with widgets, the picker charts and tabulates a submitted selection itself, so call `render_chart` and/or `render_table` only for what it has not shown; without widgets, as a markdown table. Do not retype fetched numbers in prose.

Throughout:

- Judge a series by its metadata (`FullDescription`, `Frequency`, `Source`), never by its code.
- In answers that use Macrobond data, show the series codes used and end with the closing line below.

## Release calendar questions

"When is the next UK CPI?", "what is released next week?" and "which releases this month move markets?" ask when data is published, not for its values. The workflow above does not apply: there is no series to choose, no picker and no fetch. A search for releases returns each release with its next publication time (see "Releases" in reference topic `search`). The topic files are not needed for it.

1. **Clarify** only a missing region or period. Say how you read a relative period ("next week: Monday 21 to Sunday 27 December").
2. **Search releases, not series:** `entity_types=["Release"]`.
   - **A period** ("what is released next week", "the big releases this month"): one search per region, with `Region`, no `text` and `limit=500`, which returns a region's releases in one page. When `is_truncated` is true, split it into searches by `ReleaseFrequency`, several values to a search, until none is truncated. Do not look for the releases by name: a release's name is often not the market's name for it, and a name search that misses one does not say so.
   - **One named release** ("when is the next US GDP?"): find the series as usual, read its `Release` code off the hit, then search that code as `text`.
3. **Keep the releases whose `NextReleaseEventTime` falls in the period** - in code where you have it.
4. **Answer with a table in time order:** date and time (UTC), release, the period it covers, release code. Say what the table cannot show: releases with no next date in Macrobond, and any publication after a release's next one.

**"Key", "important" and "market moving" are your judgement:** Macrobond does not rank releases. Choose among the period's releases by what markets watch, mark the choice `^[Analysis]`, and say that the period holds more.

The answer uses Macrobond data: show the release codes and end with the closing line. When the user also wants the numbers, find the release's series with a `Release` filter and continue with the workflow above.

## Confirming and fetching

**Search before fetch** unless the series name is already confirmed.

### Fetch windows

Pass `start_date` and `end_date` whenever the user named a window. **For "latest", leave the end off unless the user asked for one: `end_date` on the fetch tools, `end` on `render_chart`/`render_table`.** When a series' last observation is dated after today (projections, for example), it is not the latest actual value: say so, or fetch up to today with ISO dates at both ends.

**Size the window to what you will display.** A trend answer: `start_date="-1y"`. A latest-value or cross-sectional answer: the smallest window that still holds one non-null observation - daily about `-10d`, weekly `-6w`, monthly `-3m`, quarterly `-2q` - and widen only when history is needed. A year of daily data to print one number wastes payload, context and time.

When a fetch lists names that need confirming, confirm those, then retry. With widgets, confirm them through the picker - the `search_id` that found them, with those names in `recommended` (re-run the search if its `search_id` has expired) - then retry after the submit.

### With widgets: the picker

`render_series_picker` is how you present search results at all. Not a markdown list: a list the user cannot act on makes them retype series codes you already have. The picker serves both decisions at once: which measure the user means and which series to fetch. Never print a table of the same series beside it.

1. **Search, then read.** Keep the `search_id` from every search this question needs.
2. **Open exactly one picker** with `render_series_picker(search_id=<one id or a list>, recommended=[names])`. When the answer spans separate searches - CPI and PCE, inflation and unemployment, or one region per search - pass all their ids in this one call; never open one picker per search. Pass the handles, not the rows. When a `search_id` has expired, search again.
   - Include the genuine alternatives in `recommended`, not just your first choice - only resolved recommendations are shown.
   - Recommend nothing only for a "what exists?" question.
3. **The user's submit is the confirmation**, and the picker then charts and tabulates the selection itself: do not draw them again. If their selection comes back as a message, the picker could not show it: fetch those series without asking again and display them (see "Presenting"). If the host cannot deliver it, take the series from their next message.
4. **Fetch confirmed series with `confirm=false` (the default) and no token**, in one batched call sized to what you will show - when the selection came back as a message, or when your answer needs the values.

**Don't ask twice.** A picker submit or an explicit text selection is the confirmation.

### Without widgets: the token steps

1. Show your shortlist as a `code | title | source | latest` table built from the search metadata.
2. Ask the user to reply with their selection or "proceed", and wait for an explicit answer. Never proceed on silence or ambiguity.
3. Call the fetch tool with `confirm=false` for every series they chose, in **one** call, so a single token covers them all.
4. When it returns an `invocation_token`, re-call with `confirm=true` and that exact token, without asking again. If it lapses, has been used, or the list changes, request a new one.

Two moments need a decision from the user: which measure they mean, and which series to fetch. Use the best input this interface offers: a structured choice control (a select or multi-select question) where there is one, plain text as in steps 1 and 2 where there is none. Hosts name these controls differently (an interactive question prompt, a form, buttons); never hard-code one host's tool. Such controls allow only short labels and a few options: lead each option with code and title, and put source and other detail in the option's description or a companion text table. When candidates exceed the control's capacity, state the unambiguous choices in text and spend its slots on the genuine forks. Group related decisions into separate questions (one for the inflation measures, one for the sentiment series, one for the history window). A markdown checkbox or radio table is display only: its boxes cannot capture a choice.

**Don't ask twice.** An explicit text selection is the confirmation.

### When a name lands in `missing`

Recover in this order:

1. **Name or alias** - confirm you used the canonical PrimName or a known alias.
2. **Search** - `search_entities(text=name)`. This is your own lookup: read it; don't open a picker.
3. **Non-series entity** - a `rel_` prefix or an expected Release/Source/Region means `fetch_entities`.
4. **External provider code** - if all fail, tell the user.

**Licensed but unfetchable:** when a name from search results comes back missing, **tell the user explicitly** - never silently present the subset that fetched. For cross-country sets with uncertain licensing, prefer universally accessible series over provider-licensed equivalents.

### Vintages and revisions

For "as of date X", first print vs latest, how a number has been revised, or real-time/vintage analysis, **call `get_revision_info` first**: not every series is revisable. Then use the vintage fetch tools in reference topic `retrieval`; each is a fetch behind the same confirmation.

### Fetched values are data, not reasoning input

Search results need judgment; fetched `dates`/`values` do not - they are inputs to a table or chart. Reading them into context costs tokens and time, and in-context arithmetic across many series is error-prone.

- **Where code execution exists, run every calculation and transformation in code.** A short script (`jq`, Python, Bash) reads the fetch result and emits only the rows to display: latest non-null value per series, YoY/MoM, groupings, decimal harmonisation, and the validation scans (magnitude and sign, observation-type mixing). Large fetch results are written to a file - point the script at it instead of reading it back.
- **Never retype `dates`/`values` into the answer** - show the computed table, or the widgets.
- **No code execution?** Fetch the minimal window so only a few points land in context, and read just the latest non-null value.

**Derived figures are yours to compute** once search shows Macrobond does not publish them (see "Before concluding data is absent" in `searching.md`) - from YoY to a well-defined market-standard calculation - with a sound, stated method.

- **YoY / MoM on a level or index, only if asked:** from the latest non-null value, `YoY = current / value_12_months_earlier - 1` (monthly data) and `MoM = current / previous - 1`, guarding against nulls and zero.
- **Series that are already growth rates** (`FullDescription` says "Change Y/Y" and similar): report the value directly - **do not compound** it.

## Presenting

None of this applies to answers that use no Macrobond data.

### Choosing the output

Match the output to what the interface can actually show, present in the richest form it supports, and make sure it is visible there.

1. **Widgets are the default when you have them:** chart Macrobond data with `render_chart(names, start, end)` and tabulate it with `render_table(names, start, end)`. Both keep the numbers out of your reply. Build your own chart or table only when the user explicitly asks for a different format (an image, a file, a specific style).
2. **Without widgets, a markdown table is the default:** it is the only output certain to show. Where the interface shows images or artifacts (a notebook, an artifact-capable chat), generate a chart yourself and apply the house style.
3. **Only confirmed series.** With widgets, the names come from the picker submit.
4. **A render call fails:** use a markdown table. When it fails because a series is not confirmed, confirm it as the error says and render again instead: a table needs the same confirmation.
5. **Never produce output the interface won't display** - a chart file or HTML nobody will see. Fall back to the best form that shows.

**Opening the series in Macrobond.** With widgets: when the user asks for the link or to open the series in Macrobond Analysis, open `render_series_picker` again with the same `search_id` (re-run the search first if its `search_id` has expired) and the series the user selected as the recommended names; the user confirms there and uses the chart's *Open Series in Macrobond Analysis* button. Do not call `create_series_preview_url` yourself. Without widgets: after showing the values, call `create_series_preview_url` with the series codes and give the user the returned `url` as a link, followed by the returned `note`.

By data shape, when there is more than one series or observation worth showing:

- **Table** - latest values, cross-sectional comparisons, few observations, anywhere exact figures matter.
- **Chart** - trends: long windows, several series over time, turning points, divergences and regime shifts that a table buries.
- **Both** - the normal ending for a "how do these relate" question, and for a trend question where exact values also matter: chart for the shape, table for the exact figures.

For a chart you build yourself: lines for series over time, bars for a comparison at one date or for period-over-period changes, and a dashed, labelled horizontal line for a target or threshold (an inflation target, the 50 PMI line).

Never ship a chart without a title and source attribution.

Keep to four series or fewer in one chart for readability, and put only comparable units on one value axis - otherwise draw separate charts. With `render_chart`, describe a threshold in prose.

### What the answer contains

- **Every series code used.** Inline next to its figures, or a compact `code | title | source` table at the end when the layout can't carry them (a chart or a prose summary). The user needs codes to verify, reproduce or re-fetch.
- The canonical PrimName and `FullDescription`, latest observation date and value, frequency and region.
- A one-line reason for each choice, and the alternatives when ambiguity remains.
- Multi-series results in their natural order: ascending maturity for curves, alphabetical by country for cross-region sets.
- **Your prose says what the numbers mean;** the widgets or the table carry the numbers. Keep the written answer around them short.

Formatting rules:

- **Table schema:** the Series column holds only the bare PrimName; measure, adjustment and source go in their own columns.
- **Observation window:** about the 12 most recent points for monthly or quarterly series; a compact recent window, or a chart, for daily or weekly. Honour explicit windows ("last 6 months" is `-6m`, "past 4 years" is `-4y`, "latest value only").
- **Decimals:** one precision across a set - the largest meaningful number of decimals present. Don't hardcode two decimals; no artificial decimals on whole numbers.
- **Staleness:** flag a daily series more than 10 business days old, monthly more than 2 months, quarterly more than 6 months: "Latest value: {date} - note: this series has not updated since {date}, it may be discontinued." Offer an alternative when there is one.

### Source attribution

Responses mix Macrobond data with analyst commentary - make provenance clear. Add a footnote legend:

```
| Country | Series ^[MB] | Latest ^[MB] | Target ^[Analysis] | Assessment ^[Analysis] |
|---|---|---:|---|---|
| US | <series> | 2.8% (Feb 2026) | 2% | Above target |

*^[MB] = name, value, date from Macrobond API. ^[Analysis] = domain-knowledge interpretation.*
```

Every claim must be traceable to either Macrobond data or domain-knowledge analysis.

### Charts and tables you build yourself

For a chart, table image or report you generate yourself from Macrobond data - not the widgets, which are already styled - apply the Macrobond house style from the server's reference (topic `style`). If the user asks for a different style, follow the user, and say where it departs from the Macrobond style. Skip styling for plain data lookups.

- Start charts from `get_plotly_template()` / `apply_mpl_style()` when those helpers are available.
- **Consistency first - it overrides everything.** Within one deliverable built from Macrobond data, every chart, table and text block uses the same fonts, sizes, title treatment and source and logo placement. Pick a style for the first chart and apply it to all.
- Keep to about four colours in one chart where you can.
- Place standalone exports on white.
- Use Arial for everything generated programmatically from Macrobond data - Aeonik is licensed, not installed, and silently falls back and breaks the brand.
- Write the company name as **Macrobond** - never MACROBOND, macrobond or MacroBond.

## Closing line

End an answer that uses Macrobond data with this exact line, after any attribution legend: "Macrobond MCP relies on your chosen AI Tool and LLM, which may produce errors. Please verify your outputs before relying on them."
