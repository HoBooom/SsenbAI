import type { Architecture } from "@/lib/types";

/**
 * Simple on-brand box-chain renderer for model lessons. Follows the edge order
 * from the structured nodes/edges graph and labels each node with its shape.
 */
export function ArchitectureDiagram({ arch }: { arch: Architecture }) {
  const ordered = orderNodes(arch);

  return (
    <div className="rounded-lg border border-hairline bg-surface-muted p-6">
      <div className="flex flex-wrap items-stretch gap-3">
        {ordered.map((node, i) => (
          <div key={node.id} className="flex items-center gap-3">
            <div className="min-w-[120px] rounded-md border border-hairline bg-canvas px-4 py-3 text-center">
              <p className="text-[13px] font-semibold text-ink">{node.label}</p>
              <p className="mt-1 font-mono text-[12px] text-faint">
                {node.shape.length ? `(${node.shape.join(", ")})` : "—"}
              </p>
            </div>
            {i < ordered.length - 1 && (
              <span className="text-primary" aria-hidden>
                →
              </span>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

/** Topologically order a linear-ish DAG by following edges from the source. */
function orderNodes(arch: Architecture) {
  const byId = new Map(arch.nodes.map((n) => [n.id, n]));
  const next = new Map(arch.edges.map((e) => [e.from, e.to]));
  const hasIncoming = new Set(arch.edges.map((e) => e.to));
  const start = arch.nodes.find((n) => !hasIncoming.has(n.id));

  if (!start) return arch.nodes;

  const result = [];
  const seen = new Set<string>();
  let cur: string | undefined = start.id;
  while (cur && byId.has(cur) && !seen.has(cur)) {
    seen.add(cur);
    result.push(byId.get(cur)!);
    cur = next.get(cur);
  }
  // append any nodes not reached (defensive)
  for (const n of arch.nodes) if (!seen.has(n.id)) result.push(n);
  return result;
}
