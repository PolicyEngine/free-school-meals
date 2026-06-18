"use client";

import { useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { colors } from "../lib/colors";
import { getBaseline, getOfficialStats, getPolicyUnmodelled, getReform } from "../lib/dataHelpers";
import { formatBn, formatCount, formatCurrency, formatPct } from "../lib/formatters";
import ChartLogo from "./ChartLogo";
import SectionHeading from "./SectionHeading";

const BREAKDOWNS = [
  { key: "region", label: "Region", fmt: (g) => g },
  { key: "household_type", label: "Household type", fmt: (g) => g },
  { key: "income_quintile", label: "Income quintile", fmt: (g) => `Quintile ${g}` },
  { key: "income_quartile", label: "Income quartile", fmt: (g) => `Quartile ${g}` },
];

function formatPp(value) {
  const v = Number(value);
  const sign = v > 0 ? "+" : v < 0 ? "−" : "";
  return `${sign}${Math.abs(v).toFixed(2)}pp`;
}

function Metric({ label, value, sub, official }) {
  return (
    <div className="metric-card flex h-full flex-col">
      <div className="text-xs font-semibold uppercase tracking-wide text-slate-500">{label}</div>
      <div className="mt-1 text-2xl font-semibold text-slate-900">{value}</div>
      {sub ? <div className="mt-1 text-xs text-slate-500">{sub}</div> : null}
      {official ? (
        <div className="mt-2 border-t border-slate-100 pt-2 text-xs text-slate-500">{official}</div>
      ) : null}
    </div>
  );
}

export default function ReformTab({ data }) {
  const reform = getReform(data);
  const baseline = getBaseline(data);
  const unmodelled = getPolicyUnmodelled(data);
  const stats = getOfficialStats(data);
  const ifs = stats.ifs_universal_primary;
  const mealRate = stats.statutory_meal_rate;
  const poverty = reform.poverty;

  const [activeBreakdown, setActiveBreakdown] = useState("region");
  const breakdownSpec = BREAKDOWNS.find((b) => b.key === activeBreakdown);
  const chartData = reform.breakdowns[activeBreakdown].map((row) => ({
    label: breakdownSpec.fmt(row.group),
    cost: row.additional_cost_bn,
  }));

  return (
    <div className="space-y-10">
      <section className="space-y-4">
        <SectionHeading
          title="Universal free school meals for all primary pupils"
          description={
            <>
              Headline results for England, fiscal year {data.fiscal_year_label}, costed over 2027
              law (in which every Universal-Credit household is already eligible). Universal
              Infant FSM already covers Reception–Year 2, so the marginal population is the junior
              years (Years 3–6). The boxes show the additional annual cost, the newly-eligible
              pupils, the imputed per-pupil meal value, and the poverty impact — free school meals
              are income-in-kind that PolicyEngine adds to household net income, so they lift some
              children over the absolute (before-housing-costs) poverty line. Costs assume a{" "}
              <a
                href={data.assumptions.take_up_rate.url}
                target="_blank"
                rel="noreferrer"
                className="underline"
              >
                {formatPct(reform.take_up_rate * 100, 0)} meal take-up rate
              </a>{" "}
              (the observed rate from London&apos;s universal-primary programme and the IFS pilot),
              varied across scenarios in the sensitivity section below.
            </>
          }
        />
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Metric
            label="Additional annual cost"
            value={formatBn(reform.additional_cost_bn)}
            sub={`at ${formatPct(reform.take_up_rate * 100, 0)} take-up`}
            official={
              <>
                IFS: ~{formatBn(ifs.annual_cost_england_bn)} for universal primary free school
                meals, measured before the September 2026 expansion (Years 3–6).{" "}
                <a
                  href={ifs.policy_menu_source}
                  target="_blank"
                  rel="noreferrer"
                  className="underline"
                >
                  source
                </a>
              </>
            }
          />
          <Metric
            label="Newly-eligible pupils"
            value={formatCount(reform.n_newly_eligible)}
            sub="Years 3–6, not already covered"
          />
          <Metric
            label="Imputed value per child"
            value={formatCurrency(reform.avg_value_per_child)}
            sub="mean imputed meal value across current FSM recipients"
            official={
              <>
                Statutory: £{mealRate.rate_per_meal_2025_26}/meal (2025/26) ≈ £
                {mealRate.annual_per_pupil_2025_26}/yr{" "}
                <a href={mealRate.source} target="_blank" rel="noreferrer" className="underline">
                  source
                </a>
              </>
            }
          />
          <div className="metric-card flex h-full flex-col">
            <div className="text-xs font-semibold uppercase tracking-wide text-slate-500">
              Poverty changes
            </div>
            <div className="mt-2 space-y-2">
              <div>
                <div className="text-lg font-semibold text-slate-900">
                  {formatPp(poverty.all_people.rate_change_pp)} all ·{" "}
                  {formatPp(poverty.children.rate_change_pp)} children
                </div>
                <div className="text-xs text-slate-500">poverty rate change (BHC)</div>
              </div>
              <div>
                <div className="text-lg font-semibold text-slate-900">
                  {formatCount(poverty.children.headcount_lifted)}
                </div>
                <div className="text-xs text-slate-500">children lifted from poverty</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="space-y-4">
        <SectionHeading
          title="What is changing"
          description="In England, current law (2027-28) versus the reform, by school phase. The marginal cost above is the difference: junior pupils not already covered who take a meal."
        />
        <div className="section-card">
          <details className="group">
            <summary className="flex cursor-pointer list-none items-center justify-between rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm font-medium text-slate-700">
              <span>Current law (2027-28) versus reform, by school phase</span>
              <span className="text-slate-400 transition-transform group-open:rotate-180">▾</span>
            </summary>
            <div className="mt-3 overflow-x-auto">
          <table className="w-full border-collapse text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-left">
                <th className="py-2 pr-4 font-semibold text-slate-700"></th>
                <th className="py-2 pr-4 font-semibold text-slate-700">Current law (2027-28)</th>
                <th className="py-2 font-semibold text-[color:var(--pe-color-primary-700)]">Reform</th>
              </tr>
            </thead>
            <tbody className="text-slate-600">
              <tr className="border-b border-slate-100 align-top">
                <td className="py-3 pr-4 font-medium text-slate-800">Reception–Year 2 (infants)</td>
                <td className="py-3 pr-4">
                  Free for all —{" "}
                  <a href={unmodelled.universal_infant_fsm.url} target="_blank" rel="noreferrer" className="underline">
                    Universal Infant FSM
                  </a>
                </td>
                <td className="py-3">Free for all (unchanged)</td>
              </tr>
              <tr className="border-b border-slate-100 align-top">
                <td className="py-3 pr-4 font-medium text-slate-800">Years 3–6 (juniors)</td>
                <td className="py-3 pr-4">
                  Means-tested: a household on Universal Credit or another{" "}
                  <a href={unmodelled.passport_benefits.url} target="_blank" rel="noreferrer" className="underline">
                    passport benefit
                  </a>
                </td>
                <td className="py-3 font-medium text-slate-800">
                  Universal — every primary pupil eligible
                </td>
              </tr>
              <tr className="border-b border-slate-100 align-top">
                <td className="py-3 pr-4 font-medium text-slate-800">Earnings test</td>
                <td className="py-3 pr-4">
                  None — the £7,400 Universal Credit earnings test was{" "}
                  <a href={unmodelled.uc_expansion_2026.url} target="_blank" rel="noreferrer" className="underline">
                    abolished in September 2026
                  </a>
                </td>
                <td className="py-3">None</td>
              </tr>
              <tr className="border-b border-slate-100 align-top">
                <td className="py-3 pr-4 font-medium text-slate-800">
                  Junior pupils covered ({baseline.scope})
                </td>
                <td className="py-3 pr-4">
                  {formatCount(baseline.n_covered_juniors)} of {formatCount(baseline.n_primary_juniors)}
                </td>
                <td className="py-3 font-medium text-slate-800">
                  All {formatCount(baseline.n_primary_juniors)}
                </td>
              </tr>
              <tr className="align-top">
                <td className="py-3 pr-4 font-medium text-slate-800">Newly covered by this reform</td>
                <td className="py-3 pr-4">—</td>
                <td className="py-3 font-medium text-[color:var(--pe-color-primary-700)]">
                  {formatCount(reform.n_newly_eligible)} junior pupils not in a benefit household
                </td>
              </tr>
            </tbody>
          </table>
            </div>
          </details>
        </div>
      </section>

      <section className="space-y-4">
        <SectionHeading
          title="Sensitivity to the take-up rate"
          description="Take-up is the share of eligible pupils who actually take a free meal; the England (2027-28) headline uses 89%, the observed rate from London's universal-primary programme and the IFS pilot. Each eligible pupil takes a meal with that probability, drawn per person with a fixed seed for reproducibility. Expand to see the additional cost at every take-up rate."
        />
        <div className="section-card">
          <details className="group">
            <summary className="flex cursor-pointer list-none items-center justify-between rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm font-medium text-slate-700">
              <span>
                Take-up sensitivity — {reform.sensitivity.length} scenarios (headline{" "}
                {formatPct(reform.take_up_rate * 100, 0)} = {formatBn(reform.additional_cost_bn)})
              </span>
              <span className="text-slate-400 transition-transform group-open:rotate-180">▾</span>
            </summary>
            <div className="mt-3 overflow-x-auto">
              <table className="w-full border-collapse text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-left text-slate-700">
                    <th className="py-2 pr-4 font-semibold">Take-up rate</th>
                    <th className="py-2 pr-4 font-semibold">Pupils claiming</th>
                    <th className="py-2 font-semibold">Additional annual cost</th>
                  </tr>
                </thead>
                <tbody className="text-slate-600">
                  {reform.sensitivity.map((row) => {
                    const isHeadline = Math.abs(row.take_up_rate - reform.take_up_rate) < 1e-9;
                    return (
                      <tr
                        key={row.take_up_rate}
                        className={`border-b border-slate-100 ${isHeadline ? "font-semibold text-slate-900" : ""}`}
                      >
                        <td className="py-2 pr-4">
                          {formatPct(row.take_up_rate * 100, 0)}
                          {isHeadline ? " (headline)" : ""}
                        </td>
                        <td className="py-2 pr-4">{formatCount(row.claiming)}</td>
                        <td className="py-2">{formatBn(row.additional_cost_bn)}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </details>
        </div>
      </section>

      <section className="space-y-4">
        <SectionHeading
          title="Additional cost by group"
          description="Where the newly-eligible junior pupils who take up live and which households they are in, for England (2027-28), costed at the imputed per-pupil value. Switch between region, household type, and income groups — for income, households are ranked by equivalised HBAI net income into quintiles or quartiles, with group 1 the lowest-income."
        />
        <div className="section-card">
          <div className="mb-4 flex flex-wrap gap-2">
            {BREAKDOWNS.map((b) => (
              <button
                key={b.key}
                type="button"
                className={`toggle-button ${activeBreakdown === b.key ? "active" : ""}`}
                onClick={() => setActiveBreakdown(b.key)}
              >
                {b.label}
              </button>
            ))}
          </div>
          <ResponsiveContainer width="100%" height={Math.max(280, chartData.length * 36)}>
            <BarChart data={chartData} layout="vertical" margin={{ top: 8, right: 56, left: 8, bottom: 8 }}>
              <CartesianGrid strokeDasharray="3 3" stroke={colors.border.light} horizontal={false} />
              <XAxis
                type="number"
                tick={{ fontSize: 12, fill: colors.gray[600] }}
                tickFormatter={(v) => `£${v.toFixed(1)}bn`}
              />
              <YAxis
                type="category"
                dataKey="label"
                width={150}
                tick={{ fontSize: 12, fill: colors.gray[700] }}
              />
              <Tooltip formatter={(v) => formatBn(v)} />
              <Bar dataKey="cost" fill={colors.primary[500]} radius={[0, 6, 6, 0]}>
                <LabelList
                  dataKey="cost"
                  position="right"
                  formatter={(v) => formatBn(v)}
                  style={{ fontSize: 11, fill: colors.gray[700] }}
                />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          <ChartLogo />
          {activeBreakdown.startsWith("income") ? (
            <p className="mt-2 text-xs text-slate-500">
              Households ranked by equivalised HBAI net income; group 1 is the lowest-income group.
            </p>
          ) : null}
        </div>
      </section>
    </div>
  );
}
