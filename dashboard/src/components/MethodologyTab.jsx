"use client";

import { getAssumptions, getMethods, getPolicyUnmodelled } from "../lib/dataHelpers";
import { formatPct } from "../lib/formatters";
import SectionHeading from "./SectionHeading";

const METHOD_LABELS = {
  baseline: "Baseline coverage (true 2027 law)",
  reform: "Reform definition",
  take_up: "Take-up",
  value: "Value per meal",
  scope: "Geographic scope",
};

const POLICY_LABELS = {
  universal_infant_fsm: "Universal Infant Free School Meals",
  uc_expansion_2026: "September 2026 Universal Credit expansion",
  passport_benefits: "Current-law passport benefits",
};

export default function MethodologyTab({ data }) {
  const methods = getMethods(data);
  const assumptions = getAssumptions(data);
  const unmodelled = getPolicyUnmodelled(data);

  const takeUp = assumptions.take_up_rate;

  return (
    <div className="space-y-10">
      <section className="space-y-4">
        <SectionHeading
          title="How each result is computed"
          description="The analysis runs on PolicyEngine UK's enhanced Family Resources Survey for England (2027-28) via policyengine.py. Benefit receipt, the imputed free-school-meal value, ages, enrolment and region are read from the microsimulation and aggregated with survey weights. Each step below is written by the pipeline alongside the result it produces, in the order the pipeline runs."
        />
        <div className="section-card">
          <ol className="space-y-6">
            {Object.entries(methods)
              .filter(([key]) => METHOD_LABELS[key])
              .map(([key, text], i) => (
                <li key={key} id={`method-${key}`} className="scroll-mt-24">
                  <h3 className="text-sm font-semibold text-slate-800">
                    {i + 1}. {METHOD_LABELS[key]}
                  </h3>
                  <p className="mt-1 text-sm leading-7 text-slate-600">{text}</p>
                </li>
              ))}
          </ol>
        </div>
      </section>

      <section className="space-y-4">
        <SectionHeading
          title="Assumptions"
          description="Empirical inputs the model does not itself produce, for England (2027-28). Each carries a value and a source."
        />
        <div className="section-card space-y-4">
          <div>
            <h3 className="text-sm font-semibold text-slate-800">
              Take-up rate — {formatPct(takeUp.value * 100, 0)}
            </h3>
            <p className="mt-1 text-sm leading-7 text-slate-600">
              {takeUp.description}{" "}
              <a href={takeUp.url} target="_blank" rel="noreferrer" className="underline">
                Source
              </a>
              .
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Sensitivity grid:{" "}
              {assumptions.take_up_sensitivity.map((r) => formatPct(r * 100, 0)).join(", ")}.
            </p>
          </div>
          {Object.entries(unmodelled).map(([key, src]) => (
            <div key={key}>
              <h3 className="text-sm font-semibold text-slate-800">{POLICY_LABELS[key]}</h3>
              <p className="mt-1 text-sm leading-7 text-slate-600">
                {src.description}{" "}
                <a href={src.url} target="_blank" rel="noreferrer" className="underline">
                  Source
                </a>
                .
              </p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
