export function formatDate(value?: string) {
  if (!value) return "";
  return new Date(value).toLocaleDateString("en-US", {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

export function editionLabel(n?: number) {
  if (n === 0) return "Pilot";
  return `No. ${String(n ?? 0).padStart(2, "0")}`;
}
