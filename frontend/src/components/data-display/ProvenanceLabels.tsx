import type { Provenance } from "../../types/api";

const labels: Record<Provenance, string> = {
  payment_transaction: "Recorded payment data",
  merchant_entered: "Manually recorded expense",
  synthetic_fixture: "Synthetic demo data",
  backend_derived: "Calculated from recorded data",
};

interface ProvenanceLabelsProps {
  values: Provenance[];
}

export function ProvenanceLabels({ values }: ProvenanceLabelsProps) {
  if (values.length === 0)
    return <span className="source-label">Source not available</span>;
  return (
    <div className="source-list" aria-label="Data sources">
      {values.map((value) => (
        <span className="source-label" key={value}>
          {labels[value]}
        </span>
      ))}
    </div>
  );
}
