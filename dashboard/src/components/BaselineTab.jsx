"use client";

import { getBaseline, getOfficialStats } from "../lib/dataHelpers";
import { formatCount, formatCurrency } from "../lib/formatters";
import SectionHeading from "./SectionHeading";

function Metric({ label, value, sub }) {
  return (
    <div className="metric-card flex h-full flex-col">
      <div className="text-xs font-semibold uppercase tracking-wide text-slate-500">{label}</div>
      <div className="mt-1 text-2xl font-semibold text-slate-900">{value}</div>
      {sub ? <div className="mt-1 text-xs text-slate-500">{sub}</div> : null}
    </div>
  );
}

export default function BaselineTab({ data }) {
  const baseline = getBaseline(data);
  const stats = getOfficialStats(data);
  const dfePupils = stats.dfe_pupils;
  const mealRate = stats.statutory_meal_rate;

  const coverage = [
    { label: "Already receive FSM", n: baseline.coverage_components.receives_fsm },
    {
      label: "Universal Credit household (September 2026 expansion)",
      n: baseline.coverage_components.universal_credit,
    },
    { label: "Other passport benefit", n: baseline.coverage_components.other_passport },
    { label: "Not yet covered", n: baseline.n_uncovered_juniors },
  ];

  return (
    <div className="space-y-10">
      <section className="space-y-4">
        <SectionHeading
          title="Current-law coverage of primary pupils"
          description="For England in fiscal year 2027-28, universal-primary FSM reaches all primary pupils; Reception–Year 2 are already universal under Universal Infant FSM, so the marginal group is Years 3–6 (age 7 and over). A pupil is covered under 2027 law if they receive FSM in the data, or live in a household that receives any passport benefit (Universal Credit, since September 2026, accounts for most cases)."
        />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Metric
            label="All primary pupils"
            value={formatCount(baseline.n_primary_all_ages)}
            sub={`${baseline.scope}, all ages`}
          />
          <Metric
            label="Primary juniors (Years 3–6)"
            value={formatCount(baseline.n_primary_juniors)}
            sub={`${baseline.scope}, age 7 and over`}
          />
          <Metric
            label="Covered under 2027 law"
            value={formatCount(baseline.n_covered_juniors)}
            sub="receiving FSM or in a Universal Credit household"
          />
          <Metric
            label="Meals served (current law)"
            value={formatCount(baseline.n_meals_served)}
            sub="after take-up"
          />
        </div>
      </section>

      <section className="space-y-4">
        <SectionHeading
          title={`How junior pupils are covered in ${data.fiscal_year_label}`}
          description="For England, the Years 3–6 pupils who receive FSM, those reached by the Universal Credit expansion, and those not yet covered."
        />
        <div className="section-card overflow-x-auto">
          <table className="w-full border-collapse text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-left text-slate-700">
                <th className="py-2 pr-4 font-semibold">Coverage route</th>
                <th className="py-2 font-semibold">Junior pupils (Years 3–6)</th>
              </tr>
            </thead>
            <tbody className="text-slate-600">
              {coverage.map((row) => (
                <tr key={row.label} className="border-b border-slate-100">
                  <td className="py-2 pr-4 font-medium text-slate-800">{row.label}</td>
                  <td className="py-2">{formatCount(row.n)}</td>
                </tr>
              ))}
              <tr className="font-semibold text-slate-900">
                <td className="py-2 pr-4">Total</td>
                <td className="py-2">{formatCount(baseline.n_primary_juniors)}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section className="space-y-4">
        <SectionHeading
          title="Model and official statistics"
          description="For England, the modelled figures alongside the published Department for Education benchmarks for the same measures. The all-ages free-school-meals figures the model does not produce are set out on the Methodology tab."
        />
        <div className="section-card overflow-x-auto">
          <table className="w-full border-collapse text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-left text-slate-700">
                <th className="py-2 pr-4 font-semibold">Measure</th>
                <th className="py-2 pr-4 font-semibold">Our model</th>
                <th className="py-2 pr-4 font-semibold">Official</th>
                <th className="py-2 font-semibold">Source</th>
              </tr>
            </thead>
            <tbody className="text-slate-600">
              <tr className="border-b border-slate-100 align-top">
                <td className="py-3 pr-4 font-medium text-slate-800">
                  Primary-school pupils (England)
                </td>
                <td className="py-3 pr-4">{formatCount(baseline.n_primary_all_ages)}</td>
                <td className="py-3 pr-4">
                  {formatCount(dfePupils.state_primary_pupils_england)} ({dfePupils.period_label})
                </td>
                <td className="py-3">
                  <a href={dfePupils.source} target="_blank" rel="noreferrer" className="underline">
                    DfE
                  </a>
                </td>
              </tr>
              <tr className="align-top">
                <td className="py-3 pr-4 font-medium text-slate-800">
                  Free-school-meal value per pupil
                </td>
                <td className="py-3 pr-4">{formatCurrency(data.value_per_child)}/yr (imputed)</td>
                <td className="py-3 pr-4">
                  £{mealRate.rate_per_meal_2025_26}/meal, £{mealRate.annual_per_pupil_2025_26}/yr
                </td>
                <td className="py-3">
                  <a href={mealRate.source} target="_blank" rel="noreferrer" className="underline">
                    funding rate
                  </a>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
