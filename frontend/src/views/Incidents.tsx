import React, { useState } from "react";
import { FilterBar, FilterState } from "../components/FilterBar";
import { IncidentCard } from "../components/IncidentCard";
import { SEED_INCIDENTS } from "../api/seedData";

export const Incidents: React.FC = () => {
  const [filters, setFilters] = useState<FilterState>({
    timeRange: "24h",
    cluster: "all",
    severity: [],
    service: "all",
    status: "",
  });

  const filteredIncidents = SEED_INCIDENTS.filter(incident => {
    return (
      (filters.severity.length === 0 || filters.severity.includes(incident.severity)) &&
      (filters.service === "all" || incident.service === filters.service) &&
      (filters.status === "" || incident.status === filters.status)
    );
  });

  return (
    <div style={{ padding: "24px" }}>
      <h2 style={{ fontSize: "1.5rem", fontWeight: 700, marginBottom: "20px" }}>Incidents & Lifecycle</h2>
      <FilterBar onFilterChange={setFilters} />
      
      <div style={{ display: "grid", gap: "16px" }}>
        {filteredIncidents.map((incident) => (
          <IncidentCard key={incident.id} incident={incident} />
        ))}
      </div>
    </div>
  );
};

