"use client";

const NODES = [
  { id: "researcher", label: "Researcher", hint: "Sources" },
  { id: "editor", label: "Editor", hint: "Letter" },
  { id: "showrunner", label: "Showrunner", hint: "Podcast" },
  { id: "art_director", label: "Art Director", hint: "PDF" },
  { id: "publisher", label: "Publisher", hint: "Archive" },
  { id: "distributor", label: "Distributor", hint: "Send" },
];

export function PipelineBoard({
  activeNode,
  status,
}: {
  activeNode?: string;
  status?: string;
}) {
  return (
    <div className="grid gap-3 sm:grid-cols-3 lg:grid-cols-6">
      {NODES.map((node, index) => {
        const live = activeNode === node.id || (status === "completed" && node.id === "distributor");
        return (
          <div
            key={node.id}
            data-state={live ? "live" : "idle"}
            className="pipeline-node rounded-2xl border border-white/10 bg-black/30 px-3 py-4"
          >
            <p className="mono text-[10px] text-fog">0{index + 1}</p>
            <p className="mt-2 text-sm text-white">{node.label}</p>
            <p className="text-[11px] text-fog">{node.hint}</p>
          </div>
        );
      })}
    </div>
  );
}
