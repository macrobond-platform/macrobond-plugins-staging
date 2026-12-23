# Searching

Part of the Macrobond Assist skill: how to search for series. `SKILL.md` has the workflow.

Run independent searches and read-only calls in parallel, and keep every metadata read and validation check that prevents a wrong result. Don't ask the user the same thing twice. Discovery should trigger **zero fetches** - metadata comes free with every search.

## Search text

Split every request into slots before searching:

- the measure's canonical name, in as few tokens as name it (1-3: `"CPI"`, `"core PCE"`, `"unemployment rate"`), goes to `text`
- country / region, frequency and source go to `must_have_values`, and so does a growth rate, as `Percent`
- adjustment and interpretation words are dropped - read them from results

Then:

- **Keep words that identify the measure:** "core", "headline", "price index", "rate", "real"/"nominal". "PCE price index" keeps "price index" even though "index" looks like a qualifier.
- **"Inflation" is an interpretation word, not a measure:** search the index name (`"CPI"`, `"PCE price index"`, `"HICP"`).
- A user who wants a growth rate still gets a search on the measure name, filtered on `Percent`. When that misses the series, search again with "growth" in `text` and no `Percent`. Compute it only when Macrobond does not publish it.
- On zero results, work through "Before concluding data is absent".

## Filters

- Discover a `RegionKey` from a reference series; never construct one by analogy. Niche concepts may be untagged - fall back to text plus `Region`.
- Verify a concept's frequency by inspecting a representative series rather than assuming.
- `Class` is rarely a useful filter.
- Read a `Release` name off a neighbouring series. For `Estimator`, list the values with `list_attribute_values`.
- **Verify, don't guess.** When unsure of a value, look it up before you filter on it, as the `must_have_values` description says. Skip the lookup only for a value documented in the reference or a standard code you are certain of (`us`, `gb`, `monthly`).

## Reading results

- Read `candidates` to decide.
- Use the returned PrimName in follow-up calls, not the alias you searched.
- For revision timestamps, use `get_revision_info` on the series the user actually chose.
- Searches you run only to read metadata - name recovery, RegionKey discovery, freshness or source checks - are lookups, not choices. Read them and move on. Don't put them to the user.
- **A user may want only the series codes**, to use elsewhere. Then search, identify, present and stop - no fetch, so nothing to confirm. Answer with the codes and their metadata.

## Result count

When unsure, leave `limit` at its default.

- **Known-item lookup** (indicator plus country, or a code): **5-10**.
- **Concept resolution** ("US inflation", "UK unemployment"): the default, so headline/core, SA/NSA and source variants all surface.
- **Exploration or set construction**: up to **100**, always with tight filters, to map the space rather than miss members.

## Errors

- **An error from parameters you supplied:** correct them and retry without surfacing the raw error. A very broad query that fails: narrow it with filters before you retry. Show the user only errors they must act on.

## Before concluding data is absent

Run these in order before saying a series does not exist, before asserting a pre-computed version is absent, and before computing a metric yourself. A failed first guess at the name, or a zero text-search result on its own, is not evidence the series is absent. **Finding a related series - the raw inputs, say - does not count as searching for the specific one.**

1. **Shorter text** - the single most distinctive token.
2. **Provider or methodology terminology** - the survey's name, the model's name, the metric's formal label, rather than the user's interpretive wording. A user naming a standard method ("futures-implied", "futures-based") is usually pointing at a published product, not asking you to recompute it.
3. **Concept plus region** - for a named survey, index or product, the underlying concept in `text` filtered by `Region` rather than the proper noun.
4. **Facet browse, no text** - search by `Source`, `Category` and/or `Release`, with facet values verified first (see "Verify, don't guess" under "Filters") or read off a neighbouring series' metadata. Read the `FullDescription`s to learn the family's vocabulary and naming pattern; one foothold is enough to find the rest.

Only when all four come back empty is "not available", or your own computation, the answer.

## Too many results

When `is_truncated` is true, never present the set as complete. Narrow in this order:

1. Add filters - `Region`, then `Frequency`, then `Source`.
2. Drop the text and search by `RegionKey` when you know the concept.
3. Add `Category` or a sub-national `Region` code.

If a concept legitimately spans many series, partition it (one search per `Region`).
