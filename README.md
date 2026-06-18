# Free school meals

Data pipeline and dashboard estimating the cost of **universal free school meals
for all primary-school pupils in England**, using the PolicyEngine UK
microsimulation model via [`policyengine.py`](https://github.com/PolicyEngine/policyengine.py).

The reform makes every primary pupil eligible for a free school meal regardless
of income. It is costed against **true 2027 law**: from September 2026 every
Universal-Credit household is already eligible (the £7,400 earnings test having
been abolished), and Universal Infant Free School Meals already cover
Reception–Year 2, so the marginal population is the junior years (Years 3–6).

## Results (fiscal year 2027-28, England)

- Additional annual cost: **~£0.81bn** at the headline 89% take-up.
- Newly-eligible pupils: **~1.31m** (Years 3–6 not already covered).
- Poverty: child poverty rate **−0.34pp**, ~52k children lifted (absolute, before housing costs).

## Structure

- **`src/free_school_meals/`** — the analysis package.
  - `sources.py` — the single registry of every non-PolicyEngine number (the
    take-up assumption, the policy boundaries the model does not encode, and
    official statistics), each with a value, description and source URL. It is
    emitted verbatim into the results JSON so the dashboard renders no hardcoded
    numbers.
  - `formulas.py` — weight-preserving eligibility logic.
  - `pipeline.py` — loads the PolicyEngine baseline (`managed_microsimulation`),
    reads every modelled quantity from the simulation as native weighted
    `microdf` `MicroSeries`, and writes the dashboard JSON.
  - `cli.py` / `__main__.py` — the `free-school-meals-build` entry point.
- **`dashboard/`** — a Next.js app with three tabs: **Reform**, **Baseline** and
  **Methodology**.
- **`data/`** — the generated `free_school_meals_results.json`.

### Principles

- Read from PolicyEngine; statutory and modelled values are not hardcoded.
- Native `microdf`: aggregation uses weighted `MicroSeries`, never manual weights.
- No fallbacks: a missing field raises rather than rendering a placeholder.

## Running the pipeline

```bash
pip install -e ".[simulation]"
export HUGGING_FACE_TOKEN=hf_...   # access to the private UK data repo
python -m free_school_meals --year 2027
```

This writes `data/free_school_meals_results.json` and a copy into
`dashboard/public/data/`.

## Running the dashboard

```bash
cd dashboard
bun install        # or npm install
bun run dev        # http://localhost:3000
```

Do not run `bun run build` while `bun run dev` is live — they share the `.next`
directory.

## Tests

The eligibility-logic tests run without the simulation stack:

```bash
pip install -e ".[dev]"
pytest -q
```

## Deployment (Vercel)

The dashboard deploys to Vercel from this repository:

- **Root directory:** `dashboard`
- **Framework preset:** Next.js
- **Install / build commands:** as in `dashboard/vercel.json`

Importing the GitHub repository into a Vercel project links it via Vercel's Git
integration, so every push to `main` triggers an automatic production redeploy.
The committed `data/free_school_meals_results.json` is served as a static asset,
so the dashboard renders without running the Python pipeline at build time; to
refresh the figures, re-run the pipeline and commit the updated JSON.
