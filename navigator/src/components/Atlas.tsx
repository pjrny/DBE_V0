import { useMemo, useState } from "react";
import { claimsByConcept } from "../data";
import { Icon } from "../icons";
import type { Concept } from "../types";

type Props = { concepts: Concept[]; selectedId: string; onSelect: (id: string) => void; onOpenFilters: () => void; filterCount: number };

const classLabels = { D: "Demonstrated", P: "Frontier", S: "Speculative", X: "Constraint test" };

export function Atlas({ concepts, selectedId, onSelect, onOpenFilters, filterCount }: Props) {
  const [sort, setSort] = useState("original");
  const [hideStaged, setHideStaged] = useState(false);
  const visible = useMemo(() => {
    const rows = concepts.filter(c => !hideStaged || (claimsByConcept.get(c.id)?.length ?? 0) > 0);
    if (sort === "title") rows.sort((a,b) => a.title.localeCompare(b.title) || a.id.localeCompare(b.id));
    if (sort === "id") rows.sort((a,b) => a.id.localeCompare(b.id));
    if (sort === "domain") rows.sort((a,b) => a.domain.localeCompare(b.domain) || a.title.localeCompare(b.title) || a.id.localeCompare(b.id));
    return rows;
  }, [concepts, sort, hideStaged]);
  return <section className="atlas" aria-labelledby="atlas-title">
    <div className="atlas-heading">
      <div><h1 id="atlas-title">Evidence Workbench</h1><p>{visible.length} of 90 discovery records · 10 reviewed links · 13 separate program cases</p></div>
      <button className="button mobile-filter" onClick={onOpenFilters}><Icon name="filter"/>Filters{filterCount ? ` (${filterCount})` : ""}</button>
    </div>
    <div className="read-table-controls" aria-label="Table display controls">
      <label>Sort <select aria-label="Sort records" value={sort} onChange={e => setSort(e.target.value)}>
        <option value="original">Catalog order</option><option value="title">Concept name</option>
        <option value="id">Record ID</option><option value="domain">Domain, then name</option>
      </select></label>
      <label><input type="checkbox" checked={hideStaged} onChange={e => setHideStaged(e.target.checked)}/> Reviewed links only</label>
      {hideStaged && <span role="note">Staged records hidden; no evidence has changed.</span>}
    </div>
    <div className="table-wrap">
      <table>
        <thead><tr><th>ID</th><th>Concept</th><th>Discovery tag</th><th>Review workflow</th><th>Source state</th><th><span className="sr-only">Open</span></th></tr></thead>
        <tbody>
          {visible.map((concept) => {
            const claims = claimsByConcept.get(concept.id) ?? [];
            return <tr key={concept.id} className={selectedId === concept.id ? "selected" : ""} onClick={() => onSelect(concept.id)}>
              <td><button className="row-select" onClick={() => onSelect(concept.id)}>{concept.id}</button></td>
              <td><strong>{concept.title}</strong><span className="mobile-row-meta">{classLabels[concept.discovery_class]} · {claims.length ? `${claims.length} reviewed link${claims.length > 1 ? "s" : ""}` : "Discovery-only"}</span></td>
              <td><span className={`class-mark class-${concept.discovery_class}`}>{concept.discovery_class}</span>{classLabels[concept.discovery_class]}</td>
              <td>{claims.length ? <span className="status reviewed">Reviewed link available</span> : <span className="status staged">Staged only</span>}</td>
              <td><span className="source-state"><Icon name="source"/>{concept.source_refs.length} anchors · unverified</span></td>
              <td><Icon name="chevron"/></td>
            </tr>;
          })}
        </tbody>
      </table>
      {!visible.length && <div className="empty"><strong>No matching records</strong><span>Clear or broaden the current filters.</span></div>}
    </div>
  </section>;
}
