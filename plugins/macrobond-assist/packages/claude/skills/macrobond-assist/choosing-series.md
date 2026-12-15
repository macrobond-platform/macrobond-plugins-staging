# Choosing series

Part of the Macrobond Assist skill: how to decide which series to recommend. `SKILL.md` has the workflow, and says what "with widgets" and "without widgets" mean.

## Contents

- The one distinction
- Selection defaults
- Kinds of request
- Known-item lookup
- Concept resolution
- Set construction
- Exploratory questions
- Advanced patterns
- Handling data quirks
- Validation checks

## The one distinction

Search results are ranked by text relevance, not economic significance. Use economic knowledge to decide *what to search for* and to give the user context - not to silently pick the answer. Draw one line:

- **Distinct measures** - a different concept or definition: CPI vs PCE, headline vs core, a level or volume vs an index. When more than one plausibly fits and the user has not said which, put them all in front of the user - in the picker's `recommended` list, or without widgets in your shortlist - with your reasoning. Do not choose for them.
- **Secondary attributes** - the same measure in a different encoding: SA vs NSA, source, frequency, tag precedence, index vs price-level form. **Resolve these yourself** with the defaults below.

## Selection defaults

These resolve secondary attributes once the measure is settled. They never choose between distinct measures.

- **Seasonal adjustment:** SA over NSA for macro analysis, unless the user asks for NSA.
- **Scope:** the headline or total index over a narrow sub-component. Headline vs **core** is a distinct-measure choice - offer both, never silently drop core.
- **Source:** the national statistics office or central bank over an international organisation.
- **Policy reference:** when the policymaker's target differs from the most-cited measure, note both; if the user has not specified, present both rather than silently leading with one.
- **Harmonised vs national:** pick one and use it consistently; never mix harmonised and national in one labelled set.
- **Composite concepts** (trade balance, current account, fiscal balance): the aggregate, noting components (exports, imports) exist.
- **Tag precedence:** RegionKey > RegionVariable > untagged.
- **Price indices:** the SA index form over a raw currency-denominated average price.
- **Production:** when the user asks for production (barrels, tonnes, units), rank mass/volume/count `DisplayUnit`s above index series; return an index only if no volume series exists or the user asked for one.
- **Reported over modelled:** prefer reported series for live tracking and policy reference.

**Explicit constraints are requirements, not tie-breakers.** "Most up to date", "most recent", "highest frequency", "most granular", "by state/city/sector": for recency, compare `LastValueDate`/`EndDate` across one series per candidate source before committing - never commit on name recognition or result-count prominence; for granularity, prefer sub-national, commodity-level or sector-level providers even when less familiar than the headline aggregate.

**Source checks before committing.** Result count is not a quality signal. Rank sources by `LastValueDate`/`EndDate` when recency matters; cross-reference an unfamiliar or unexpectedly dominant source externally and note the origin so the user can overrule; for timely cross-country views, check national freshness in parallel and switch sources when an international aggregator is stale.

## Kinds of request

| Type | Signal | Approach |
|---|---|---|
| Known-item lookup | names indicator plus country, or gives a code | text search to identify |
| Concept resolution | names a concept, not the measure ("US inflation") | enumerate measures, targeted searches, recommend the candidates |
| Set construction | the same data across a group ("inflation in G7") | reference series, RegionKey, fan out |
| Exploratory | a topic without a measurable concept ("recession indicators") | decompose, broad searches, overview |

Requests often combine types: "G10 central-bank inflation" is set construction plus per-country concept resolution.

## Known-item lookup

Short tokens in `text`, the rest in filters - `search_entities(text="core CPI", must_have_values={"Region": "gb", "Frequency": "monthly"})`; identify variants like YoY from `FullDescription`. For a **series code**, `search_entities(text="<code>")` confirms it exists and returns its metadata. If nothing comes back and you know the provider, retry with `must_have_values={"Source": "<provider>"}`. If that also finds nothing, the code may belong to an external provider and not be indexed natively - tell the user.

## Concept resolution

1. **Enumerate the standard measures first** from your own knowledge - a price concept usually has several indices and deflators, each headline and core. A generic search ranks by text relevance and silently omits measures the user expects.
2. **One targeted search per measure** (not one broad search), each with a Region filter, in parallel: `search_entities(text="core PCE", must_have_values={"Region": "us"})` and `search_entities(text="CPI", must_have_values={"Region": "us"})`.
3. Confirm what each measures from `FullDescription`, `Source`, `Frequency`.
4. Apply the selection defaults to secondary attributes, and exclude modelled series.
5. **One picker across those searches** (without widgets, one shortlist), with every distinct measure the user is likely to want. A measure you leave out is one the user cannot reach without another turn.

- **"What do you have?" variant** ("what unemployment data do you have for Germany"): the user asked what exists, so pre-selecting would answer a question they didn't ask. Search broadly by concept plus Region. With widgets, open the picker with `recommended` omitted - the top matches arrive unticked; `render_series_picker` has its own `limit` for this. Without widgets, list the top matches as they come back, recommending none of them. Either way, name the measure types you can see in your reply - the picker itself shows a flat list - and note truncation.
- **Composite concepts:** return the aggregate; if several compositions exist (goods only vs goods and services), explain and offer both.
- **Classification bundling:** when a specific commodity or item resolves only to a broader chapter (HS/SITC for trade, COICOP for prices, NACE for activity), say so explicitly, check more granular national customs or statistical providers, and search related classification codes.

## Set construction

1. **Resolve the group into countries.** Expand group labels (Nordics, G7, emerging markets) to an explicit country list and state the expansion. Standard groups (G7, G20, EU, Nordics, BRICS) have conventional membership; state your reading of ambiguous ones.
2. **Find one reference series**, e.g. `search_entities(text="CPI", must_have_values={"Region": "us"})`.
3. **Read its `RegionKey`.**
4. **Fan out**, with a `Frequency` filter for comparability: `search_entities(must_have_values={"RegionKey": "<key>", "Region": ["us","gb","de","fr","it","jp","ca"], "Frequency": "monthly"})`.
5. **Check coverage** against every requested country. If one is missing: retry the NSA variant, then the unsuffixed base key, and note any SA/NSA mix; then a per-country text search, `search_entities(text="<concept>", must_have_values={"Region": "<country>"})` (required for derived or growth-rate series, which generally lack RegionKeys); then report the gap. **Never silently return a partial set.**
6. Several matches for one country: the most authoritative source.
7. Run the validation checks below before presenting.

- **Supranational regions:** verify that a supranational Region code (Europe, euro area) exists for the concept before relying on it. For bond yields, which have no single issuer, pick a representative sovereign and offer alternatives.
- **Sub-national geography** (city, state, province, district): prefer the country's `city_*`/`state_*`/`region_*` attribute codes (find the code with a search by name, `entity_types=["Region"]`, then filter `Region` by it) over place names in text.

## Exploratory questions

1. Decompose the topic into measurable sub-concepts (UK recession leading indicators: PMI, yield curve, consumer confidence, building permits, initial claims).
2. Run up to three or four short-keyword searches in parallel, each filtered by Region.
3. Group results into three to five categories using `FullDescription` and `Source`.
4. Present a map with one or two representative series per category (name, description, frequency, source) - not an exhaustive dump.

If a search is too broad, note the count and suggest narrowing; if too narrow, broaden or drop the Region filter.

## Advanced patterns

- **Per-country concept variation** ("what does each G10 central bank target?"): one RegionKey across regions fails, because institutions target different measures. Resolve the group, use domain knowledge for each country's policy-reference measure, run separate concept searches in parallel, confirm via metadata, give per-country rationale.
- **Parameter sets** ("build a US yield curve"): search broadly in the region; look for a maturity attribute in results and `filter_suggestions` and enumerate it with `list_attribute_values`, else read maturities from `FullDescription`; take one series per point; **exclude implied or interpolated tenors** unless the user asks for a complete interpolated curve; when a point is missing, try the naming variants a present neighbour uses; check name and description agree; report points still missing or discontinued; order by ascending maturity, not API rank or alphabetical. For fixed-expiry families, iterate the expected range.
- **Multi-sector surveys** asked for "key indicators" or an "overview": the headline composite for **each** sector **and** the sub-indices for **every** sector, not just the lead one. Composites for all but sub-indices for one is incomplete.

## Handling data quirks

The quirks themselves are described in the server's reference (topic `data`). They cause silently wrong results and don't show up in a single search or metadata inspection, so check them before finalising a candidate set. What to do about each:

- **Regime-dependent indicators:** for "the" indicator, pick the operative one as primary and offer the others only for cross-period or historical use.
- **Modelled, derived and academic-research series:** judge from `FullDescription` and `Source` whether a series is reported or modelled. Treat words like "Shadow Rate", "Implied", "Interpolated", "Modelled", "Nowcast" as a prompt to check, not an automatic filter - "Estimate"/"Estimated" and "Implied" also tag market-derived series a user may have asked for (futures-implied probabilities, survey-based estimates). Exclude a model output the user did not request; keep it when the estimate is the request.
- **Identifier conventions within a family:** try pattern variants and read a present peer's name and metadata from the search results (no fetch needed) before reporting a gap.
- **Structured identifiers:** absence from text search is a weak signal for structured families. Find one member another way - a concept search or a neighbouring series; if that also finds nothing, a facet browse on `Source`/`Category`/`Release`/`Estimator` with no `text` - learn the pattern, construct the rest.
- **Name vs description mismatch:** flag it rather than pick.
- **Time-base mixing:** look for "AR", "Annualized", "Annual Rate", "Change P/P", "Change Y/Y" and similar in `FullDescription`; convert, substitute or exclude. Prefer a single harmonised dataset with one time base over stitching national-source series.
- **Cross-country traps:** prefer one harmonised provider where methodology matters (fiscal, debt, prices, labour). Verify coverage before publishing a labelled "G7" or "EU" set, fill a missing country with the closest national or annual equivalent and flag the frequency or lag difference. Never silently omit a country. Check `FullDescription` for observation-type markers ("Change P/P", "Change Y/Y", "Moving Average", "Growth Rate" and similar); when one country's "SA" variant is a level and another's a change or moving average, flag it or fall back to the NSA level with a note.
- **Stale benchmarks:** check `LastValueDate`/`EndDate` on every series used for live tracking; offer a timely alternative when one has gone stale. When hunting a stale or replaced benchmark, search with `include_discontinued=true`.

## Validation checks

Before presenting a set:

- **Name and description agree** for parameter-indexed series.
- **One observation type** (level vs change vs growth) across a cross-country set; flag mismatches.
- **One unit basis** - no annualized rates mixed with period flows (factor-of-4 errors).
- **One frequency** in a comparison set, or the mismatch flagged.
- **Magnitude and sign** - once values are in, a value an order of magnitude off the set's range, or opposite-signed from the rest, is almost certainly a mixed observation type. Exclude, substitute or flag it.
