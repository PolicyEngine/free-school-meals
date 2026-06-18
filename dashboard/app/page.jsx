"use client";

import { Suspense, useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import BaselineTab from "../src/components/BaselineTab";
import MethodologyTab from "../src/components/MethodologyTab";
import ReformTab from "../src/components/ReformTab";

const TAB_OPTIONS = [
  { id: "reform", label: "Reform" },
  { id: "baseline", label: "Baseline" },
  { id: "methodology", label: "Methodology" },
];

function getInitialTab(tabParam) {
  if (TAB_OPTIONS.some((tab) => tab.id === tabParam)) {
    return tabParam;
  }
  return "reform";
}

function TabLink({ onSelect, children }) {
  return (
    <button
      type="button"
      onClick={onSelect}
      className="font-semibold text-[color:var(--pe-color-primary-600)] underline decoration-1 underline-offset-2 transition-opacity hover:opacity-80"
    >
      {children}
    </button>
  );
}

function Dashboard() {
  const searchParams = useSearchParams();
  const router = useRouter();

  const [activeTab, setActiveTab] = useState(() => getInitialTab(searchParams.get("tab")));
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    setActiveTab(getInitialTab(searchParams.get("tab")));
  }, [searchParams]);

  useEffect(() => {
    async function loadData() {
      try {
        const response = await fetch("/data/free_school_meals_results.json");
        if (!response.ok) {
          throw new Error("free_school_meals_results.json not found; run the pipeline first");
        }
        setData(await response.json());
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  function handleTabChange(tab) {
    setActiveTab(tab);
    router.replace(tab === "reform" ? "/" : `/?tab=${tab}`, { scroll: false });
  }

  return (
    <div className="app-shell min-h-screen">
      <header className="title-row">
        <div className="mx-auto flex max-w-[1400px] items-center justify-between px-6 py-4 md:px-8">
          <h1>Universal free school meals analysis</h1>
        </div>
      </header>

      <main className="relative z-[1] mx-auto max-w-[1400px] px-6 py-10 md:px-8 md:py-12">
        <p className="mb-3 text-[1.05rem] leading-relaxed text-slate-600">
          This dashboard uses{" "}
          <a href="https://policyengine.org" target="_blank" rel="noreferrer" className="underline">
            PolicyEngine
          </a>{" "}
          UK&apos;s microsimulation model (via{" "}
          <a href="https://github.com/PolicyEngine/policyengine.py" target="_blank" rel="noreferrer" className="underline">
            policyengine.py
          </a>
          ) to estimate the cost of making free school meals universal for every primary-school
          pupil in England{data ? `, for fiscal year ${data.fiscal_year_label}` : ""}. It is costed
          against true 2027 law, in which the{" "}
          {data ? (
            <a
              href={data.policy_unmodelled.uc_expansion_2026.url}
              target="_blank"
              rel="noreferrer"
              className="underline"
            >
              September 2026 expansion
            </a>
          ) : (
            "September 2026 expansion"
          )}{" "}
          already entitles every Universal-Credit household, and{" "}
          {data ? (
            <a
              href={data.policy_unmodelled.universal_infant_fsm.url}
              target="_blank"
              rel="noreferrer"
              className="underline"
            >
              Universal Infant FSM
            </a>
          ) : (
            "Universal Infant FSM"
          )}{" "}
          already covers Reception–Year 2 — so the marginal population is the junior years. The{" "}
          <TabLink onSelect={() => handleTabChange("reform")}>Reform</TabLink> tab shows the
          additional cost, poverty impact and breakdowns. The{" "}
          <TabLink onSelect={() => handleTabChange("baseline")}>Baseline</TabLink> tab shows who is
          already covered under current law and reconciles with official statistics. The{" "}
          <TabLink onSelect={() => handleTabChange("methodology")}>Methodology</TabLink> tab explains
          how every result is computed, with a source for every assumption.
        </p>

        <div className="mb-8 mt-8 flex w-fit flex-wrap border-b-2 border-slate-200">
          {TAB_OPTIONS.map((tab) => (
            <button
              key={tab.id}
              className={`tab-button ${activeTab === tab.id ? "active" : ""}`}
              onClick={() => handleTabChange(tab.id)}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {error && (
          <p className="rounded-2xl border border-red-200 bg-red-50 p-6 text-sm text-red-700">
            Error: {error}
          </p>
        )}
        {loading && !error && (
          <p className="rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-500">
            Loading data...
          </p>
        )}

        {!loading && !error && data && (
          <>
            {activeTab === "reform" && <ReformTab data={data} />}
            {activeTab === "baseline" && <BaselineTab data={data} />}
            {activeTab === "methodology" && <MethodologyTab data={data} />}
          </>
        )}

        <footer className="mt-12 border-t border-slate-200 pt-8 text-center text-sm text-slate-500">
          <p>
            Replication code:{" "}
            <a
              href="https://github.com/PolicyEngine/free-school-meals"
              target="_blank"
              rel="noreferrer"
            >
              PolicyEngine/free-school-meals
            </a>
            {data?.package_versions
              ? `, run on ${Object.entries(data.package_versions)
                  .map(([name, version]) =>
                    `${name === "policyengine" ? "policyengine.py" : name} ${version}`
                  )
                  .join(" and ")}`
              : ""}
            .
          </p>
        </footer>
      </main>
    </div>
  );
}

export default function Page() {
  return (
    <Suspense fallback={<p className="p-12 text-center text-slate-500">Loading...</p>}>
      <Dashboard />
    </Suspense>
  );
}
