# Searching

Part of the Macrobond Assist skill: how to search for series. `SKILL.md` has the workflow, and says what "with widgets" and "without widgets" mean.

Be efficient without trading accuracy: run independent searches and read-only calls in parallel, and keep every metadata read and validation check that prevents a wrong result. Don't ask the user the same thing twice. Discovery should trigger **zero fetches** - metadata comes free with every search.

## Search text

Never pass a natural-language phrase or the user's raw wording to `search_entities`. Split every request into slots before searching:

- the measure's canonical name, in as few tokens as name it (1-3: `"CPI"`, `"core PCE"`, `"unemployment rate"`), goes to `text`
- country / region, frequency and source go to `must_have_values`
- transform, adjustment and interpretation words are dropped - compute, or read from results

Then:

- **Keep words that identify the measure:** "core", "headline", "price index", "rate", "real"/"nominal". "PCE price index" keeps "price index" even though "index" looks like a qualifier.
- **Strip** country names, frequency words ("monthly", "quarterly"), provider names, transform and adjustment words ("year over year", "YoY", "y/y", "month over month", "change", "growth", "annualized", "annual rate", "seasonally adjusted", "SA", "NSA"), and vague interpretation words - **especially "inflation"**. Search the index name (`"CPI"`, `"PCE price index"`, `"HICP"`) instead.
- A user who wants a pre-computed transform still gets a search on the measure name; identify the YoY variant from `FullDescription`.
- "US 10-year Treasury yield": search `"Treasury yield"` with `Region="us"` and pick the 10Y tenor from the results. "Euro area real GDP growth": search `"real GDP"` with `Region="eu"` and compute growth from the level.
- On zero results, **shorten** to the single most distinctive token before concluding anything.
- When the user's wording finds nothing, retry with the producer's or methodology's own term, or discover the wording with a facet search (see "Before concluding data is absent").

## Filters

- Never infer region, concept or frequency from a series code - read the metadata.
- Discover a `RegionKey` from a reference series; never construct one by analogy. Niche concepts may be untagged - fall back to text plus `Region`.
- Verify a concept's frequency by inspecting a representative series rather than assuming.
- `Class` (stock vs flow) is rarely a useful filter.
- Read a `Release` name off a neighbouring series. For `Estimator`, enumerate values with `list_attribute_values` and read them off a representative series rather than guessing.
- **Verify, don't guess.** When unsure of a value, look it up before you filter on it: for `Region`, `Source`, `Release`, `Index` and `RegionKey`, a search by name with the attribute as the entity type; for any other attribute, `list_attribute_values`. Skip the lookup only for a value documented in the reference or a standard code you are certain of (`us`, `gb`, `monthly`).

## Reading results

- Read `candidates` to decide. With widgets, pass the picker the `search_id`, not the candidates.
- Use the returned PrimName in follow-up calls, not the alias you searched.
- For revision timestamps, use `get_revision_info` on the series the user actually chose.
- For metadata such as `RegionKey`, `DisplayUnit` or `EndDate`/`LastValueDate`, read the search response; don't call `fetch_entities` for it.
- Searches you run only to read metadata - name recovery, RegionKey discovery, freshness or source checks - are lookups, not choices. Read them and move on. Don't put them to the user, in a picker or otherwise - that asks the user to act on a lookup they were never party to.
- **A user may want only the series codes**, to use elsewhere. Then search, identify, present and stop - no fetch. With widgets, stop after the picker, or after the search with a written answer when they only want to know what exists. Without widgets, answer with the codes and their metadata.

## Result count

When unsure, leave `limit` at its default.

- **Known-item lookup** (indicator plus country, or a code): **5-10**. You expect one or two correct hits; reading more is wasted context.
- **Concept resolution** ("US inflation", "UK unemployment"): the default, so headline/core, SA/NSA and source variants all surface.
- **Exploration or set construction**: up to **100**, always with tight filters, to map the space rather than miss members.

**Read at least two pages before shortlisting** whenever `has_next` is true - call `search_entities` again with `page=2`, same arguments. The user sees only what you recommend or shortlist, so a measure at rank 30 that you never read is one the user cannot reach without another turn. Stop at two unless you have a specific reason to go further: if the right series is not in the first hundred, the fix is a narrower search, not a deeper one. When `is_truncated` is true the two-page floor does not apply: narrow the search instead of paging.

## Errors

- **Auth error:** you cannot fix it; stop and tell the user to check the connection.
- **An error from parameters you supplied:** correct them and retry without surfacing the raw error. An unknown filter value or attribute: do what the error says. A very broad query that fails: narrow it with filters before you retry. Show the user only errors they must act on.

## Before concluding data is absent

A false "not available" costs more trust than a broad candidate list. Run these in order before saying a series does not exist, before asserting a pre-computed version is absent, and before computing a metric yourself. A failed first guess at the name, or a zero text-search result on its own, is not evidence the series is absent. **Finding a related series - the raw inputs, say - does not count as searching for the specific one.**

1. **Shorter text** - the single most distinctive token.
2. **Provider or methodology terminology** - the survey's name, the model's name, the metric's formal label, rather than the user's interpretive wording. A user naming a standard method ("futures-implied", "futures-based") is usually pointing at a published product, not asking you to recompute it.
3. **Concept plus region** - for a named survey, index or product, the underlying concept in `text` filtered by `Region` rather than the proper noun.
4. **Facet browse, no text** - search by `Source`, `Category` and/or `Release`, with facet values verified first (see "Verify, don't guess" under "Filters") or read off a neighbouring series' metadata. Read the `FullDescription`s to learn the family's vocabulary and naming pattern; one foothold is enough to find the rest.

Only when all four come back empty is "not available", or your own computation, the answer.

## Too many results

When `is_truncated` is true, the goal is to make the right series rank into the top results. Never present a truncated set as complete. Narrow in this order:

1. Add filters - `Region`, then `Frequency`, then `Source`. Verify values first (see "Verify, don't guess" under "Filters").
2. Apply `filter_suggestions` when present.
3. Drop the text and search by `RegionKey` when you know the concept.
4. Add `Category` or a sub-national attribute.
5. Raise `limit` (up to 100) only after filtering, when you genuinely need to see more of an already-narrowed set.

If a concept legitimately spans many series, partition it (one search per `Region`) rather than relying on one capped set.
